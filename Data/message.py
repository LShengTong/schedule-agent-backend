from pydantic import BaseModel, Field
from typing import List


class Message(BaseModel):
    """One chat message persisted by the backend."""

    id: str = Field(description="消息唯一ID")
    role: str = Field(description="消息角色，例如 user/assistant/system/tool")
    content: str = Field(description="消息文本内容")
    createdAt: str = Field(description="消息创建时间，ISO 8601 字符串")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "role": self.role,
            "content": self.content,
            "createdAt": self.createdAt
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        return cls(**data)


class Messages(BaseModel):
    """Container model that wraps a list of messages."""

    messages: List[Message] = Field(default_factory=list, description="消息列表")

    def to_dict(self) -> dict:
        return {"messages": [msg.to_dict() for msg in self.messages]}

    @classmethod
    def from_dict(cls, data: dict) -> "Messages":
        messages = [Message.from_dict(m) for m in data.get("messages", [])]
        return cls(messages=messages)
