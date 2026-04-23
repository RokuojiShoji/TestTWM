import os
import sys
from user import User, UserManager
from task import Task
from executor import TaskExecutor
from scheduler import Scheduler
from handlers import sync_handler, backup_handler, delete_handler
from service import TaskService

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_menu():
    user_manager = UserManager()
    # Default users
    user_manager.add_user(User(username='alice', quota=3))
    user_manager.add_user(User(username='bob', quota=5))

    task_service = TaskService(user_manager)
    executor = TaskExecutor(user_manager)
    executor.register_action('sync', sync_handler)
    executor.register_action('backup', backup_handler)
    executor.register_action('delete', delete_handler)

    while True:
        clear_screen()
        print("=== Task Execution System CLI ===")
        print(f"Users: {', '.join(user_manager.users.keys())}")
        print(f"Tasks Scheduled: {len(task_service.get_scheduled_tasks())}")
        print("---------------------------------")
        print("1. Add User")
        print("2. Add Task")
        print("3. List Tasks")
        print("4. Run Scheduler (Once)")
        print("5. Start Real-time Scheduler")
        print("6. View Logs")
        print("0. Exit")
        print("---------------------------------")
        
        choice = input("Select an option: ")

        if choice == '1':
            name = input("Enter username: ")
            try:
                quota = int(input("Enter quota: "))
                user_manager.add_user(User(username=name, quota=quota))
                print(f"User {name} added.")
            except ValueError:
                print("Invalid quota. Must be an integer.")
            input("\nPress Enter to continue...")

        elif choice == '2':
            user_name = input("User: ")
            time_str = input("Time (HH:MM): ")
            action = input("Action (sync/backup/delete): ")
            target = input("Target Path: ")
            
            new_task = Task(user=user_name, time=time_str, action=action, parameters={'target': target})
            if task_service.add_task(new_task):
                print("Task added successfully.")
            
            input("\nPress Enter to continue...")

        elif choice == '3':
            print("\nScheduled Tasks:")
            for i, t in enumerate(task_service.get_scheduled_tasks()):
                print(f"{i}. [{t.time}] {t.user}: {t.action} -> {t.parameters}")
            input("\nPress Enter to continue...")

        elif choice == '4':
            current_time = input("Enter mock time (HH:MM) [Leave empty for actual now]: ")
            if not current_time:
                import datetime
                current_time = datetime.datetime.now().strftime("%H:%M")
            
            print(f"\nRunning tasks for {current_time}...")
            executor.run(task_service.get_scheduled_tasks(), current_time)
            input("\nPress Enter to continue...")

        elif choice == '5':
            print("\nStarting Real-time Scheduler. Press Ctrl+C to stop.")
            scheduler = Scheduler(executor, task_service.get_scheduled_tasks())
            try:
                scheduler.start()
            except KeyboardInterrupt:
                print("\nScheduler stopped.")
            input("\nPress Enter to continue...")

        elif choice == '6':
            log_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../log/task_execution.log'))
            if os.path.exists(log_path):
                print("\n--- Last 10 Log Entries ---")
                with open(log_path, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-10:]:
                        print(line.strip())
            else:
                print("\nNo log file found.")
            input("\nPress Enter to continue...")

        elif choice == '0':
            print("Exiting...")
            break
        else:
            print("Invalid choice.")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
