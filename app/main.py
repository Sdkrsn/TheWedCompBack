# app/main.py
from fastapi import FastAPI
from app.routes.org_routes import router as org_router
from app.routes.auth_routes import router as auth_router
from app.core.db import master_db

app = FastAPI(title="Org Management - Multi-tenant (Mongo)")

app.include_router(auth_router)
app.include_router(org_router)

@app.get("/")
async def root():
    return {"ok": True, "message": "Org management API running"}
