import io
import sys
from user import User, UserManager
from task import Task
from executor import TaskExecutor
from handlers import sync_handler

from service import TaskService

def test_bad_inputs():
    # Setup
    user_manager = UserManager()
    user_manager.add_user(User(username='alice', quota=1))
    
    task_service = TaskService(user_manager)
    executor = TaskExecutor(user_manager)
    executor.register_action('sync', sync_handler)

    # 0. Test Service-level User Validation
    print("--- Test 0: Service-level User Validation ---")
    bad_task = Task(user='nonexistent', time='12:00', action='sync', parameters={})
    
    captured_output = io.StringIO()
    sys.stdout = captured_output
    success = task_service.add_task(bad_task)
    sys.stdout = sys.__stdout__
    
    assert success is False
    assert len(task_service.get_scheduled_tasks()) == 0
    assert "Service Error: User 'nonexistent' does not exist" in captured_output.getvalue()
    print("Test 0 Passed: Service correctly rejected task with invalid user.")

    # 1. Test Non-existent User (Executor level)
    print("--- Test 1: Non-existent User ---")
    task_no_user = Task(user='unknown', time='12:00', action='sync', parameters={'target': '/tmp'})
    
    captured_output = io.StringIO()
    sys.stdout = captured_output
    executor.execute_task(task_no_user)
    sys.stdout = sys.__stdout__
    
    output = captured_output.getvalue()
    assert "User unknown not found" in output
    print("Test 1 Passed: Correctly identified missing user.")

    # 2. Test Unregistered Action
    print("\n--- Test 2: Unregistered Action ---")
    task_no_handler = Task(user='alice', time='12:00', action='invalid_action', parameters={})
    
    captured_output = io.StringIO()
    sys.stdout = captured_output
    executor.execute_task(task_no_handler)
    sys.stdout = sys.__stdout__
    
    output = captured_output.getvalue()
    assert "No handler registered for action: invalid_action" in output
    assert user_manager.get_user('alice').executed_count == 0
    print("Test 2 Passed: Correctly identified missing handler.")

    # 3. Test Quota Exceeded
    print("\n--- Test 3: Quota Exceeded ---")
    task_valid = Task(user='alice', time='12:00', action='sync', parameters={'target': '/tmp'})
    
    # First execution (uses up quota)
    executor.execute_task(task_valid)
    assert user_manager.get_user('alice').executed_count == 1
    
    # Second execution (should fail)
    captured_output = io.StringIO()
    sys.stdout = captured_output
    executor.execute_task(task_valid)
    sys.stdout = sys.__stdout__
    
    output = captured_output.getvalue()
    assert "alice has exceeded quota" in output
    assert user_manager.get_user('alice').executed_count == 1
    print("Test 3 Passed: Correctly enforced quota limit.")

    # 4. Test Handler with Missing Parameters (Bad Data Input)
    print("\n--- Test 4: Handler with Missing Parameters ---")
    # Reset Alice for this test
    user_manager.add_user(User(username='alice', quota=5))
    task_bad_params = Task(user='alice', time='12:00', action='sync', parameters={}) # No 'target'
    
    captured_output = io.StringIO()
    sys.stdout = captured_output
    executor.execute_task(task_bad_params)
    sys.stdout = sys.__stdout__
    
    output = captured_output.getvalue()
    # sync_handler uses .get('target', 'unknown'), so it should print 'unknown'
    assert "Executing sync on unknown for alice" in output
    print("Test 4 Passed: Handler gracefully handled missing parameters.")

    # 5. Test Empty Task List
    print("\n--- Test 5: Empty Task List ---")
    executor.run([], '12:00')
    print("Test 5 Passed: Handled empty task list gracefully.")

    # 6. Test Invalid Time Comparison
    print("\n--- Test 6: Invalid Time Comparison ---")
    task_1200 = Task(user='alice', time='12:00', action='sync', parameters={'target': '/tmp'})
    executor.run([task_1200], '99:99') # Invalid time format, should just not match
    # Alice's count should still be 0 (from the reset in Test 4)
    # Wait, Test 4 set quota to 5 and executed 1.
    assert user_manager.get_user('alice').executed_count == 1
    print("Test 6 Passed: Handled non-matching/invalid time comparison.")

    print("\nAll bad input and edge case tests passed successfully!")

if __name__ == "__main__":
    test_bad_inputs()
