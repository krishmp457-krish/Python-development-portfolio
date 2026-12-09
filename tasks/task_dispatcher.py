
import asyncio

from tasks.task_manager import TaskManager
from tasks.task_scheduler import TaskScheduler
from networking.task_client import send_task


class TaskDispatcher:

    def __init__(self):

        self.manager = TaskManager()
        self.scheduler = TaskScheduler()

        # Node ID -> network address

        self.node_addresses = {
            "NODE_A": {
                "host": "127.0.0.1",
                "port": 5002
            },

            "NODE_B": {
                "host": "127.0.0.1",
                "port": 5003
            }
        }
    def dispatch_task(self, func, args, node_resources, selected_node=None):

        # 1. Create task
        task_id = self.manager.create_task(
            func.__name__,
            str(args)
        )
        self.manager.set_execution_details(
            task_id,
            func,
            args
        )

        # Retry an existing task on another node


        # 2. Select node
        # Select node only if recovery has not already selected one
        if selected_node is None:
            selected_node = self.scheduler.select_node(
                node_resources
            )

        if selected_node is None:
            self.manager.update_status(
                task_id, "FAILED"
            )
            return None

        # 3. Check selected node address
        if selected_node not in self.node_addresses:
            print("Node address not configured!")

            self.manager.update_status(
                task_id, "FAILED"
            )
            return None

        address = self.node_addresses[selected_node]

        # 4. Assign task
        self.manager.assign_task(
            task_id, selected_node
        )

        self.manager.update_status(
            task_id, "ASSIGNED"
        )

        try:

            # 5. Send task to remote node
            self.manager.update_status(
                task_id, "RUNNING"
            )

            result = asyncio.run(
                send_task(
                    func,
                    *args,
                    host=address["host"],
                    port=address["port"]
                )
            )

            # 6. Store result
            self.manager.set_result(
                task_id, result
            )

            # 7. Update status
            self.manager.update_status(
                task_id, "COMPLETED"
            )

            print("\nTask completed successfully!")

            return result

        except Exception as error:

            print("Task execution failed:", error)

            self.manager.update_status(
                task_id, "FAILED"
            )

            return None

    # Retry an existing task on another node
    def retry_task(self, task, selected_node):

        task_id = task["task_id"]

        func = task.get("execution_func")
        args = task.get("execution_args")

        if func is None or args is None:
            print("Original task execution details missing!")
            return None

        if selected_node not in self.node_addresses:
            print("Node address not configured!")
            return None

        address = self.node_addresses[selected_node]

        print(f"Retrying original task: {task_id}")

        # Reassign the original task
        self.manager.assign_task(task_id, selected_node)
        self.manager.update_status(task_id, "ASSIGNED")

        try:
            self.manager.update_status(task_id, "RUNNING")

            result = asyncio.run(
                send_task(
                    func,
                    *args,
                    host=address["host"],
                    port=address["port"]
                )
            )

            self.manager.set_result(task_id, result)
            self.manager.update_status(task_id, "COMPLETED")

            print("Original task recovered successfully!")
            print("Task ID:", task_id)
            print("Executed on:", selected_node)
            print("Result:", result)

            return result

        except Exception as error:
            print("Task retry failed:", error)
            self.manager.update_status(task_id, "FAILED")
            return None

