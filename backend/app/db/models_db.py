import json
from sqlalchemy import Column, String, Integer, DateTime, Boolean, JSON, Float
from sqlalchemy.sql import func
from .database import Base

class WorkflowDB(Base):
    __tablename__ = "workflows"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String)
    # JSON column handles the nested lists/dicts (steps, trigger_config)
    steps = Column(JSON, default=list)
    trigger = Column(String, default="manual")
    trigger_config = Column(JSON, default=dict)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    created_by = Column(String, nullable=True)
    execution_count = Column(Integer, default=0)
    last_executed = Column(DateTime(timezone=True), nullable=True)

class ExecutionDB(Base):
    __tablename__ = "executions"

    execution_id = Column(String, primary_key=True, index=True)
    workflow_id = Column(String, index=True)
    status = Column(String)
    steps_completed = Column(Integer)
    total_steps = Column(Integer)
    results = Column(JSON, default=list)
    errors = Column(JSON, default=list)
    execution_time_ms = Column(Float)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
