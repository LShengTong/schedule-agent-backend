import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from Api.deps import get_db, get_agent, get_vector_store
from Database import Database
from Data import Message
from VectorStore import LocalVectorStore

router = APIRouter(prefix="/api", tags=["chat"])
logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    new_messages: list  # 本次对话新增的所有消息
    plans: list
    tasks: list


def _convert_langchain_message(msg) -> dict:
    """将 LangChain 消息转换为前端格式"""
    role = "assistant"
    if hasattr(msg, 'type'):
        if msg.type == "human":
            role = "user"
        elif msg.type == "system":
            role = "system"
        elif msg.type == "tool":
            role = "tool"
    elif hasattr(msg, 'role'):
        role = msg.role

    content = ""
    if hasattr(msg, 'content'):
        content = msg.content

    return {
        "id": str(uuid.uuid4()),
        "role": role,
        "content": content,
        "createdAt": datetime.now().isoformat()
    }


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Database = Depends(get_db),
    vector_store: LocalVectorStore = Depends(get_vector_store),
):
    try:
        agent_executor = get_agent()

        messages = db.get_all_messages().messages

        input_messages = []
        for msg in messages:
            if msg.role == "user" or msg.role == "assistant":
                input_messages.append(_convert_langchain_message(msg))
        similar_context = vector_store.similarity_search(request.message, top_k=3)
        user_content = request.message
        if similar_context:
            history_messages = [{"role": item['metadata']['role'], "content": item["text"]} for item in similar_context]
            input_messages.extend(history_messages)
        input_messages.append({"role": "user", "content": user_content})

        # 调用 agent
        result = agent_executor.invoke({"messages": input_messages})
        agent_messages = result.get("messages", [])
        # 只保存新增的消息（跳过历史消息）
        new_messages = []
        for i, msg in enumerate(agent_messages):
            if i < len(input_messages) - 1:
                continue
            msg_dict = _convert_langchain_message(msg)

            if msg_dict["role"] == "user" or msg_dict["role"] == "assistant":
                db_msg = Message(
                    id=msg_dict["id"],
                    role=msg_dict["role"],
                    content=msg_dict["content"],
                    createdAt=msg_dict["createdAt"]
                )
                db.add_message(db_msg)
                for evicted in db.pop_last_evicted_messages():
                    if evicted.role == "user" or evicted.role == "assistant":
                        vector_store.upsert(
                            doc_id=evicted.id,
                            text=evicted.content,
                            metadata={
                                "role": evicted.role,
                            },
                        )
            if i >= len(input_messages):
                new_messages.append(msg_dict)
        return ChatResponse(
            new_messages=new_messages,
            plans=[p.to_dict() for p in db.get_all_plans().plans],
            tasks=[t.to_dict() for t in db.get_all_tasks().tasks],
        )
    except Exception as e:
        logger.exception("Chat endpoint failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
