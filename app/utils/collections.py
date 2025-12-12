# app/utils/collections.py
from app.core.db import master_db
from typing import Any

def make_collection_name(org_name: str) -> str:
    # sanitize org_name (simple)
    clean = "".join(c for c in org_name.lower() if c.isalnum() or c == "_")
    return f"org_{clean}"

async def create_org_collection(org_collection_name: str) -> None:
    # Creating a collection in Mongo is lazy — you can create by inserting an init doc or explicitly create
    if org_collection_name not in await master_db.list_collection_names():
        await master_db.create_collection(org_collection_name)
        # Optional: insert an init doc
        await master_db[org_collection_name].insert_one({"_init": True})

async def drop_org_collection(org_collection_name: str) -> None:
    if org_collection_name in await master_db.list_collection_names():
        await master_db.drop_collection(org_collection_name)

async def rename_org_collection(old_name: str, new_name: str) -> None:
    # MongoDB server-side rename_collection requires admin privileges and full namespace; motor doesn't expose directly.
    # Simpler approach: copy documents -> create new col -> drop old (works for reasonable sizes)
    old_col = master_db[old_name]
    new_col = master_db[new_name]
    async for doc in old_col.find({}):
        await new_col.insert_one(doc)
    await master_db.drop_collection(old_name)
