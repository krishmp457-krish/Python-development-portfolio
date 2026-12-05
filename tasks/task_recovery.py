
from tasks.task_dispatcher import TaskDispatcher


class TaskRecovery:

    def __init__(self, dispatcher):

        self.dispatcher = dispatcher
        self.manager = dispatcher.manager
        self.scheduler = dispatcher.scheduler

    def handle_node_failure(
        self,
        failed_node_id,
        func,
        args,
        node_resources
    ):

        print(f"\n{failed_node_id} went OFFLINE!")
        print("Starting task recovery...")

        # Mark the failed node as offline
        if failed_node_id in node_resources:
            node_resources[failed_node_id]["status"] = "OFFLINE"

        # Remove the failed node from available resources
        available_resources = {
            node_id: resources
            for node_id, resources in node_resources.items()
            if node_id != failed_node_id
            and resources.get("status") == "ONLINE"
        }

        # Check whether another node is available
        if not available_resources:

            print("No online nodes available!")
            return None

        # Select another node
        new_node = self.scheduler.select_node(
            available_resources
        )

        if new_node is None:

            print("No node available for rerouting!")
            return None

        print(f"Re-routing task to {new_node}...")

        # Dispatch the task using your existing dispatcher
        result = self.dispatcher.dispatch_task(
            func,
            args,
            available_resources
        )

        if result is not None:

            print("\nTask recovery successful!")
            print(f"Executed on: {new_node}")
            print(f"Result: {result}")

        else:

            print("\nTask recovery failed!")

        return result
