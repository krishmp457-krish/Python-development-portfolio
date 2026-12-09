
import uuid
from datetime import datetime


class TaskManager:

    def __init__(self):
        self.tasks = {}

    # Create a new task
    def create_task(self, function_name, code=None):

        task_id = str(uuid.uuid4())

        self.tasks[task_id] = {
            "task_id": task_id,
            "function": function_name,
            "code": code,
            "status": "PENDING",
            "assigned_node": None,
            "result": None,
            "created_at": datetime.now().isoformat()
        }

        print(f"Task created: {task_id}")

        return task_id

    # Update task status
    def update_status(self, task_id, status):

        if task_id in self.tasks:
            self.tasks[task_id]["status"] = status
            print(f"Task status updated: {status}")

        else:
            print("Task not found!")

    # Assign task to a node
    def assign_task(self, task_id, node_id):

        if task_id in self.tasks:
            self.tasks[task_id]["assigned_node"] = node_id
            print(f"Task assigned to {node_id}")

        else:
            print("Task not found!")

    # Store execution result
    def set_result(self, task_id, result):

        if task_id in self.tasks:
            self.tasks[task_id]["result"] = result


    # Store original function and arguments for recovery
    def set_execution_details(self, task_id, func, args):

        if task_id in self.tasks:
            self.tasks[task_id]["execution_func"] = func
            self.tasks[task_id]["execution_args"] = args


    # Get a particular task
    def get_task(self, task_id):

        return self.tasks.get(task_id)


    # Get incomplete tasks assigned to a particular node
    def get_incomplete_tasks_for_node(self, node_id):

        incomplete_tasks = []

        for task in self.tasks.values():

            if (
                task["assigned_node"] == node_id
                and task["status"] in ["ASSIGNED", "RUNNING", "FAILED"]
            ):
                incomplete_tasks.append(task)

        return incomplete_tasks


    # Get all tasks
    def get_all_tasks(self):

        return list(self.tasks.values())


if __name__ == "__main__":

    manager = TaskManager()

    task_id = manager.create_task(
        "multiply",
        "10 * 20"
    )

    manager.assign_task(task_id, "NODE_A")

    manager.update_status(task_id, "RUNNING")

    manager.set_result(task_id, 200)

    manager.update_status(task_id, "COMPLETED")

    print("\nTask Details:")
    print(manager.get_task(task_id))
