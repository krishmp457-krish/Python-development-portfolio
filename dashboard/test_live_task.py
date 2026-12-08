from node import Node
from dashboard.cli_dashboard import (
    get_task_information,
    create_dashboard
)
from monitoring.resource_monitoring import get_system_resources

# Initialize Node
node = Node()

# Create a sample task using the actual TaskManager
task_id = node.task_manager.create_task(
    "multiply",
    "20 * 20"
)

# Assign and update task
node.task_manager.assign_task(task_id, node.node_id)
node.task_manager.update_status(task_id, "RUNNING")

# Set result and complete task
node.task_manager.set_result(task_id, 400)
node.task_manager.update_status(task_id, "COMPLETED")

# Get actual system resources
resources = get_system_resources()

node_info = {
    "node_id": node.node_id,
    "status": "ONLINE",
    "cpu_usage": resources["cpu_usage"],
    "ram_usage": resources["memory"]["percentage"]
}

# Get actual task information
task_info = get_task_information(node.task_manager)

# Display dashboard
create_dashboard(
    node_info,
    {},
    task_info
)