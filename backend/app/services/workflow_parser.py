import logging
import json
import uuid
from datetime import datetime
from typing import Optional
from app.models.workflow import Workflow, WorkflowStep, WorkflowParsedResponse, ActionType
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class WorkflowParser:
    """Parses natural language descriptions into structured workflows."""
    
    def __init__(self):
        """Initialize the workflow parser."""
        self.llm_service = LLMService()
    
    def parse(self, description: str, user_id: Optional[str] = None) -> WorkflowParsedResponse:
        """
        Parse a natural language workflow description.
        
        Args:
            description: Natural language description of the workflow
            user_id: Optional user identifier
            
        Returns:
            WorkflowParsedResponse with parsed workflow and metadata
        """
        try:
            # Get initial parsing from LLM
            raw_parsing = self.llm_service.parse_workflow_description(description)
            
            # Validate and enhance the parsing
            enhanced = self.llm_service.validate_and_enhance_workflow(raw_parsing)
            
            # Extract enhanced workflow
            workflow_data = enhanced.get("enhanced_workflow", raw_parsing)
            
            # Build workflow object
            workflow_id = str(uuid.uuid4())
            
            # Parse steps
            steps = []
            for step_data in workflow_data.get("steps", []):
                step = WorkflowStep(
                    id=step_data.get("id", f"step_{len(steps)+1}"),
                    action_type=step_data.get("action_type", "http"),
                    description=step_data.get("description", ""),
                    config=step_data.get("config", {}),
                    parameters=step_data.get("parameters", {}),
                    order=step_data.get("order", len(steps) + 1),
                    depends_on=step_data.get("depends_on"),
                )
                steps.append(step)
            
            # Create workflow
            workflow = Workflow(
                id=workflow_id,
                title=workflow_data.get("title", "Untitled Workflow"),
                description=description,
                steps=sorted(steps, key=lambda x: x.order),
                trigger=workflow_data.get("trigger", "manual"),
                trigger_config=workflow_data.get("trigger_config", {}),
                created_by=user_id,
            )
            
            # Build response
            response = WorkflowParsedResponse(
                success=enhanced.get("is_valid", True),
                workflow=workflow,
                parsed_steps=workflow.steps,
                confidence=enhanced.get("confidence_score", 85) / 100.0,
                errors=enhanced.get("issues", []),
                suggestions=enhanced.get("suggestions", []),
                raw_parsing=raw_parsing,
            )
            
            logger.info(f"Successfully parsed workflow: {workflow_id}")
            return response
            
        except Exception as e:
            logger.error(f"Error parsing workflow: {str(e)}")
            return WorkflowParsedResponse(
                success=False,
                errors=[str(e)],
                suggestions=["Please try rephrasing your workflow description"],
            )
    
    def parse_with_feedback(self, description: str, user_id: Optional[str] = None) -> dict:
        """
        Parse workflow with detailed feedback for UI presentation.
        
        Args:
            description: Natural language description
            user_id: Optional user identifier
            
        Returns:
            Dictionary with workflow and user feedback
        """
        response = self.parse(description, user_id)
        
        return {
            "success": response.success,
            "workflow": response.workflow.model_dump() if response.workflow else None,
            "steps_count": len(response.parsed_steps),
            "confidence_score": f"{int(response.confidence * 100)}%",
            "issues": response.errors,
            "suggestions": response.suggestions,
            "requires_review": response.confidence < 0.8,
        }
