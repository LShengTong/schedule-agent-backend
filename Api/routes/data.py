from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from Api.deps import get_db
from Database import Database

router = APIRouter(prefix="/api", tags=["data"])


class SendAllDataResponse(BaseModel):
    plans: list
    tasks: list
    messages: list


class MessageRequest(BaseModel):
    last_message_id: Optional[str] = None


class MessageResponse(BaseModel):
    new_messages: list
    all_plans: list
    all_tasks: list
    all_messages: list


@router.get("/data", response_model=SendAllDataResponse)
async def get_all_data(db: Database = Depends(get_db)):
    return SendAllDataResponse(
        plans=[p.to_dict() for p in db.get_all_plans().plans],
        tasks=[t.to_dict() for t in db.get_all_tasks().tasks],
        messages=[m.to_dict() for m in db.get_all_messages().messages]
    )
