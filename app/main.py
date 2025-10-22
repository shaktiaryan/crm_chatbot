"""
FastAPI main application for AI-Powered Insurance Customer Management System
"""
import logging

# Ensure all logs at INFO level or lower are printed to the console
logging.basicConfig(
    level=logging.INFO,  # Change to logging.DEBUG for even more detail
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import uvicorn
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import init_db
from app.api.endpoints import auth, chat, customers, policies, claims, users
from app.api.endpoints.rag import router as rag_router
from app.api.middleware.logging import LoggingMiddleware
# Ensure agents are registered at startup
import app.agents.registry  # registers built-in agents with the global orchestrator


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    await init_db()
    print("Database initialized")
    yield
    # Shutdown
    print("Application shutting down")


# Create FastAPI app with lifespan
app = FastAPI(
    title="AI-Powered Insurance CRM API",
    description="Intelligent customer management system for insurance companies with AI agents",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Frontend development server
        "http://127.0.0.1:3000",  # Alternative localhost
        "https://your-production-domain.com"  # Production domain
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

app.add_middleware(LoggingMiddleware)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(customers.router, prefix="/api/v1/customers", tags=["customers"])
app.include_router(policies.router, prefix="/api/v1/policies", tags=["policies"])
app.include_router(claims.router, prefix="/api/v1/claims", tags=["claims"])

app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(rag_router, prefix="/api/v1/rag", tags=["rag"])





@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI-Powered Insurance Customer Management System API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "environment": settings.ENVIRONMENT}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
        log_level="info"
    )