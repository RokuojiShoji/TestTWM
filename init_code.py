import datetime
import time
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Optional


@dataclass
class User:
    username: str
    quota: int
    executed_count: int = 0

    def can_execute(self) -> bool:
        return self.executed_count < self.quota

    def increment_execution(self):
        self.executed_count += 1


class UserManager:
    def __init__(self):
        self.users: Dict[str, User] = {}

    def add_user(self, user: User):
        self.users[user.username] = user

    def get_user(self, username: str) -> Optional[User]:
        return self.users.get(username)


@dataclass
class Task:
    user: str
    time: str
    action: str
    target: str


class TaskExecutor:
    def __init__(self, user_manager: UserManager):
        self.user_manager = user_manager
        self.handlers: Dict[str, Callable[[Task], None]] = {}

    def register_action(self, action_name: str, handler: Callable[[Task], None]):
        self.handlers[action_name] = handler

    def execute_task(self, task: Task):
        user = self.user_manager.get_user(task.user)
        if not user:
            print(f"User {task.user} not found.")
            return

        if not user.can_execute():
            print(f"{user.username} has exceeded quota.")
            return

        handler = self.handlers.get(task.action)
        if handler:
            handler(task)
            user.increment_execution()
        else:
            print(f"No handler registered for action: {task.action}")

    def run(self, tasks: List[Task], current_time: str):
        for task in tasks:
            if task.time == current_time:
                self.execute_task(task)


class Scheduler:
    def __init__(self, executor: TaskExecutor, tasks: List[Task]):
        self.executor = executor
        self.tasks = tasks
        self._running = False

    def start(self, once: bool = False):
        self._running = True
        last_run_minute = None

        print("Scheduler started...")
        try:
            while self._running:
                now = datetime.datetime.now()
                current_minute = now.strftime("%H:%M")

                if current_minute != last_run_minute:
                    self.executor.run(self.tasks, current_minute)
                    last_run_minute = current_minute

                if once:
                    break

                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self._running = False
        print("Scheduler stopped.")


def sync_handler(task: Task):
    print(f"Executing {task.action} on {task.target} for {task.user}")


def backup_handler(task: Task):
    print(f"Executing {task.action} on {task.target} for {task.user}")


def delete_handler(task: Task):
    print(f"Executing {task.action} on {task.target} for {task.user}")


def run():
    # Setup User Management
    user_manager = UserManager()
    user_manager.add_user(User(username='alice', quota=3))
    user_manager.add_user(User(username='bob', quota=5))

    # Setup Task Model
    tasks = [
        Task(user='alice', time='12:00', action='sync', target='/data/x'),
        Task(user='bob', time='12:00', action='backup', target='/srv/y'),
        Task(user='alice', time='12:00', action='delete', target='/tmp/z'),
    ]

    # Setup Executor
    executor = TaskExecutor(user_manager)
    executor.register_action('sync', sync_handler)
    executor.register_action('backup', backup_handler)
    executor.register_action('delete', delete_handler)

    # Setup Scheduler
    scheduler = Scheduler(executor, tasks)
    
    # Run once for the current minute or start the loop
    scheduler.start(once=True)


if __name__ == "__main__":
    run()
