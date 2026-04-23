from task import Task

def sync_handler(task: Task):
    target = task.parameters.get('target', 'unknown')
    print(f"Executing {task.action} on {target} for {task.user}")

def backup_handler(task: Task):
    target = task.parameters.get('target', 'unknown')
    print(f"Executing {task.action} on {target} for {task.user}")

def delete_handler(task: Task):
    target = task.parameters.get('target', 'unknown')
    print(f"Executing {task.action} on {target} for {task.user}")
