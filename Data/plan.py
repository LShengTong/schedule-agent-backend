from typing import List
from pydantic import BaseModel, Field


class Plan(BaseModel):
    """One plan definition used by the task agent."""

    id: str = Field(description="计划唯一ID")
    title: str = Field(description="计划标题，简洁描述计划目标")
    periodDays: int = Field(description="统计周期天数，例如 7 代表按周统计")
    periodTimes: int = Field(description="周期内目标执行次数")
    executionLimit: int = Field(description="总执行次数，0代表着不设执行次数")
    completed: bool = Field(default=False, description="计划是否已完成")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "periodDays": self.periodDays,
            "periodTimes": self.periodTimes,
            "executionLimit": self.executionLimit,
            "completed": self.completed
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Plan":
        return cls(**data)


class Plans(BaseModel):
    """Container model that wraps a list of plans."""

    plans: List[Plan] = Field(default_factory=list, description="计划列表")

    def to_dict(self) -> dict:
        return {"plans": [plan.to_dict() for plan in self.plans]}

    @classmethod
    def from_dict(cls, data: dict) -> "Plans":
        plans = [Plan.from_dict(p) for p in data.get("plans", [])]
        return cls(plans=plans)
