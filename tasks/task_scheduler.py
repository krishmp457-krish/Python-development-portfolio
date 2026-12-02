
class TaskScheduler:

    def __init__(self):
        print("Task Scheduler Initialized")

    def select_node(self, node_resources):

        available_nodes = {}

        # Find nodes that are online
        for node_id, resources in node_resources.items():

            if resources.get("status") == "ONLINE":
                available_nodes[node_id] = resources["cpu_usage"]

        if not available_nodes:
            print("No available nodes!")
            return None

        # Select node with lowest CPU usage
        selected_node = min(
            available_nodes,
            key=available_nodes.get
        )

        print("\n========== TASK SCHEDULING ==========")

        for node, cpu in available_nodes.items():
            print(f"{node} - CPU Usage: {cpu}%")

        print("\nSelected Node:", selected_node)

        return selected_node
