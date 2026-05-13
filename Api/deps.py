from Database import Database
from agent import create_task_agent
from VectorStore import LocalVectorStore

_db: Database | None = None
_agent = None
_vector_store: LocalVectorStore | None = None


def get_db() -> Database:
    global _db
    if _db is None:
        _db = Database()
    return _db


def get_agent():
    global _agent
    if _agent is None:
        _agent = create_task_agent(get_db())
    return _agent


def get_vector_store() -> LocalVectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = LocalVectorStore()
    return _vector_store
