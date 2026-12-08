
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.columns import Columns
import time
from rich.live import Live
from rich.console import Group

from monitoring.resource_monitoring import get_system_resources

console = Console()


def get_peer_information(node):
    """Read peer statuses from the existing heartbeat monitor."""

    heartbeat = node.heartbeat_monitor

    return heartbeat.peers_status.copy()


def get_task_information(task_manager):
    """Get the latest task information from TaskManager."""

    tasks = task_manager.get_all_tasks()

    if not tasks:
        return {
            "task_id": "N/A",
            "assigned_node": "N/A",
            "status": "NO TASKS",
            "result": "N/A"
        }

    # Get the most recently created task
    latest_task = tasks[-1]

    return {
        "task_id": latest_task.get("task_id", "N/A"),
        "assigned_node": latest_task.get("assigned_node") or "Not Assigned",
        "status": latest_task.get("status", "UNKNOWN"),
        "result": (
            latest_task.get("result")
            if latest_task.get("result") is not None
            else "Pending"
        )
    }


def run_live_dashboard(node):

    with Live(
        console=console,
        refresh_per_second=1,
        screen=True
    ) as live:

        try:
            while node.running:

                resources = get_system_resources()

                node_info = {
                    "node_id": node.node_id,
                    "status": "ONLINE",
                    "cpu_usage": resources["cpu_usage"],
                    "ram_usage": resources["memory"]["percentage"]
                }

                peers = get_peer_information(node)
                task_info = get_task_information(node.task_manager)

                # Build updated dashboard tables
                node_table = Table(title="Node Information")
                node_table.add_column("Property")
                node_table.add_column("Value")

                for key, value in node_info.items():
                    node_table.add_row(str(key), str(value))

                peer_table = Table(title="Connected Peers")
                peer_table.add_column("Peer ID")
                peer_table.add_column("Status")

                for peer_id, status in peers.items():
                    peer_table.add_row(str(peer_id), str(status))

                if not peers:
                    peer_table.add_row("No peers", "N/A")

                task_table = Table(title="Task Information")
                task_table.add_column("Property")
                task_table.add_column("Value")

                for key, value in task_info.items():
                    task_table.add_row(str(key), str(value))

                dashboard = Group(
                    Panel(
                        "[bold cyan]MESHWEAVER CLI DASHBOARD[/bold cyan]"
                    ),
                    Columns([node_table, peer_table]),
                    task_table
                )

                live.update(dashboard)

                time.sleep(1)

        except KeyboardInterrupt:
            node.stop()


def create_dashboard(node_info, peers, task_info):

    # Node information
    node_table = Table(title="Node Information")
    node_table.add_column("Property")
    node_table.add_column("Value")

    node_table.add_row("Node ID", str(node_info.get("node_id", "N/A")))
    node_table.add_row("Status", str(node_info.get("status", "UNKNOWN")))
    node_table.add_row("CPU Usage", f"{node_info.get('cpu_usage', 0)}%")
    node_table.add_row("RAM Usage", f"{node_info.get('ram_usage', 0)}%")

    # Peer information
    peer_table = Table(title="Connected Peers")
    peer_table.add_column("Peer ID")
    peer_table.add_column("Status")

    for peer_id, status in peers.items():
        peer_table.add_row(str(peer_id), str(status))

    if not peers:
        peer_table.add_row("No peers", "N/A")

    # Task information
    task_table = Table(title="Task Information")
    task_table.add_column("Property")
    task_table.add_column("Value")

    task_table.add_row("Task ID", str(task_info.get("task_id", "N/A")))
    task_table.add_row("Assigned Node", str(task_info.get("assigned_node", "N/A")))
    task_table.add_row("Status", str(task_info.get("status", "N/A")))
    task_table.add_row("Result", str(task_info.get("result", "N/A")))

    console.clear()

    console.print(
        Panel("[bold cyan]MESHWEAVER CLI DASHBOARD[/bold cyan]")
    )

    console.print(Columns([node_table, peer_table]))
    console.print(task_table)


if __name__ == "__main__":

    resources = get_system_resources()

    node_info = {
        "node_id": "NODE_A",
        "status": "ONLINE",
        "cpu_usage": resources["cpu_usage"],
        "ram_usage": resources["memory"]["percentage"]
    }

    # Temporary sample data for display testing
    peers = {
        "NODE_B": "ONLINE",
        "NODE_C": "OFFLINE"
    }

    task_info = {
        "task_id": "7403",
        "assigned_node": "NODE_B",
        "status": "COMPLETED",
        "result": 400
    }

    create_dashboard(node_info, peers, task_info)
