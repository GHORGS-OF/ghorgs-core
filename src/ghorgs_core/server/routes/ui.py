"""
Web UI routes for GHORGS dashboard.

Serves Jinja2 templates with Alpine.js interactivity.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# Get templates directory from ui package
from ghorgs_core.ui import get_templates_dir

router = APIRouter()

# Initialize Jinja2 templates
templates = Jinja2Templates(directory=str(get_templates_dir()))


@router.get("/", response_class=HTMLResponse, tags=["UI"])
async def index(request: Request) -> HTMLResponse:
    """
    Root UI endpoint - redirects to organizations list.
    
    Args:
        request: FastAPI request object
        
    Returns:
        HTML response with organizations list page
    """
    return templates.TemplateResponse("orgs/list.html", {"request": request})


@router.get("/orgs", response_class=HTMLResponse, tags=["UI"])
async def orgs_list(request: Request) -> HTMLResponse:
    """
    Display organizations list page.
    
    Shows all configured organizations with search and sort functionality.
    Uses Alpine.js for client-side interactivity.
    
    Args:
        request: FastAPI request object
        
    Returns:
        HTML response with organizations list page
    """
    return templates.TemplateResponse("orgs/list.html", {"request": request})


@router.get("/orgs/{login}", response_class=HTMLResponse, tags=["UI"])
async def org_detail(request: Request, login: str) -> HTMLResponse:
    """
    Display single organization detail page.
    
    Shows full metadata for a specific organization including stats,
    description, and sync functionality.
    
    Args:
        request: FastAPI request object
        login: Organization login/identifier
        
    Returns:
        HTML response with organization detail page
    """
    return templates.TemplateResponse(
        "orgs/detail.html", 
        {"request": request, "login": login}
    )
