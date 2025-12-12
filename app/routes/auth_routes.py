# app/routes/auth_routes.py
from fastapi import APIRouter, HTTPException, status
from app.schemas.auth import LoginRequest, TokenResponse
from app.core.db import ORGS_COLLECTION
from app.core.security import verify_password, create_access_token
from datetime import timedelta

router = APIRouter(tags=["auth"])

@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(payload: LoginRequest):
    # Find admin across master metadata
    org = await ORGS_COLLECTION.find_one({"admin.email": payload.email})
    if not org:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    admin = org["admin"]
    if not verify_password(payload.password, admin["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token_data = {
        "sub": admin["email"],
        "role": "admin",
        "org_id": str(org["_id"]),
        "org_name": org["organization_name"]
    }

    access_token = create_access_token(token_data, expires_delta=timedelta(minutes=120))
    return {"access_token": access_token, "token_type": "bearer"}
