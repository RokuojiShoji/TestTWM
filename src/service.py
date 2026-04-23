from typing import List, Optional
from user import UserManager
from task import Task

class TaskService:
    def __init__(self, user_manager: UserManager):
        self.user_manager = user_manager
        self.tasks: List[Task] = []

    def add_task(self, task: Task) -> bool:
        """
        Validates and adds a task to the schedule.
        Returns True if successful, False otherwise.
        """
        user = self.user_manager.get_user(task.user)
        if not user:
            print(f"Service Error: User '{task.user}' does not exist. Task rejected.")
            return False
        
        self.tasks.append(task)
        return True

    def get_scheduled_tasks(self) -> List[Task]:
        return self.tasks

    def remove_task(self, index: int) -> bool:
        if 0 <= index < len(self.tasks):
            self.tasks.pop(index)
            return True
        return False
