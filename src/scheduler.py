import datetime
import time
from typing import List
from task import Task
from executor import TaskExecutor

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
