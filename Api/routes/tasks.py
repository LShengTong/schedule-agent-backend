from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from Api.deps import get_db
from Database import Database
from Data import Task

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    id: str
    plan_id: str
    date: str


class TaskUpdate(BaseModel):
    date: str | None = None


@router.get("")
async def list_tasks(db: Database = Depends(get_db)):
    return [t.to_dict() for t in db.get_all_tasks().tasks]


@router.post("")
async def create_task(task: TaskCreate, db: Database = Depends(get_db)):
    new_task = Task(
        id=task.id,
        plan_id=task.plan_id,
        date=task.date
    )
    db.add_task(new_task)
    return new_task.to_dict()


@router.get("/by-plan/{plan_id}")
async def get_tasks_by_plan(plan_id: str, db: Database = Depends(get_db)):
    return [t.to_dict() for t in db.get_tasks_by_plan_id(plan_id)]


@router.delete("/{task_id}")
async def delete_task(task_id: str, db: Database = Depends(get_db)):
    deleted = db.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": "ok", "deletedTaskId": task_id}
