from user import User, UserManager
from task import Task
from executor import TaskExecutor
from scheduler import Scheduler
from handlers import sync_handler, backup_handler, delete_handler

def main():
    # Setup User Management
    user_manager = UserManager()
    user_manager.add_user(User(username='alice', quota=3))
    user_manager.add_user(User(username='bob', quota=5))

    # Setup Tasks with parameters dictionary
    tasks = [
        Task(user='alice', time='12:00', action='sync', parameters={'target': '/data/x'}),
        Task(user='bob', time='12:00', action='backup', parameters={'target': '/srv/y'}),
        # Simultaneous task for alice
        Task(user='alice', time='12:00', action='delete', parameters={'target': '/tmp/z'}),
    ]

    # Setup Executor
    executor = TaskExecutor(user_manager)
    executor.register_action('sync', sync_handler)
    executor.register_action('backup', backup_handler)
    executor.register_action('delete', delete_handler)

    # Setup Scheduler
    scheduler = Scheduler(executor, tasks)
    
    # Run once for testing or start the loop
    scheduler.start(once=True)

if __name__ == "__main__":
    main()
