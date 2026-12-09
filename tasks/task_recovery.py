
from tasks.task_dispatcher import TaskDispatcher



class TaskRecovery:

    def __init__(self, dispatcher):

        self.dispatcher = dispatcher
        self.manager = dispatcher.manager
        self.scheduler = dispatcher.scheduler

    def get_failed_node_tasks(self, failed_node_id):

        tasks = self.manager.get_incomplete_tasks_for_node(
            failed_node_id
        )

        print(
            f"\nFound {len(tasks)} incomplete task(s) "
            f"on {failed_node_id}"
        )

        return tasks

    def handle_node_failure(
        self,
        failed_node_id,
        node_resources
    ):

        print(f"\n{failed_node_id} went OFFLINE!")
        print("Starting task recovery...")

        # Find unfinished tasks on the failed node
        failed_tasks = self.get_failed_node_tasks(
            failed_node_id
        )

        if not failed_tasks:
            print("No tasks require recovery.")
            return []

        # Exclude failed node and offline peers
        available_resources = {
            node_id: resources
            for node_id, resources in node_resources.items()
            if node_id != failed_node_id
            and resources.get("status") == "ONLINE"
        }

        if not available_resources:
            print("No online nodes available!")
            return None

        # Select replacement node
        new_node = self.scheduler.select_node(
            available_resources
        )

        if new_node is None:
            print("No node available for rerouting!")
            return None

        print(f"Re-routing tasks to {new_node}...")

        # Retry original tasks
        results = []

        for task in failed_tasks:

            result = self.dispatcher.retry_task(
                task,
                new_node
            )

            results.append(result)

        if all(result is not None for result in results):
            print("\nAll tasks recovered successfully!")
        else:
            print("\nSome tasks could not be recovered!")

        return results

