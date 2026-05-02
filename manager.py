import json
import os
from typing import List, Optional

from models import Task


DATA_FILE = "tasks.json"


class TaskManager:
    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.tasks: List[Task] = []
        self.next_id: int = 1
        self.load_tasks()

    def load_tasks(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(t) for t in data]
                    if self.tasks:
                        self.next_id = max(t.id for t in self.tasks) + 1
            except (json.JSONDecodeError, KeyError, TypeError):
                self.tasks = []
                self.next_id = 1

    def save_tasks(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tasks], f, ensure_ascii=False, indent=2)

    def add_task(self, title: str, description: str = "",
                 due_date: Optional[str] = None, priority: str = "medium",
                 category: str = "工作") -> Task:
        task = Task(
            id=self.next_id,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority,
            category=category
        )
        self.tasks.append(task)
        self.next_id += 1
        self.save_tasks()
        return task

    def update_task(self, task_id: int, **kwargs) -> bool:
        for task in self.tasks:
            if task.id == task_id:
                for key, value in kwargs.items():
                    if hasattr(task, key):
                        setattr(task, key, value)
                self.save_tasks()
                return True
        return False

    def toggle_task_completion(self, task_id: int) -> bool:
        for task in self.tasks:
            if task.id == task_id:
                if task.completed:
                    task.mark_pending()
                else:
                    task.mark_completed()
                self.save_tasks()
                return True
        return False

    def delete_task(self, task_id: int) -> bool:
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                del self.tasks[i]
                self.save_tasks()
                return True
        return False

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def get_pending_tasks(self) -> List[Task]:
        pending = [t for t in self.tasks if not t.completed]
        pending.sort(key=lambda x: (
            x.due_date if x.due_date else "9999-12-31",
            {"high": 0, "medium": 1, "low": 2}[x.priority]
        ))
        return pending

    def get_completed_tasks(self) -> List[Task]:
        completed = [t for t in self.tasks if t.completed]
        completed.sort(key=lambda x: x.get_time_for_sorting(), reverse=True)
        return completed

    def get_overdue_count(self) -> int:
        return sum(1 for t in self.get_pending_tasks() if t.is_overdue())

    def filter_tasks(self, tasks: List[Task], category: Optional[str] = None,
                     priority: Optional[str] = None) -> List[Task]:
        filtered = tasks
        if category and category != "全部":
            filtered = [t for t in filtered if t.category == category]
        if priority and priority != "全部":
            priority_map = {"高": "high", "中": "medium", "低": "low"}
            priority_key = priority_map.get(priority)
            if priority_key:
                filtered = [t for t in filtered if t.priority == priority_key]
        return filtered
