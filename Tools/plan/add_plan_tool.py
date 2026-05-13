import uuid
from typing import Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from Database import Database
from Data import Plan


class AddPlanInput(BaseModel):
    """Input schema for creating a new plan record."""

    title: str = Field(description="计划的标题")
    periodDays: int = Field(description="计划周期天数")
    periodTimes: int = Field(description="周期内执行次数")
    executionLimit: int = Field(description="执行限制次数")


class AddPlanTool(BaseTool):
    """Create a new plan and persist it into the database."""

    name: str = "add_plan"
    description: str = "添加一个新的计划"
    args_schema: Type[BaseModel] = AddPlanInput
    db: Database = None

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def _run(
        self,
        title: str,
        periodDays: int,
        periodTimes: int,
        executionLimit: int
    ) -> str:
        """Create a plan with generated id and return a human-readable result."""

        plan = Plan(
            id=str(uuid.uuid4()),
            title=title,
            periodDays=periodDays,
            periodTimes=periodTimes,
            executionLimit=executionLimit,
            completed=False
        )
        self.db.add_plan(plan)
        return f"计划已添加: {plan.id} - {title}"
