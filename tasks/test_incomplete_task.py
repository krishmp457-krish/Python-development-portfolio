
from tasks.task_manager import TaskManager

manager = TaskManager()

# Create sample tasks
task1 = manager.create_task("multiply", "10 * 20")
task2 = manager.create_task("add", "10 + 20")
task3 = manager.create_task("subtract", "50 - 10")

# Assign tasks
manager.assign_task(task1, "NODE_B")
manager.assign_task(task2, "NODE_A")
manager.assign_task(task3, "NODE_B")

# Update statuses
manager.update_status(task1, "RUNNING")
manager.update_status(task2, "COMPLETED")
manager.update_status(task3, "FAILED")

# Find incomplete tasks on NODE_B
print("\nIncomplete tasks assigned to NODE_B:")

tasks = manager.get_incomplete_tasks_for_node("NODE_B")

for task in tasks:
    print(task)
