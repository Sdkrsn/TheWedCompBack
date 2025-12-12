# Organization Management Service (FastAPI + MongoDB) - Assignment

## Overview
Implements:
- POST `/org/create` — create organization (creates dynamic collection `org_<name>`)
- GET `/org/get?organization_name=...` — get org metadata
- PUT `/org/update` — update org (email/password/new_organization_name)
- DELETE `/org/delete?organization_name=...&token=...` — delete org (admin only)
- POST `/admin/login` — admin login returns JWT (contains org info)

## Run locally
1. Install & run MongoDB on localhost:27017
2. Create a `.env` at project root (see example)
3. Create venv and install:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # or .venv\\Scripts\\activate on Windows
   pip install -r requirements.txt
