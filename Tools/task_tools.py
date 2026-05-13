import uuid
import json
from typing import Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from Database import Database
from Data import Task


class AddTaskInput(BaseModel):
    """Input schema for creating a task under a specific plan."""

    plan_id: str = Field(description="关联的计划ID")
    date: str = Field(description="任务日期 (YYYY-MM-DD)")


class AddTaskTool(BaseTool):
    """Record one completed execution item for a plan."""

    name: str = "add_task"
    description: str = "记录计划的一次执行完成（执行项）"
    args_schema: Type[BaseModel] = AddTaskInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(
        self,
        plan_id: str,
        date: str
    ) -> str:
        """Save one completed execution item and return confirmation text."""

        task = Task(
            id=str(uuid.uuid4()),
            plan_id=plan_id,
            date=date
        )
        self.db.add_task(task)
        return f"执行项已记录: {task.id} - 计划 {plan_id} 在 {date}"


class GetTasksInput(BaseModel):
    """Input schema for querying task execution items."""

    plan_id: str = Field(description="可选，按计划ID过滤任务", default="")


class GetTasksTool(BaseTool):
    """Query task execution items, optionally by plan id."""

    name: str = "get_tasks"
    description: str = "查看执行项；可按计划ID过滤"
    args_schema: Type[BaseModel] = GetTasksInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(self, plan_id: str = "") -> str:
        """Return tasks as JSON string."""

        if plan_id:
            tasks = [t.to_dict() for t in self.db.get_tasks_by_plan_id(plan_id)]
        else:
            tasks = [t.to_dict() for t in self.db.get_all_tasks().tasks]
        return json.dumps(tasks, ensure_ascii=False)
