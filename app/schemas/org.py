# app/schemas/org.py
from pydantic import BaseModel, EmailStr

class OrgCreate(BaseModel):
    organization_name: str
    email: EmailStr
    password: str

class OrgResponse(BaseModel):
    organization_name: str
    collection_name: str
    admin_email: EmailStr
