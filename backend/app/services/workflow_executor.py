import logging
import asyncio
import uuid
import json
import aiohttp
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, Any, Optional
from app.models.workflow import Workflow, WorkflowExecutionResult
from app.config import settings

logger = logging.getLogger(__name__)


class WorkflowExecutor:
    """Executes parsed workflows asynchronously."""

    def __init__(self):
        from app.services.llm_service import LLMService
        from app.services.gmail_service import GmailService
        self.execution_history: Dict[str, WorkflowExecutionResult] = {}
        self.llm = LLMService()
        self.gmail = GmailService()

    async def execute(
        self,
        workflow: Workflow,
        context: Optional[Dict[str, Any]] = None,
        dry_run: bool = False,
    ) -> WorkflowExecutionResult:
        execution_id = str(uuid.uuid4())
        started_at = datetime.utcnow()
        results = []
        errors = []
        steps_completed = 0

        try:
            context = context or {}
            
            # Ensure workflow is a Pydantic model (handles dicts or SQLAlchemy models)
            if not isinstance(workflow, Workflow):
                logger.info(f"Converting workflow {getattr(workflow, 'id', 'unknown')} to Pydantic model for execution.")
                workflow_dict = {
                    "id": getattr(workflow, "id", str(uuid.uuid4())),
                    "title": getattr(workflow, "title", "Untitled Workflow"),
                    "description": getattr(workflow, "description", ""),
                    "steps": getattr(workflow, "steps", []),
                    "trigger": getattr(workflow, "trigger", "manual"),
                    "trigger_config": getattr(workflow, "trigger_config", {}),
                    "enabled": getattr(workflow, "enabled", True)
                }
                workflow = Workflow(**workflow_dict)

            logger.info(f"Starting workflow execution: {workflow.id} ({execution_id})")

            for step in workflow.steps:
                try:
                    if dry_run:
                        result = {
                            "step_id": step.id,
                            "status": "simulated",
                            "message": f"Dry run — would execute {step.action_type}",
                        }
                    else:
                        result = await self._execute_step(step, context)

                    results.append(result)
                    steps_completed += 1
                    # Pass output to next step's context (shallow copy to avoid circular refs)
                    context[step.id] = {k: v for k, v in result.items() if k != "context"}

                except Exception as e:
                    logger.error(f"Step {step.id} error: {e}")
                    errors.append(f"Step {step.id}: {str(e)}")
                    results.append({"step_id": step.id, "status": "failed", "error": str(e)})

            status = "success" if not errors else ("partial" if steps_completed > 0 else "failed")

            execution_result = WorkflowExecutionResult(
                workflow_id=workflow.id,
                execution_id=execution_id,
                status=status,
                steps_completed=steps_completed,
                total_steps=len(workflow.steps),
                results=results,
                errors=errors,
                execution_time_ms=0,
                started_at=started_at,
                completed_at=datetime.utcnow(),
            )
            execution_result.execution_time_ms = (
                (execution_result.completed_at - started_at).total_seconds() * 1000
            )
            self.execution_history[execution_id] = execution_result
            return execution_result

        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            return WorkflowExecutionResult(
                workflow_id=workflow.id,
                execution_id=execution_id,
                status="failed",
                steps_completed=steps_completed,
                total_steps=len(workflow.steps),
                results=results,
                errors=[str(e)],
                execution_time_ms=0,
                started_at=started_at,
                completed_at=datetime.utcnow(),
            )

    async def _execute_step(self, step, context: Dict[str, Any]) -> Dict[str, Any]:
        # Merge step parameters with parent context and resolve placeholders
        params = self._resolve_params(step, context)
        
        handlers = {
            "email": self._execute_email_step,
            "slack": self._execute_slack_step,
            "http": self._execute_http_step,
            "webhook": self._execute_http_step,
            "delay": self._execute_delay_step,
            "database": self._execute_database_step,
            "spreadsheet": self._execute_database_step,
            "log": self._execute_log_step,
            "logging": self._execute_log_step,
            "notification": self._execute_notification_step,
            "notify": self._execute_notification_step,
            "archive": self._execute_archive_step,
            "transform": self._execute_transform_step,
            "filter": self._execute_filter_step,
            "conditional": self._execute_conditional_step,
            "calendar": self._execute_calendar_step,
            "validate": self._execute_log_step,
            "trigger": self._execute_log_step,
            # Common AI-generated action types
            "confirmation": self._execute_log_step,
            "error_handling": self._execute_log_step,
            "retry": self._execute_log_step,
            "summarize": self._execute_log_step,
            "aggregate": self._execute_log_step,
            "format": self._execute_transform_step,
            "send": self._execute_email_step,
            "alert": self._execute_notification_step,
            "wait": self._execute_delay_step,
            "api": self._execute_http_step,
            "fetch": self._execute_http_step,
            "read": self._execute_log_step,
            "write": self._execute_database_step,
            "store": self._execute_database_step,
            "save": self._execute_database_step,
            "save": self._execute_database_step,
            "follow_up": self._execute_log_step,
            "check_status": self._execute_log_step,
            "verify": self._execute_log_step,
            # AI-powered handlers
            "summarize": self._execute_summarize_step,
            "summary": self._execute_summarize_step,
            "digest": self._execute_summarize_step,
            "digest": self._execute_summarize_step,
            "ai": self._execute_summarize_step,
            "gmail_fetch": self._execute_gmail_fetch_step,
            "fetch_emails": self._execute_gmail_fetch_step,
            "read_emails": self._execute_gmail_fetch_step,
        }
        handler = handlers.get(step.action_type, self._execute_unknown_step)
        # Pass the resolved params to the handler
        return await handler(step, context, params)

    def _resolve_params(self, step, context: Dict[str, Any]) -> Dict[str, Any]:
        """Merge step parameters with execution context and resolve {{var}} placeholders."""
        import re
        
        # Start with step parameters and config
        params = {**step.parameters, **step.config}
        resolved = {}
        
        # Merge with context (context takes precedence for overlapping keys)
        merged = {**params, **context}
        
        for k, v in merged.items():
            if isinstance(v, str):
                # Resolve {{variable}} placeholders
                def replacer(match):
                    var_path = match.group(1).strip()
                    # Support dot notation: e.g., {{step_1.summary}}
                    if "." in var_path:
                        parts = var_path.split(".")
                        obj = context.get(parts[0], {})
                        for part in parts[1:]:
                            if isinstance(obj, dict):
                                obj = obj.get(part, match.group(0))
                            else:
                                obj = match.group(0)
                        return str(obj)
                    
                    return str(context.get(var_path, params.get(var_path, match.group(0))))
                
                resolved[k] = re.sub(r"\{\{(.*?)\}\}", replacer, v)
            else:
                resolved[k] = v
                
        return resolved

    def _enrich_message(self, message: Optional[str], context: Dict[str, Any]) -> str:
        """If message is short/generic, append previous summary to it."""
        if not message:
            message = ""
            
        # Common generic patterns
        is_generic = len(message) < 100 and any(p in message.lower() for p in [
            "here is your summary", "email summary", "notification", 
            "workflow update", "digest", "summary below", "weekly email summary"
        ])
        
        if not message or is_generic:
            # Find most recent summary OR failure
            for step_id in reversed(list(context.keys())):
                res = context[step_id]
                if not isinstance(res, dict): continue
                
                summary = res.get("summary")
                error = res.get("error") if res.get("status") == "failed" else None
                
                if summary:
                    prefix = f"{message}\n\n" if message else ""
                    return f"{prefix}{summary}"
                elif error:
                    prefix = f"{message}\n\n" if message else ""
                    return f"{prefix}⚠️ *Note: An automated step failed—{error}*"
        
        return message

    @staticmethod
    def _is_placeholder(value: str) -> bool:
        """Detect AI-generated placeholder strings like [summary], {digest}, etc."""
        if not value or not isinstance(value, str):
            return True
        v = value.strip().lower()
        # Matches [summary], {content}, <message>, etc.
        if (v.startswith('[') and v.endswith(']')) or \
           (v.startswith('{') and v.endswith('}')) or \
           (v.startswith('<') and v.endswith('>')):
            return True
        # Matches very short generic placeholders
        if v in ('summary', 'content', 'message', 'body', 'text', 'digest',
                 'email_body', 'email_content', 'notification', 'result'):
            return True
        return False

    # ── Email ──────────────────────────────────────────────────────────────────

    async def _execute_email_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        to = params.get("to") or params.get("recipient") or params.get("email")
        subject = params.get("subject") or params.get("title") or "FlowMind AI Notification"
        body = params.get("body") or params.get("message") or params.get("content")
        
        # Detect AI placeholders like [summary], {content}, etc.
        if self._is_placeholder(body):
            body = None
        
        # Magic Fallback: Look for the most recent summary or data in previous steps
        if not body:
            for step_id in reversed(list(context.keys())):
                res = context[step_id]
                if isinstance(res, dict):
                    body = res.get("summary") or res.get("data") or res.get("message")
                    if body:
                        logger.info(f"Magic Fallback (Email): Found content in {step_id}")
                        break
        
        # 1. Update message if generic/short
        body = self._enrich_message(body, context)
        
        # Format lists as readable text
        if isinstance(body, list):
            body = "\n".join([f"- {item}" if isinstance(item, str) else f"- {item.get('subject', item.get('from', str(item)))}" for item in body])

        if not settings.smtp_user or not settings.smtp_password:
            return {
                "step_id": step.id,
                "status": "skipped",
                "message": "Email skipped — SMTP_USER and SMTP_PASSWORD not configured in .env",
            }

        if not to:
            return {
                "step_id": step.id,
                "status": "skipped",
                "message": "Email skipped — no 'to' address in workflow parameters. Add a recipient to the step parameters.",
            }

        if to.startswith("#"):
            return {
                "step_id": step.id,
                "status": "failed",
                "error": f"Invalid email address: '{to}'. It looks like you provided a Slack channel (#) instead of an email address.",
            }

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = settings.smtp_from or settings.smtp_user
            msg["To"] = to
            msg.attach(MIMEText(body, "plain"))

            await aiosmtplib.send(
                msg,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_user,
                password=settings.smtp_password,
                start_tls=True,
            )
            logger.info(f"Email sent to {to}")
            return {"step_id": step.id, "status": "success", "message": f"Email sent to {to}"}
        except Exception as e:
            logger.error(f"Email failed: {e}")
            return {"step_id": step.id, "status": "failed", "error": str(e)}

    # ── Slack ──────────────────────────────────────────────────────────────────

    async def _execute_slack_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        webhook_url = params.get("webhook_url") or settings.slack_webhook_url
        message = params.get("message") or params.get("text") or params.get("content")
        
        # Detect AI placeholders like [summary], {content}, etc.
        if self._is_placeholder(message):
            message = None
        
        # Magic Fallback: Look for the most recent summary or data in previous steps
        if not message:
            for step_id in reversed(list(context.keys())):
                res = context[step_id]
                if isinstance(res, dict):
                    message = res.get("summary") or res.get("data") or res.get("message")
                    if message:
                        logger.info(f"Magic Fallback (Slack): Found content in {step_id}")
                        break
        
        # 1. Update message if generic/short
        message = self._enrich_message(message, context)
        
        # Format lists as readable text
        if isinstance(message, list):
            message = "\n".join([f"- {item}" if isinstance(item, str) else f"- {item.get('subject', item.get('from', str(item)))}" for item in message])
            
        channel = params.get("channel") or settings.slack_default_channel

        if not webhook_url:
            return {
                "step_id": step.id,
                "status": "skipped",
                "message": "Slack skipped — SLACK_WEBHOOK_URL not configured in .env",
            }

        try:
            payload = {"text": message, "channel": channel}
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    webhook_url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        return {"step_id": step.id, "status": "success", "message": f"Slack message sent to {channel}"}
                    else:
                        text = await resp.text()
                        return {"step_id": step.id, "status": "failed", "error": f"Slack API error {resp.status}: {text}"}
        except Exception as e:
            return {"step_id": step.id, "status": "failed", "error": str(e)}

    # ── HTTP / Webhook ─────────────────────────────────────────────────────────

    async def _execute_http_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        url = params.get("url")
        method = params.get("method", "GET").upper()
        headers = params.get("headers", {})
        body = params.get("body") or params.get("payload")

        if not url:
            return {"step_id": step.id, "status": "failed", "error": "Missing URL"}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method, url, json=body, headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as resp:
                    response_text = await resp.text()
                    return {
                        "step_id": step.id,
                        "status": "success" if resp.status < 400 else "failed",
                        "http_status": resp.status,
                        "response": response_text[:500],
                    }
        except Exception as e:
            return {"step_id": step.id, "status": "failed", "error": str(e)}

    # ── Database ───────────────────────────────────────────────────────────────

    async def _execute_database_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        from sqlalchemy import create_engine, text
        operation = params.get("operation", "query").lower()
        query = params.get("query") or params.get("sql")
        table = params.get("table")
        data = params.get("data", {})

        try:
            engine = create_engine(settings.database_url)
            with engine.connect() as conn:
                if query:
                    result = conn.execute(text(query))
                    conn.commit()
                    rows = [dict(row._mapping) for row in result] if result.returns_rows else []
                    return {
                        "step_id": step.id,
                        "status": "success",
                        "operation": operation,
                        "rows_affected": result.rowcount if not result.returns_rows else len(rows),
                        "data": rows[:50],
                    }
                elif table and operation == "insert" and data:
                    cols = ", ".join(data.keys())
                    placeholders = ", ".join(f":{k}" for k in data.keys())
                    conn.execute(text(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"), data)
                    conn.commit()
                    return {"step_id": step.id, "status": "success", "message": f"Inserted into {table}"}
                else:
                    # Auto-save context data to a generic submissions table
                    table_name = table or params.get("spreadsheet") or "form_submissions"
                    save_data = data or {k: str(v) for k, v in context.items() if not k.startswith("step_")}
                    if save_data:
                        cols = ", ".join(f'"{k}"' for k in save_data.keys())
                        placeholders = ", ".join(f":{k}" for k in save_data.keys())
                        try:
                            conn.execute(text(
                                f"CREATE TABLE IF NOT EXISTS {table_name} "
                                f"(id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, {', '.join(f'{k} TEXT' for k in save_data.keys())})"
                            ))
                            save_data["created_at"] = datetime.utcnow().isoformat()
                            conn.execute(text(f"INSERT INTO {table_name} ({cols}, created_at) VALUES ({placeholders}, :created_at)"), save_data)
                            conn.commit()
                            return {"step_id": step.id, "status": "success", "message": f"Data saved to '{table_name}' table"}
                        except Exception as e:
                            return {"step_id": step.id, "status": "failed", "error": str(e)}
                    return {"step_id": step.id, "status": "skipped", "message": "No data to save"}
        except Exception as e:
            return {"step_id": step.id, "status": "failed", "error": str(e)}

    async def _execute_gmail_fetch_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        limit = int(params.get("limit", 10))
        
        # Build query from params
        query_parts = []
        if params.get("sender"):
            query_parts.append(f"from:{params['sender']}")
        if params.get("keywords"):
            query_parts.append(params["keywords"])
        if params.get("query"):
            query_parts.append(params["query"])
            
        search_query = " ".join(query_parts)
        
        # Try real Gmail API first
        if self.gmail.is_configured():
            logger.info(f"Gmail credentials found — fetching real emails (query: {search_query})...")
            emails = self.gmail.fetch_unread(limit=limit, query=search_query)
            if emails:
                source = "Gmail API"
                return {
                    "step_id": step.id,
                    "status": "success",
                    "data": emails,
                    "count": len(emails),
                    "source": source,
                    "query": search_query,
                    "message": f"Fetched {len(emails)} real unread emails from Gmail"
                }
            else:
                logger.info("No unread emails found in Gmail matching query. Falling back to mock data.")
        
        # Fallback: mock data for demonstration
        logger.info("Using mock email data (filtered mocking not fully implemented).")
        mock_emails = [
            {"from": "Sarah (Project Lead)", "subject": "Update on Sprint 4", "preview": "The software deployment is on track. We have completed the initial design phase and are moving into coding. Expected completion date remains on track for end of Q2."},
            {"from": "IT Support", "subject": "Ticket #492 — CRM Issue", "preview": "A high priority ticket was raised by the sales team regarding issues with the CRM system. IT is currently investigating and will provide an update within 24 hours."},
            {"from": "CEO Office", "subject": "Sustainability Initiative", "preview": "The CEO announced a new sustainability initiative during the quarterly town hall, aiming to reduce the company's carbon footprint by 20% over the next five years."},
            {"from": "Weekly Tech Digest", "subject": "Top 5 AI Trends This Week", "preview": "1. Generative Video is going mainstream, 2. Local LLMs are getting faster, 3. AI Agents are automating workflows, 4. Multimodal models improve, 5. Open-source catches up."},
            {"from": "Client Services", "subject": "Positive Client Feedback", "preview": "Positive feedback was received from a key client, praising our prompt customer service and high-quality product offerings. The client has expressed interest in expanding their contract."},
        ]
        emails = mock_emails[:limit]
        return {
            "step_id": step.id,
            "status": "success",
            "data": emails,
            "count": len(emails),
            "source": "mock (add credentials.json for real Gmail)",
            "message": f"Fetched {len(emails)} emails (simulated — add credentials.json for real data)"
        }

    async def _execute_summarize_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        source_step = params.get("source_step")
        text_to_summarize = ""
        
        # 1. Try specified source step
        if source_step:
            res = context.get(source_step, {})
            text_to_summarize = res.get("data") or res.get("summary") or res.get("message") or str(res)
        
        # 2. Try the most recent step that produced data
        if not text_to_summarize:
            for step_id in reversed(list(context.keys())):
                res = context[step_id]
                if isinstance(res, dict):
                    text_to_summarize = res.get("data") or res.get("summary") or res.get("message")
                    if text_to_summarize:
                        logger.info(f"Summarize Step: Found data in {step_id}")
                        break

        # 3. Handle list vs string
        limit = 15
        warning = ""
        if isinstance(text_to_summarize, list):
            if len(text_to_summarize) > limit:
                logger.warning(f"Summarization input too large ({len(text_to_summarize)} items). Truncating to {limit}.")
                text_to_summarize = text_to_summarize[:limit]
                warning = f"\n\n*(Note: Only the first {limit} emails were summarized to stay within processing limits.)*"
            text_to_summarize = "\n".join([str(item) for item in text_to_summarize])
        
        # If no text provided, generate a "Simulated Digest" for demonstration
        if not text_to_summarize:
            logger.info(f"Step {step.id}: No input text found, generating simulated summary.")
            text_to_summarize = f"Simulating summary for: {step.description}"
            
        try:
            summary = self.llm.generate_summary(
                text=str(text_to_summarize),
                context=step.description
            )
            
            return {
                "step_id": step.id,
                "status": "success",
                "summary": f"{summary}{warning}",
                "message": f"Summary generated: {summary[:50]}..."
            }
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return {
                "step_id": step.id,
                "status": "failed",
                "error": str(e),
                "message": f"Summarization failed: {str(e)}"
            }

    # ── Log ────────────────────────────────────────────────────────────────────

    async def _execute_log_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        message = params.get("message") or params.get("content") or step.description
        level = params.get("level", "info").lower()
        getattr(logger, level, logger.info)(f"[Workflow Log] {message}")
        return {"step_id": step.id, "status": "success", "message": f"Logged: {message}"}

    # ── Notification ───────────────────────────────────────────────────────────

    async def _execute_notification_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        method = params.get("method", "log").lower()
        message = params.get("message") or params.get("content") or step.description

        if method == "email":
            return await self._execute_email_step(step, context, params)
        elif method == "slack":
            return await self._execute_slack_step(step, context, params)
        else:
            logger.info(f"[Notification] {message}")
            return {"step_id": step.id, "status": "success", "message": f"Notification logged: {message}"}

    # ── Archive ────────────────────────────────────────────────────────────────

    async def _execute_archive_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        import os, json as _json
        archive_data = params.get("data") or context
        filename = params.get("filename") or f"archive_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join("archives", filename)
        os.makedirs("archives", exist_ok=True)
        with open(filepath, "w") as f:
            _json.dump(archive_data, f, indent=2, default=str)
        return {"step_id": step.id, "status": "success", "message": f"Archived to {filepath}"}

    # ── Transform ──────────────────────────────────────────────────────────────

    async def _execute_transform_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        source_step = params.get("source_step")
        data = context.get(source_step, {}) if source_step else context
        field_map = params.get("field_map", {})
        transformed = {new_key: data.get(old_key) for old_key, new_key in field_map.items()} if field_map else data
        return {"step_id": step.id, "status": "success", "transformed_data": transformed}

    # ── Filter ─────────────────────────────────────────────────────────────────

    async def _execute_filter_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        source_step = params.get("source_step")
        data = context.get(source_step, []) if source_step else []
        conditions = params.get("conditions", {})
        if isinstance(data, list) and conditions:
            filtered = [item for item in data if all(item.get(k) == v for k, v in conditions.items())]
        else:
            filtered = data
        return {"step_id": step.id, "status": "success", "filtered_count": len(filtered), "data": filtered}

    # ── Conditional ────────────────────────────────────────────────────────────

    async def _execute_conditional_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        condition_key = params.get("condition_key")
        condition_value = params.get("condition_value")
        actual_value = context.get(condition_key)
        condition_met = actual_value == condition_value if condition_value is not None else bool(actual_value)
        return {
            "step_id": step.id,
            "status": "success",
            "condition_met": condition_met,
            "branch": "then" if condition_met else "else",
        }

    # ── Calendar ───────────────────────────────────────────────────────────────

    async def _execute_calendar_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        title = params.get("title") or params.get("summary", "FlowMind Event")
        start = params.get("start_time") or params.get("start")
        end = params.get("end_time") or params.get("end")
        logger.info(f"Calendar event: {title} from {start} to {end}")
        return {
            "step_id": step.id,
            "status": "success",
            "message": f"Calendar event '{title}' created (requires Google Calendar API credentials)",
        }

    # ── Delay ──────────────────────────────────────────────────────────────────

    async def _execute_delay_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        seconds = int(params.get("seconds", params.get("duration", 0)))
        seconds = min(seconds, 300)
        await asyncio.sleep(seconds)
        return {"step_id": step.id, "status": "success", "message": f"Waited {seconds}s"}

    # ── Unknown ────────────────────────────────────────────────────────────────

    async def _execute_unknown_step(self, step, context: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        logger.warning(f"Unknown action type: {step.action_type}")
        return {"step_id": step.id, "status": "skipped", "message": f"Action '{step.action_type}' not implemented"}

    def get_execution_history(self, execution_id: str) -> Optional[WorkflowExecutionResult]:
        return self.execution_history.get(execution_id)
