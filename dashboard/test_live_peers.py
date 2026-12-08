
import time

from node import Node
from dashboard.cli_dashboard import (
    get_peer_information,
    create_dashboard
)
from monitoring.resource_monitoring import get_system_resources


node = Node(heartbeat_port=6001)

# Register a test peer
node.heartbeat_monitor.add_peer(
    "TEST_NODE_B",
    "127.0.0.1",
    6002
)

# Simulate an online peer using the actual heartbeat monitor
node.heartbeat_monitor.record_heartbeat("TEST_NODE_B")

print("\nPeer status after heartbeat:")
print(get_peer_information(node))

# Simulate heartbeat timeout
node.heartbeat_monitor.last_seen["TEST_NODE_B"] = (
    time.time() - 10
)

node.heartbeat_monitor.check_nodes()

print("\nPeer status after timeout:")
print(get_peer_information(node))

# Display dashboard
resources = get_system_resources()

node_info = {
    "node_id": node.node_id,
    "status": "ONLINE",
    "cpu_usage": resources["cpu_usage"],
    "ram_usage": resources["memory"]["percentage"]
}

peers = get_peer_information(node)

task_info = {
    "task_id": "N/A",
    "assigned_node": "N/A",
    "status": "NO TASKS",
    "result": "N/A"
}

create_dashboard(node_info, peers, task_info)
