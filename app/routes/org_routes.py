# app/routes/org_routes.py
from fastapi import APIRouter, HTTPException, Depends, status
from app.schemas.org import OrgCreate, OrgResponse
from app.core.db import ORGS_COLLECTION, master_db
from app.core.security import hash_password, verify_password
from app.utils.collections import make_collection_name, create_org_collection, drop_org_collection, rename_org_collection
from app.core.security import create_access_token
from typing import Optional
from bson import ObjectId

router = APIRouter(prefix="/org", tags=["org"])

@router.post("/create", response_model=OrgResponse, status_code=status.HTTP_201_CREATED)
async def create_org(payload: OrgCreate):
    org_name = payload.organization_name.strip()
    coll_name = make_collection_name(org_name)

    # 1) Check if org exists
    existing = await ORGS_COLLECTION.find_one({"organization_name": org_name})
    if existing:
        raise HTTPException(status_code=400, detail="Organization already exists")

    # 2) Create org collection
    await create_org_collection(coll_name)

    # 3) Hash password and create admin user record inside master OR store admin ref
    hashed = hash_password(payload.password)
    admin_doc = {
        "email": payload.email,
        "password": hashed,
        "created_at": __import__("datetime").datetime.utcnow()
    }

    # Option A: store admin inside master metadata (simple)
    org_doc = {
        "organization_name": org_name,
        "collection_name": coll_name,
        "admin": admin_doc,
        "created_at": __import__("datetime").datetime.utcnow()
    }

    res = await ORGS_COLLECTION.insert_one(org_doc)
    return OrgResponse(organization_name=org_name, collection_name=coll_name, admin_email=payload.email)

@router.get("/get", response_model=OrgResponse)
async def get_org(organization_name: str):
    org = await ORGS_COLLECTION.find_one({"organization_name": organization_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return OrgResponse(organization_name=org["organization_name"], collection_name=org["collection_name"], admin_email=org["admin"]["email"])

@router.put("/update", response_model=OrgResponse)
async def update_org(organization_name: str, email: Optional[str] = None, password: Optional[str] = None, new_organization_name: Optional[str] = None):
    org = await ORGS_COLLECTION.find_one({"organization_name": organization_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    update_doc = {}
    if email:
        update_doc["admin.email"] = email
    if password:
        update_doc["admin.password"] = hash_password(password)
    if new_organization_name:
        # check new name not exists
        if await ORGS_COLLECTION.find_one({"organization_name": new_organization_name}):
            raise HTTPException(status_code=400, detail="New organization name already exists")
        new_coll_name = make_collection_name(new_organization_name)
        # rename collection (copy strategy)
        await rename_org_collection(org["collection_name"], new_coll_name)
        update_doc["organization_name"] = new_organization_name
        update_doc["collection_name"] = new_coll_name

    if update_doc:
        await ORGS_COLLECTION.update_one({"_id": org["_id"]}, {"$set": update_doc})

    updated = await ORGS_COLLECTION.find_one({"_id": org["_id"]})
    return OrgResponse(organization_name=updated["organization_name"], collection_name=updated["collection_name"], admin_email=updated["admin"]["email"])

@router.delete("/delete")
async def delete_org(organization_name: str, token: str = None):
    # For assignment: allow deletion only if authenticated admin from that org.
    # Here we expect the frontend to send a bearer token in header; but to keep router simple:
    # In production use fastapi.security to extract the bearer token. For now accept token param (or implement a dependency).
    if not token:
        raise HTTPException(status_code=401, detail="Missing token (pass as query param 'token' for this demo)")

    # decode token
    from jose import jwt, JWTError
    from app.core.security import JWT_SECRET, JWT_ALGORITHM
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    org = await ORGS_COLLECTION.find_one({"organization_name": organization_name})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    # check token org matches
    if payload.get("org_name") != organization_name or payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized to delete this organization")

    # drop the organization's collection
    await drop_org_collection(org["collection_name"])

    # remove master metadata
    await ORGS_COLLECTION.delete_one({"_id": org["_id"]})

    return {"ok": True, "message": "Organization deleted"}
