from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class ActionType(str, Enum):
    """Supported workflow action types."""
    EMAIL = "email"
    SLACK = "slack"
    HTTP = "http"
    CALENDAR = "calendar"
    DATABASE = "database"
    CONDITIONAL = "conditional"
    DELAY = "delay"
    WEBHOOK = "webhook"
    LOG = "log"
    NOTIFICATION = "notification"
    ARCHIVE = "archive"
    TRANSFORM = "transform"
    FILTER = "filter"


class WorkflowStep(BaseModel):
    """A single step in a workflow."""
    id: str = Field(..., description="Unique identifier for this step")
    action_type: str = Field(..., description="Type of action to perform")
    description: str = Field(..., description="Human-readable description of the step")
    config: Dict[str, Any] = Field(default_factory=dict, description="Configuration for this action")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters extracted from natural language")
    order: int = Field(..., description="Execution order")
    depends_on: Optional[List[str]] = Field(default=None, description="Step IDs this step depends on")
    
    class Config:
        use_enum_values = True


class Workflow(BaseModel):
    """Complete workflow definition."""
    id: str = Field(..., description="Unique workflow identifier")
    title: str = Field(..., description="Workflow title")
    description: str = Field(..., description="User's original natural language description")
    steps: List[WorkflowStep] = Field(default_factory=list, description="Ordered workflow steps")
    trigger: str = Field(default="manual", description="Trigger type (manual, schedule, webhook)")
    trigger_config: Dict[str, Any] = Field(default_factory=dict, description="Trigger configuration")
    enabled: bool = Field(default=True, description="Whether workflow is active")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    created_by: Optional[str] = Field(default=None, description="User who created the workflow")
    execution_count: int = Field(default=0, description="Number of times executed")
    last_executed: Optional[datetime] = Field(default=None, description="Last execution time")
    
    class Config:
        use_enum_values = True


class WorkflowParsedResponse(BaseModel):
    """Response from LLM workflow parsing."""
    success: bool
    workflow: Optional[Workflow] = None
    parsed_steps: List[WorkflowStep] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="Confidence in parsing (0-1)")
    errors: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    raw_parsing: Dict[str, Any] = Field(default_factory=dict, description="Raw LLM output for debugging")


class WorkflowExecutionRequest(BaseModel):
    """Request to execute a workflow."""
    workflow_id: Optional[str] = None
    context: Dict[str, Any] = Field(default_factory=dict, description="Execution context/variables")
    dry_run: bool = Field(default=False, description="Simulate without executing")


class WorkflowExecutionResult(BaseModel):
    """Result of workflow execution."""
    workflow_id: str
    execution_id: str
    status: str  # success, failed, partial
    steps_completed: int
    total_steps: int
    results: List[Dict[str, Any]] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    execution_time_ms: float
    started_at: datetime
    completed_at: datetime
