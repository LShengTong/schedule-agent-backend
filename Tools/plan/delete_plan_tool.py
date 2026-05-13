import json
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from Database import Database


class DeletePlanInput(BaseModel):
    """Input schema for deleting one plan by id."""

    plan_id: str = Field(description="要删除的计划ID")
    delete_related_tasks: bool = Field(description="是否同时删除该计划下的任务", default=True)


class DeletePlanTool(BaseTool):
    """Delete a plan and optionally cascade-delete its related tasks."""

    name: str = "delete_plan"
    description: str = "删除一个计划，可选择同时删除该计划的任务"
    args_schema: Type[BaseModel] = DeletePlanInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(self, plan_id: str, delete_related_tasks: bool = True) -> str:
        """Delete one plan by id and return operation result text."""

        deleted = self.db.delete_plan(plan_id, delete_related_tasks=delete_related_tasks)
        if deleted:
            return f"计划已删除: {plan_id}"
        return f"计划未找到: {plan_id}"


class GetPlansInput(BaseModel):
    """Input schema for querying plans."""

    plan_id: Optional[str] = Field(description="可选，按计划ID查询单个计划", default=None)


class GetPlansTool(BaseTool):
    """Query all plans or one plan by id."""

    name: str = "get_plans"
    description: str = "查看计划；可返回全部计划或指定计划详情"
    args_schema: Type[BaseModel] = GetPlansInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(self, plan_id: Optional[str] = None) -> str:
        """Return plan list/details as JSON string."""

        if plan_id:
            plan = self.db.get_plan_by_id(plan_id)
            if not plan:
                return f"计划未找到: {plan_id}"
            return json.dumps(plan.to_dict(), ensure_ascii=False)
        plans = [p.to_dict() for p in self.db.get_all_plans().plans]
        return json.dumps(plans, ensure_ascii=False)
