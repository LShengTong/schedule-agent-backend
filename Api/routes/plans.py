import uuid
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from Api.deps import get_db
from Database import Database
from Data import Plan

router = APIRouter(prefix="/api/plans", tags=["plans"])


class PlanCreate(BaseModel):
    title: str
    periodDays: int
    periodTimes: int
    executionLimit: int


class PlanUpdate(BaseModel):
    title: str | None = None
    periodDays: int | None = None
    periodTimes: int | None = None
    executionLimit: int | None = None
    completed: bool | None = None


@router.get("")
async def list_plans(db: Database = Depends(get_db)):
    return [p.to_dict() for p in db.get_all_plans().plans]


@router.post("")
async def create_plan(plan: PlanCreate, db: Database = Depends(get_db)):
    new_plan = Plan(
        id=str(uuid.uuid4()),
        title=plan.title,
        periodDays=plan.periodDays,
        periodTimes=plan.periodTimes,
        executionLimit=plan.executionLimit,
        completed=False
    )
    db.add_plan(new_plan)
    return new_plan.to_dict()


@router.get("/{plan_id}")
async def get_plan(plan_id: str, db: Database = Depends(get_db)):
    plan = db.get_plan_by_id(plan_id)
    if not plan:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan.to_dict()


@router.patch("/{plan_id}")
async def update_plan(plan_id: str, update: PlanUpdate, db: Database = Depends(get_db)):
    updates = update.model_dump(exclude_unset=True)
    plan = db.update_plan(plan_id, **updates)
    if not plan:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan.to_dict()


@router.post("/{plan_id}/complete")
async def complete_plan(plan_id: str, db: Database = Depends(get_db)):
    plan = db.complete_plan(plan_id)
    if not plan:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan.to_dict()
