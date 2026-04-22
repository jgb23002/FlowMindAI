import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.workflow import (
    Workflow,
    WorkflowParsedResponse,
    WorkflowExecutionRequest,
    WorkflowExecutionResult,
)
from app.db.database import get_db, engine, Base
from app.db.models_db import WorkflowDB, ExecutionDB
from app.services.workflow_parser import WorkflowParser
from app.services.workflow_executor import WorkflowExecutor
import asyncio
from app.services.scheduler import scheduler_service

# Ensure tables are created
Base.metadata.create_all(bind=engine)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/workflows", tags=["Workflows"])

# Initialize services
parser = WorkflowParser()
executor = WorkflowExecutor()


@router.post("/parse", response_model=Dict[str, Any])
async def parse_workflow_description(request: Dict[str, str], db: Session = Depends(get_db)):
    """Parse a natural language workflow description."""
    description = request.get("description", "").strip()
    
    if not description:
        raise HTTPException(status_code=400, detail="Description is required")
    
    if len(description) < 10:
        raise HTTPException(status_code=400, detail="Description is too short")
    
    try:
        response = parser.parse_with_feedback(description)
        
        # Store the workflow if parsing was successful
        if response.get("success") and response.get("workflow"):
            workflow_data = response["workflow"]
            # Save to database
            db_workflow = WorkflowDB(
                id=workflow_data["id"],
                title=workflow_data["title"],
                description=workflow_data["description"],
                steps=workflow_data["steps"],
                trigger=workflow_data.get("trigger", "manual"),
                trigger_config=workflow_data.get("trigger_config", {}),
                enabled=workflow_data.get("enabled", True),
                created_by=workflow_data.get("created_by")
            )
            # Use merge to handle duplicates if same ID is generated
            db.merge(db_workflow)
            db.commit()
            
            # Sync with scheduler
            if db_workflow.trigger == "schedule" and db_workflow.enabled:
                await scheduler_service.add_workflow_job(db_workflow)
                
            response["workflow_id"] = workflow_data["id"]
        
        return response
    
    except Exception as e:
        logger.error(f"Error parsing workflow: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")


@router.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str, db: Session = Depends(get_db)):
    """Retrieve a stored workflow by ID."""
    db_workflow = db.query(WorkflowDB).filter(WorkflowDB.id == workflow_id).first()
    if not db_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return db_workflow


@router.get("/workflows")
async def list_workflows(db: Session = Depends(get_db)):
    """List all stored workflows."""
    workflows = db.query(WorkflowDB).all()
    return {
        "count": len(workflows),
        "workflows": workflows
    }


@router.put("/workflows/{workflow_id}")
async def update_workflow(workflow_id: str, workflow_data: Dict[str, Any], db: Session = Depends(get_db)):
    """Update a workflow."""
    db_workflow = db.query(WorkflowDB).filter(WorkflowDB.id == workflow_id).first()
    if not db_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    try:
        for key, value in workflow_data.items():
            if hasattr(db_workflow, key):
                setattr(db_workflow, key, value)
        
        db.commit()
        db.refresh(db_workflow)
        
        # Sync with scheduler
        if db_workflow.trigger == "schedule":
            if db_workflow.enabled:
                await scheduler_service.add_workflow_job(db_workflow)
            else:
                scheduler_service.remove_workflow_job(db_workflow.id)
        else:
            # If changed from schedule to other, remove job
            scheduler_service.remove_workflow_job(db_workflow.id)
            
        return db_workflow
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/workflows/{workflow_id}")
async def delete_workflow(workflow_id: str, db: Session = Depends(get_db)):
    """Delete a workflow."""
    db_workflow = db.query(WorkflowDB).filter(WorkflowDB.id == workflow_id).first()
    if not db_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    db.delete(db_workflow)
    db.commit()
    return {"message": "Workflow deleted", "workflow_id": workflow_id}


