
from tasks.task_scheduler import TaskScheduler

scheduler = TaskScheduler()

# CPU information received from nodes
node_resources = {

    "NODE_A": {
        "cpu_usage": 75,
        "status": "ONLINE"
    },

    "NODE_B": {
        "cpu_usage": 25,
        "status": "ONLINE"
    },

    "NODE_C": {
        "cpu_usage": 55,
        "status": "ONLINE"
    }
}

# Select the node with lowest CPU usage
selected_node = scheduler.select_node(node_resources)

print("\nFinal Task Assignment:", selected_node)
