import json
import re
import logging
from typing import Any
from app.config import settings

logger = logging.getLogger(__name__)


def _extract_json(text: str) -> dict:
    """Parse JSON from LLM output, repairing common issues."""
    from json_repair import repair_json
    # Strip markdown fences
    text = re.sub(r"```(?:json)?\s*", "", text).strip().rstrip("`").strip()
    repaired = repair_json(text)
    return json.loads(repaired)


class MockLLMClient:
    """Mock LLM client for local development without API keys."""
    
    def invoke(self, input_data: Any, config: Any = None, **kwargs: Any) -> Any:
        from dataclasses import dataclass
        
        @dataclass
        class MockResponse:
            content: str
            
        # Extract prompt text from input (if it's a prompt template or message)
        prompt_str = str(input_data)
        
        if "structure" in prompt_str.lower() or "parse" in prompt_str.lower():
            # Mock parse response
            mock_data = {
                "title": "Automated Email Digest",
                "trigger": "schedule",
                "trigger_config": {"schedule": "0 9 * * 1"},
                "steps": [
                    {
                        "id": "step_1",
                        "action_type": "email",
                        "description": "Fetch unread emails",
                        "parameters": {"filter": "unread", "limit": 10},
                        "order": 1
                    },
                    {
                        "id": "step_2",
                        "action_type": "slack",
                        "description": "Send digest to Slack",
                        "parameters": {"channel": "#general", "message": "Here is your email digest"},
                        "order": 2
                    }
                ]
            }
            return MockResponse(content=json.dumps(mock_data))
        
        if "python code" in prompt_str.lower() or "execute" in prompt_str.lower():
            # Mock code generation
            return MockResponse(content="print('Executing mock workflow...')\nimport asyncio\nasync def run():\n    print('Step 1: Fetching emails')\n    await asyncio.sleep(1)\n    print('Step 2: Sending Slack message')\nasyncio.run(run())")

        if "review" in prompt_str.lower() or "enhance" in prompt_str.lower():
            # Mock validation response
            mock_data = {
                "is_valid": True,
                "issues": [],
                "suggestions": ["Add a retry mechanism for Slack", "Include sender name in digest"],
                "enhanced_workflow": {},
                "confidence_score": 95
            }
            return MockResponse(content=json.dumps(mock_data))
            
        if "summarize" in prompt_str.lower() or "digest" in prompt_str.lower():
            # Mock summarization response
            return MockResponse(content="""Here is your Weekly Email Digest:
1. **Support Ticket #492**: Customer requesting refund for order #102. (Priority: High)
2. **Project Update**: Team meeting moved to Wednesday at 2 PM.
3. **News**: 5 new items in your 'Tech Trends' personalized feed.
4. **Security**: New login detected from Chrome on MacOS.
""")
            
        return MockResponse(content="{}")

    def __or__(self, other):
        # Support for Runnable sequence (prompt | client)
        if hasattr(other, "invoke"):
            # This is a bit backwards for Runnable, but simple for our mock
            return self
        return self