@router.post("/execute/{workflow_id}")
async def execute_workflow(
    workflow_id: str,
    request: WorkflowExecutionRequest,
    db: Session = Depends(get_db)
):
    """Execute a workflow and save results to DB."""
    db_workflow = db.query(WorkflowDB).filter(WorkflowDB.id == workflow_id).first()
    if not db_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Convert DB model to Pydantic for the executor
    workflow = Workflow(
        id=db_workflow.id,
        title=db_workflow.title,
        description=db_workflow.description,
        steps=db_workflow.steps,
        trigger=db_workflow.trigger,
        trigger_config=db_workflow.trigger_config,
        enabled=db_workflow.enabled,
        created_at=db_workflow.created_at,
        updated_at=db_workflow.updated_at
    )
    
    try:
        # Execute
        result = await executor.execute(
            workflow,
            context=request.context,
            dry_run=request.dry_run
        )
        
        # Save execution to DB
        db_execution = ExecutionDB(
            execution_id=result.execution_id,
            workflow_id=result.workflow_id,
            status=result.status,
            steps_completed=result.steps_completed,
            total_steps=result.total_steps,
            results=result.results,
            errors=result.errors,
            execution_time_ms=result.execution_time_ms,
            started_at=result.started_at,
            completed_at=result.completed_at
        )
        db.add(db_execution)
        
        # Update workflow stats
        if not request.dry_run:
            db_workflow.execution_count += 1
            db_workflow.last_executed = result.completed_at
            
        db.commit()
        
        return result
    
    except Exception as e:
        logger.error(f"Error executing workflow: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")


@router.get("/execution/{execution_id}")
async def get_execution_status(execution_id: str, db: Session = Depends(get_db)):
    """Get the status of a workflow execution from DB."""
    db_execution = db.query(ExecutionDB).filter(ExecutionDB.execution_id == execution_id).first()
    
    if not db_execution:
        # Fallback to executor's in-memory history if not in DB yet (for very recent ones)
        result = executor.get_execution_history(execution_id)
        if not result:
            raise HTTPException(status_code=404, detail="Execution not found")
        return result
    
    return db_execution


@router.post("/validate")
async def validate_workflow(workflow_data: Dict[str, Any]):
    """Validate a workflow structure."""
    try:
        workflow = Workflow(**workflow_data)
        
        issues = []
        warnings = []
        
        # Basic validation
        if not workflow.steps:
            issues.append("Workflow has no steps")
        
        if len(workflow.steps) > 100:
            warnings.append("Workflow has more than 100 steps (may be slow)")
        
        # Check dependencies
        step_ids = {s.id for s in workflow.steps}
        for step in workflow.steps:
            if step.depends_on:
                for dep in step.depends_on:
                    if dep not in step_ids:
                        issues.append(f"Step {step.id} depends on non-existent step {dep}")
        
        is_valid = len(issues) == 0
        
        return {
            "is_valid": is_valid,
            "issues": issues,
            "warnings": warnings,
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e)}")


@router.delete("/workflows/{workflow_id}")
async def delete_workflow(workflow_id: str, db: Session = Depends(get_db)):
    """Delete a workflow."""
    db_workflow = db.query(WorkflowDB).filter(WorkflowDB.id == workflow_id).first()
    if not db_workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    try:
        # Remove from scheduler
        scheduler_service.remove_workflow_job(workflow_id)
        
        db.delete(db_workflow)
        db.commit()
        return {"success": True, "message": "Workflow deleted"}
    except Exception as e:
        logger.error(f"Error deleting workflow: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")


@router.get("/debug/scheduler")
async def debug_scheduler():
    """Inspect the background scheduler state."""
    jobs = scheduler_service.scheduler.get_jobs()
    job_list = []
    for job in jobs:
        job_list.append({
            "id": job.id,
            "next_run": str(job.next_run_time) if job.next_run_time else None,
            "trigger": str(job.trigger)
        })
    return {
        "running": scheduler_service.started,
        "job_count": len(job_list),
        "jobs": job_list,
        "current_time": str(datetime.utcnow())
    }


@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint."""
    workflow_count = db.query(WorkflowDB).count()
    return {
        "status": "healthy",
        "service": "FlowMind AI - Workflow Service",
        "workflows_stored": workflow_count,
        "database": "connected"
    }
