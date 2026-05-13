from typing import List
from pydantic import BaseModel, Field


class Task(BaseModel):
    """One execution record under a plan (a completed check-in item)."""

    id: str = Field(description="执行项唯一ID")
    plan_id: str = Field(description="关联计划ID")
    date: str = Field(description="执行日期，格式 YYYY-MM-DD")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "plan_id": self.plan_id,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(**data)


class Tasks(BaseModel):
    """Container model that wraps a list of execution items."""

    tasks: List[Task] = Field(default_factory=list, description="执行项列表")

    def to_dict(self) -> dict:
        return {"tasks": [task.to_dict() for task in self.tasks]}

    @classmethod
    def from_dict(cls, data: dict) -> "Tasks":
        tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
        return cls(tasks=tasks)
