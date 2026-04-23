import os
import logging
import threading
from logging.handlers import TimedRotatingFileHandler
from typing import Dict, List, Callable
from user import UserManager
from task import Task

# Configure Logging
log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../log'))
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

log_path = os.path.join(log_dir, 'task_execution.log')
handler = TimedRotatingFileHandler(log_path, when='W0', interval=1, backupCount=10)
formatter = logging.Formatter('%(asctime)s - User: %(user_name)s - Action: %(action)s - %(message)s')
handler.setFormatter(formatter)

logger = logging.getLogger('TaskExecutor')
logger.setLevel(logging.INFO)
if not logger.handlers:
    logger.addHandler(handler)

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
            # Execution
            handler(task)
            user.increment_execution()
            
            # Logging
            logger.info(
                f"Executed task with parameters: {task.parameters}", 
                extra={'user_name': task.user, 'action': task.action}
            )
        else:
            print(f"No handler registered for action: {task.action}")

    def run(self, tasks: List[Task], current_time: str):
        threads = []
        for task in tasks:
            if task.time == current_time:
                thread = threading.Thread(target=self.execute_task, args=(task,))
                threads.append(thread)
                thread.start()
        
        for thread in threads:
            thread.join()
