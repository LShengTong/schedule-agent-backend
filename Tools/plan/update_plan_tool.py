from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from Database import Database


class UpdatePlanInput(BaseModel):
    """Input schema for updating one existing plan by id."""

    plan_id: str = Field(description="要修改的计划ID")
    title: Optional[str] = Field(description="新的标题", default=None)
    periodDays: Optional[int] = Field(description="新的周期天数", default=None)
    periodTimes: Optional[int] = Field(description="新的周期执行次数", default=None)
    executionLimit: Optional[int] = Field(description="新的执行限制", default=None)


class UpdatePlanTool(BaseTool):
    """Update one or more fields on an existing plan."""

    name: str = "update_plan"
    description: str = "修改现有计划的信息"
    args_schema: Type[BaseModel] = UpdatePlanInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(
        self,
        plan_id: str,
        title: Optional[str] = None,
        periodDays: Optional[int] = None,
        periodTimes: Optional[int] = None,
        executionLimit: Optional[int] = None
    ) -> str:
        """Apply partial updates to a plan and return update status text."""

        updates = {}
        if title is not None:
            updates["title"] = title
        if periodDays is not None:
            updates["periodDays"] = periodDays
        if periodTimes is not None:
            updates["periodTimes"] = periodTimes
        if executionLimit is not None:
            updates["executionLimit"] = executionLimit

        plan = self.db.update_plan(plan_id, **updates)
        if plan:
            return f"计划已更新: {plan_id}"
        return f"计划未找到: {plan_id}"
