import os
from user import User, UserManager
from task import Task
from executor import TaskExecutor
from scheduler import Scheduler
from handlers import sync_handler, backup_handler, delete_handler

def test_task_system():
    # Setup User Management
    user_manager = UserManager()
    # Alice has a quota of 1 to test quota exceeded with simultaneous tasks
    user_manager.add_user(User(username='alice', quota=1))
    user_manager.add_user(User(username='bob', quota=5))

    # Setup Tasks - All at 12:00
    tasks = [
        Task(user='alice', time='12:00', action='sync', parameters={'target': '/data/x'}),
        Task(user='bob', time='12:00', action='backup', parameters={'target': '/srv/y'}),
        Task(user='alice', time='12:00', action='delete', parameters={'target': '/tmp/z'}),
    ]

    # Setup Executor
    executor = TaskExecutor(user_manager)
    executor.register_action('sync', sync_handler)
    executor.register_action('backup', backup_handler)
    executor.register_action('delete', delete_handler)

    print("--- Running simultaneous tasks for 12:00 ---")
    executor.run(tasks, '12:00')

    # Verify executed counts
    alice = user_manager.get_user('alice')
    bob = user_manager.get_user('bob')
    
    # Alice should have only 1 executed task despite 2 being scheduled
    assert alice.executed_count == 1, f"Alice expected 1, got {alice.executed_count}"
    assert bob.executed_count == 1, f"Bob expected 1, got {bob.executed_count}"
    
    # Check if log file was created
    log_file = os.path.abspath(os.path.join(os.path.dirname(__file__), '../log/task_execution.log'))
    assert os.path.exists(log_file), "Log file was not created!"
    
    print("\nTest passed successfully!")

if __name__ == "__main__":
    test_task_system()
