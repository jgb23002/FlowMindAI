"""Main FastAPI application entry point."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from app.config import settings
from app.api import workflows

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Natural Language Workflow Automation API",
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.example.com"]
)

# Include routers
app.include_router(workflows.router)


@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "app": settings.app_name,
        "version": settings.version,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/workflows/health",
    }


@app.on_event("startup")
async def startup_event():
    """Handle startup events."""
    logger.info(f"Starting {settings.app_name} (v{settings.version})")
    logger.info(f"LLM Provider: {settings.llm_provider}")
    logger.info(f"Environment: {settings.environment}")
    
    # Start the background scheduler
    from app.services.scheduler import scheduler_service
    scheduler_service.start()
    scheduler_service.load_all_jobs()


@app.on_event("shutdown")
async def shutdown_event():
    """Handle shutdown events."""
    logger.info(f"Shutting down {settings.app_name}")
    from app.services.scheduler import scheduler_service
    scheduler_service.shutdown()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
