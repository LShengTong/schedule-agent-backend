import os
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from pydantic import SecretStr

from Database import Database
from Tools import (
    AddPlanTool,
    UpdatePlanTool,
    CompletePlanTool,
    DeletePlanTool,
    GetPlansTool,
    AddTaskTool,
    GetTasksTool,
)
from Prompts import TASK_AGENT_SYSTEM_PROMPT


def create_task_agent(db: Database):
    dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
    openai_base_url = os.getenv("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    chat_model = os.getenv("OPENAI_CHAT_MODEL", "qwen-plus")
    if not dashscope_api_key:
        raise ValueError("DASHSCOPE_API_KEY is not set")

    llm = ChatOpenAI(
        model=chat_model,
        temperature=0,
        api_key=SecretStr(dashscope_api_key),
        base_url=openai_base_url
    )

    tools = [
        AddPlanTool(db),
        UpdatePlanTool(db),
        CompletePlanTool(db),
        DeletePlanTool(db),
        GetPlansTool(db),
        AddTaskTool(db),
        GetTasksTool(db),
    ]

    agent_executor = create_agent(
        model=llm,
        tools=tools,
        system_prompt=TASK_AGENT_SYSTEM_PROMPT
    )

    return agent_executor


if __name__ == "__main__":
    agent = create_task_agent(Database())
    result = agent.invoke({"messages": [{"role": "user", "content": "帮我创建一个每天跑步的计划，周期7天，每周跑3次，最多跑10次"}]})
    print(result)
