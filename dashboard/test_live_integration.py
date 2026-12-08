
from node import Node
from dashboard.cli_dashboard import (
    get_peer_information,
    get_task_information,
    create_dashboard
)
from monitoring.resource_monitoring import get_system_resources


# Initialize Node
node = Node()

# Register a sample task through the real dispatcher
task_id = node.task_manager.create_task(
    "multiply",
    "20 * 20"
)

node.task_manager.assign_task(task_id, node.node_id)
node.task_manager.update_status(task_id, "COMPLETED")
node.task_manager.set_result(task_id, 400)

# Prepare actual node information
resources = get_system_resources()

node_info = {
    "node_id": node.node_id,
    "status": "ONLINE",
    "cpu_usage": resources["cpu_usage"],
    "ram_usage": resources["memory"]["percentage"]
}

# Read actual heartbeat and task information
peers = get_peer_information(node)
task_info = get_task_information(node.task_manager)

# Display dashboard
create_dashboard(node_info, peers, task_info)
