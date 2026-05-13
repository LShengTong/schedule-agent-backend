from typing import Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from Database import Database


class CompletePlanInput(BaseModel):
    """Input schema for marking a plan as completed."""

    plan_id: str = Field(description="要标记为完成的计划ID")


class CompletePlanTool(BaseTool):
    """Mark an existing plan as completed by id."""

    name: str = "complete_plan"
    description: str = "将计划标记为已完成"
    args_schema: Type[BaseModel] = CompletePlanInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(self, plan_id: str) -> str:
        """Set plan completion state and return operation result text."""

        plan = self.db.complete_plan(plan_id)
        if plan:
            return f"计划已标记为完成: {plan_id}"
        return f"计划未找到: {plan_id}"