class LLMService:
    """Service for interacting with LLM providers."""

    def __init__(self):
        self.provider = settings.llm_provider
        self.model_name = settings.model_name
        self._initialize_client()

    def _initialize_client(self):
        # Check for mock mode or placeholders
        is_placeholder = (
            (self.provider == "anthropic" and (not settings.anthropic_api_key or "your_anthropic_api_key" in settings.anthropic_api_key)) or
            (self.provider == "openai" and (not settings.openai_api_key or "your_openai_api_key" in settings.openai_api_key))
        )
        
        if settings.use_mock_llm or is_placeholder:
            logger.info(f"Using Mock LLM client (mode: {settings.use_mock_llm}, placeholder: {is_placeholder})")
            self.client = MockLLMClient()
            return

        if self.provider == "anthropic":
            try:
                from langchain_anthropic import ChatAnthropic
                if not settings.anthropic_api_key or settings.anthropic_api_key.startswith("sk-ant-placeholder"):
                    logger.warning("Anthropic API key not configured.")
                    self.client = None
                else:
                    self.client = ChatAnthropic(
                        api_key=settings.anthropic_api_key,
                        model=self.model_name,
                        temperature=0.3,
                    )
            except ImportError:
                logger.error("langchain-anthropic not installed.")
                raise
        elif self.provider == "openai":
            try:
                from langchain_openai import ChatOpenAI
                if not settings.openai_api_key or settings.openai_api_key.startswith("sk-placeholder"):
                    logger.warning("OpenAI API key not configured.")
                    self.client = None
                else:
                    self.client = ChatOpenAI(
                        api_key=settings.openai_api_key,
                        model=self.model_name,
                        temperature=0.3,
                    )
            except ImportError:
                logger.error("langchain-openai not installed.")
                raise
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def parse_workflow_description(self, description: str) -> dict:
        from langchain_core.prompts import PromptTemplate

        prompt_template = PromptTemplate(
            template="""You are an expert workflow automation specialist. Parse this workflow description into structured steps.

Description: {description}

Return ONLY a raw JSON object (no markdown, no code fences, no comments) with these exact keys:
- title: short workflow title (string)
- trigger: one of "manual", "schedule", "webhook" (string)
- trigger_config: object with trigger details, e.g. {{"schedule": "0 9 * * mon"}} for Monday 9am, or {{"interval": "10"}} for every 10 minutes. Use day names (mon, tue, wed, thu, fri, sat, sun) for cron schedules.
- steps: array of objects, each with:
  - id: "step_1", "step_2", etc.
  - action_type: one of email (SENDING ONLY), slack (SENDING ONLY), gmail_fetch (GETTING/READING emails - supports 'sender', 'keywords', 'limit' parameters. IMPORTANT: Set 'limit' between 5-15 for summarization to avoid token limits.), http, calendar, database, conditional, delay, webhook, log, notification, archive, transform, filter, summarize
  - description: what this step does
  - parameters: object of key-value pairs (EVERY step MUST have this object, even if empty {{}})
  - order: integer starting from 1

Output only valid JSON. No explanations, no markdown, no comments. Ensure all 'parameters' objects are present and populated with logical defaults if necessary.""",
            input_variables=["description"]
        )

        chain = prompt_template | self.client
        result = chain.invoke({"description": description})
        return _extract_json(result.content)

    def generate_code_snippet(self, workflow: dict) -> str:
        from langchain_core.prompts import PromptTemplate

        prompt_template = PromptTemplate(
            template="""Generate Python code to execute this workflow:

Workflow:
{workflow}

Requirements:
- Use asyncio for concurrency where applicable
- Include error handling and logging
- Use environment variables for API keys
- Handle rate limiting and retries

Return only the Python code, no explanations.""",
            input_variables=["workflow"]
        )

        chain = prompt_template | self.client
        result = chain.invoke({"workflow": str(workflow)})
        return result.content

    def validate_and_enhance_workflow(self, workflow: dict) -> dict:
        from langchain_core.prompts import PromptTemplate

        prompt_template = PromptTemplate(
            template="""Review and enhance this workflow structure:

Workflow:
{workflow}

Return ONLY a raw JSON object (no markdown, no code fences, no comments) with these exact keys:
- is_valid: boolean (true if workflow is logical and executable. Only set to false if critical steps are missing or logic is broken).
- issues: array of strings describing problems (empty array if none). NOTE: Empty values for 'sender' or 'keywords' are VALID and represent a "fetch all" request—do NOT report them as issues.
- suggestions: array of strings with improvement ideas
- enhanced_workflow: improved version of the workflow object. If any step is missing the 'parameters' field, you MUST add it here (e.g., "parameters": {{}}).
- confidence_score: integer 0-100

Output only valid JSON. No explanations, no markdown, no comments.""",
            input_variables=["workflow"]
        )

        chain = prompt_template | self.client
        result = chain.invoke({"workflow": str(workflow)})
        return _extract_json(result.content)
    def generate_summary(self, text: str, context: str = "") -> str:
        """Generate a summary of the provided text."""
        from langchain_core.prompts import PromptTemplate

        prompt_template = PromptTemplate(
            template="""You are a helpful workflow assistant. Please summarize the provided content.
            
IMPORTANT: If the content appears to be a "simulated" or "test" request (like "Simulating summary for..."), please generate a HIGHLY REALISTIC sample summary/digest of what a typical user would expect to see (e.g., a mix of 3-4 project updates, support tickets, and news). 

Context/Instructions:
{context}

Content to process:
{text}

Provide a concise, professional summary that WoW's the user.""",
            input_variables=["text", "context"]
        )

        chain = prompt_template | self.client
        result = chain.invoke({"text": text, "context": context})
        return result.content
