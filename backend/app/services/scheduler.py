import logging
from typing import Dict, Any, List, Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models_db import WorkflowDB
from app.services.workflow_executor import WorkflowExecutor

logger = logging.getLogger(__name__)

class SchedulerService:
    """Manages background execution of scheduled workflows."""
    
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SchedulerService, cls).__new__(cls)
            cls._instance.scheduler = AsyncIOScheduler()
            cls._instance.executor = WorkflowExecutor()
            cls._instance.started = False
        return cls._instance

    def start(self):
        """Start the background scheduler."""
        if not self.started:
            self.scheduler.start()
            self.started = True
            logger.info("Background scheduler started.")

    def shutdown(self):
        """Shut down the background scheduler."""
        if self.started:
            self.scheduler.shutdown()
            self.started = False
            logger.info("Background scheduler shut down.")

    async def add_workflow_job(self, workflow: Any):
        """Add a workflow to the scheduler based on its trigger_config."""
        if workflow.trigger != "schedule" or not workflow.enabled:
            return

        workflow_id = workflow.id
        config = workflow.trigger_config or {}
        
        # Remove existing job if it exists
        self.remove_workflow_job(workflow_id)

        try:
            # Handle Cron (e.g. "0 9 * * 1")
            if "schedule" in config:
                cron_str = config["schedule"]
                # Basic validation/parsing of cron string
                trigger = CronTrigger.from_crontab(cron_str)
                self.scheduler.add_job(
                    self._run_workflow,
                    trigger,
                    args=[workflow_id],
                    id=workflow_id,
                    replace_existing=True,
                    misfire_grace_time=60  # Allow 1 minute window if server is busy
                )
                job = self.scheduler.get_job(workflow_id)
                logger.info(f"Scheduled workflow {workflow_id} with cron: {cron_str}. Next run: {job.next_run_time if job else 'Unknown'}")
            
            # Handle Interval (e.g. every 10 minutes)
            elif "interval" in config:
                minutes = int(config["interval"])
                self.scheduler.add_job(
                    self._run_workflow,
                    IntervalTrigger(minutes=minutes),
                    args=[workflow_id],
                    id=workflow_id,
                    replace_existing=True,
                    misfire_grace_time=60  # Allow 1 minute window if server is busy
                )
                job = self.scheduler.get_job(workflow_id)
                logger.info(f"Scheduled workflow {workflow_id} with interval: {minutes}m. Next run: {job.next_run_time if job else 'Unknown'}")
                
        except Exception as e:
            logger.error(f"Failed to schedule workflow {workflow_id}: {str(e)}")

    def remove_workflow_job(self, workflow_id: str):
        """Remove a workflow job from the scheduler."""
        try:
            if self.scheduler.get_job(workflow_id):
                self.scheduler.remove_job(workflow_id)
                logger.info(f"Removed workflow {workflow_id} from scheduler.")
        except Exception as e:
            logger.error(f"Error removing job {workflow_id}: {str(e)}")

    async def _run_workflow(self, workflow_id: str):
        """Internal method called by the scheduler to execute a workflow."""
        logger.info(f"Scheduled execution triggered for workflow: {workflow_id}")
        
        db = SessionLocal()
        try:
            workflow_db = db.query(WorkflowDB).filter(WorkflowDB.id == workflow_id).first()
            if not workflow_db or not workflow_db.enabled:
                logger.warning(f"Workflow {workflow_id} triggered but not found or disabled.")
                if not workflow_db:
                    self.remove_workflow_job(workflow_id)
                return

            # Execute the workflow
            # Note: We pass the DB model which the executor will handle
            result = await self.executor.execute(workflow_db)
            logger.info(f"Scheduled execution of {workflow_id} finished with status: {result.status}")
            
        except Exception as e:
            logger.error(f"Error in scheduled execution of {workflow_id}: {str(e)}")
        finally:
            db.close()

    def load_all_jobs(self):
        """Load all enabled scheduled workflows from the database."""
        db = SessionLocal()
        try:
            workflows = db.query(WorkflowDB).filter(
                WorkflowDB.trigger == "schedule",
                WorkflowDB.enabled == True
            ).all()
            
            import asyncio
            loop = asyncio.get_event_loop()
            
            for wf in workflows:
                # We use create_task because add_workflow_job is async
                loop.create_task(self.add_workflow_job(wf))
                
            logger.info(f"Loaded {len(workflows)} scheduled jobs from database.")
        finally:
            db.close()

# Singleton instance
scheduler_service = SchedulerService()
