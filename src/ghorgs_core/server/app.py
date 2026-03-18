"""
FastAPI application factory for GHORGS API.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ghorgs_core.config import GhorgsConfig, load_config
from ghorgs_core.server.routes import orgs, ui


# Global config instance
_config: GhorgsConfig | None = None


def get_config() -> GhorgsConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = load_config()
    return _config


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan manager.
    
    Handles startup and shutdown logic.
    """
    # Startup
    config = get_config()
    app.state.config = config
    print(f"GHORGS API starting on {config.server_host}:{config.server_port}")
    print(f"Configured organizations: {len(config.organizations)}")

    yield

    # Shutdown
    print("GHORGS API shutting down")


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI app
    """
    app = FastAPI(
        title="GHORGS API",
        description="GitHub Organization Resource Graph System",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # TODO: Configure this properly
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    # API routes under /api prefix
    app.include_router(orgs.router, prefix="/api/orgs", tags=["organizations"])
    
    # UI routes (no prefix, at root level)
    app.include_router(ui.router)

    # API info endpoint
    @app.get("/api", tags=["API"])
    async def api_info() -> dict[str, Any]:
        """API information endpoint."""
        return {
            "name": "GHORGS API",
            "version": "0.1.0",
            "docs": "/docs",
            "health": "/health",
        }

    # Health check endpoint
    @app.get("/health")
    async def health() -> dict[str, str]:
        """Health check endpoint."""
        return {"status": "healthy"}

    return app


# Create app instance
app = create_app()


def main() -> None:
    """Run the server directly (for development)."""
    import uvicorn

    config = get_config()
    uvicorn.run(
        "ghorgs_core.server.app:app",
        host=config.server_host,
        port=config.server_port,
        reload=config.debug,
    )


if __name__ == "__main__":
    main()
