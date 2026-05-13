import json
import os
from typing import Optional
from Data import Plans, Tasks, Messages, Plan, Task, Message


class Database:
    def __init__(self, db_path: str = "Storage/db.json"):
        self.db_path = db_path
        self.max_short_term_messages = 10
        self.plans: Plans = Plans()
        self.tasks: Tasks = Tasks()
        self.messages: Messages = Messages()
        self._last_evicted_messages: list[Message] = []
        self._load()

    def _load(self):
        if os.path.exists(self.db_path):
            with open(self.db_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                plans_data = data.get("plans")
                tasks_data = data.get("tasks")
                messages_data = data.get("messages")
                normalized_plans = plans_data.get("plans", []) if isinstance(plans_data, dict) else (plans_data or [])
                normalized_tasks = tasks_data.get("tasks", []) if isinstance(tasks_data, dict) else (tasks_data or [])
                normalized_messages = messages_data.get("messages", []) if isinstance(messages_data, dict) else (messages_data or [])
                self.plans = Plans.from_dict({"plans": normalized_plans})
                self.tasks = Tasks.from_dict({"tasks": normalized_tasks})
                self.messages = Messages.from_dict({"messages": normalized_messages})
        else:
            self._save()

    def _save(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        data = {
            "plans": [plan.to_dict() for plan in self.plans.plans],
            "tasks": [task.to_dict() for task in self.tasks.tasks],
            "messages": [message.to_dict() for message in self.messages.messages],
        }
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_all_plans(self) -> Plans:
        return self.plans

    def get_all_tasks(self) -> Tasks:
        return self.tasks

    def get_all_messages(self) -> Messages:
        return self.messages

    def get_plan_by_id(self, plan_id: str) -> Optional[Plan]:
        for plan in self.plans.plans:
            if plan.id == plan_id:
                return plan
        return None

    def get_tasks_by_plan_id(self, plan_id: str) -> list[Task]:
        return [task for task in self.tasks.tasks if task.plan_id == plan_id]

    def add_plan(self, plan: Plan) -> Plan:
        self.plans.plans.append(plan)
        self._save()
        return plan

    def update_plan(self, plan_id: str, **kwargs) -> Optional[Plan]:
        plan = self.get_plan_by_id(plan_id)
        if plan:
            for key, value in kwargs.items():
                if hasattr(plan, key):
                    setattr(plan, key, value)
            self._save()
        return plan

    def complete_plan(self, plan_id: str) -> Optional[Plan]:
        return self.update_plan(plan_id, completed=True)

    def delete_plan(self, plan_id: str, delete_related_tasks: bool = True) -> bool:
        plan = self.get_plan_by_id(plan_id)
        if not plan:
            return False

        self.plans.plans = [p for p in self.plans.plans if p.id != plan_id]
        if delete_related_tasks:
            self.tasks.tasks = [t for t in self.tasks.tasks if t.plan_id != plan_id]
        self._save()
        return True

    def add_task(self, task: Task) -> Task:
        self.tasks.tasks.append(task)
        self._save()
        return task

    def delete_task(self, task_id: str) -> bool:
        before_count = len(self.tasks.tasks)
        self.tasks.tasks = [task for task in self.tasks.tasks if task.id != task_id]
        if len(self.tasks.tasks) == before_count:
            return False
        self._save()
        return True

    def add_message(self, message: Message) -> Message:
        self._last_evicted_messages = []
        self.messages.messages.append(message)
        # Keep short-term memory only: retain latest N messages.
        if len(self.messages.messages) > self.max_short_term_messages:
            overflow_count = len(self.messages.messages) - self.max_short_term_messages
            self._last_evicted_messages = self.messages.messages[:overflow_count]
            self.messages.messages = self.messages.messages[overflow_count:]
        self._save()
        return message

    def pop_last_evicted_messages(self) -> list[Message]:
        evicted = self._last_evicted_messages
        self._last_evicted_messages = []
        return evicted

    def get_messages_after(self, message_id: str) -> Messages:
        found = False
        result = []
        for msg in self.messages.messages:
            if found:
                result.append(msg)
            if msg.id == message_id:
                found = True
        return Messages(messages=result)
