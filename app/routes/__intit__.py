# app/routes/__init__.py
# Re-export routers so `from app.routes import org_routes, auth_routes` works

from .org_routes import router as org_routes
from .auth_routes import router as auth_routes

__all__ = ["org_routes", "auth_routes"]
