
import threading
import asyncio
import time

# Heartbeat module
from monitoring.heartbeat import HeartbeatMonitor

# Networking modules
from networking import server
from networking import client

# Peer Discovery
from discovery.peer_discovery import PeerDiscovery
from monitoring.resource_monitoring import get_system_resources

# Kademlia Utilities
from discovery.kademlia_utils import (
    generate_node_id,
    find_closest_peers
)

from tasks.task_dispatcher import TaskDispatcher
from tasks.task_recovery import TaskRecovery

from dashboard.cli_dashboard import run_live_dashboard


class Node:

    def __init__(self, heartbeat_port=6001):

        print("\nInitializing MeshWeaver Node...")

        # 1. Initialize Peer Discovery
        self.discovery = PeerDiscovery()

        self.node_id = self.discovery.node_id
        self.running = False
        self.server_thread = None

        # 2. Access Routing Table
        self.routing_table = self.discovery.routing_table

        # 3. Initialize Heartbeat Monitoring
        self.heartbeat_monitor = HeartbeatMonitor(
            node_id=self.node_id,
            host="127.0.0.1",
            port=heartbeat_port,
            interval=2,
            timeout=6
        )

        self.heartbeat_thread = None
        # Register known heartbeat peers
        self.heartbeat_monitor.add_peer(
            "NODE_A",
            "127.0.0.1",
            6001
        )

        self.heartbeat_monitor.add_peer(
            "NODE_B",
            "127.0.0.1",
            6002
        )

        print("Node ID:", self.node_id)

        print("Peer Discovery Initialized")
        print("Routing Table Initialized")
        print("Heartbeat Initialized")


        # Initialize Task Dispatcher
        self.task_dispatcher = TaskDispatcher()

        # Share the dispatcher's TaskManager
        self.task_manager = self.task_dispatcher.manager
        # Initialize automatic task recovery
        self.task_recovery = TaskRecovery(
            self.task_dispatcher
        )

        # Connect heartbeat failure detection to task recovery
        self.heartbeat_monitor.on_peer_offline = (
            self.handle_peer_failure
        )

        print("Task Dispatcher Initialized")
        print("Task Manager Connected")

    # Run heartbeat service
    def run_heartbeat(self):

        asyncio.run(
            self.heartbeat_monitor.start()
        )

    # Display resources
    def display_resources(self):

        resources = get_system_resources()

        print("\n========== NODE RESOURCE STATUS ==========")

        print(f"Node ID: {self.node_id}")
        print(f"CPU Usage: {resources['cpu_usage']}%")
        print(f"RAM Usage: {resources['memory']['percentage']}%")
        print(f"Total RAM: {resources['memory']['total']} GB")
        print(f"Available RAM: {resources['memory']['available']} GB")

        print("==========================================")

    # Display all components
    def display_components(self):

        print("\n========== MESHWEAVER COMPONENTS ==========")

        print("\n1. Peer Discovery")
        self.discovery.display_network()

        print("\n2. Kademlia Routing Table")
        self.discovery.display_routing_table()

    # Find closest peers using Kademlia utilities
    def find_peers(self, target_id=None, count=5):

        if target_id is None:
            target_id = generate_node_id()

        peers = self.routing_table.get_all_peers()

        closest = find_closest_peers(
            target_id,
            peers,
            count
        )

        print("\nClosest Peers:")

        for peer in closest:
            print(peer)

        return closest


    # Handle automatic peer failure

    def handle_peer_failure(self, failed_node_id):

        print(
            f"\nAutomatic recovery triggered for "
            f"{failed_node_id}"
        )

        resources = get_system_resources()

        node_resources = {}

        for peer_id, status in self.heartbeat_monitor.peers_status.items():

            if status == "ONLINE":

                node_resources[peer_id] = {
                    "cpu_usage": resources["cpu_usage"],
                    "status": "ONLINE"
                }

        self.task_recovery.handle_node_failure(
            failed_node_id=failed_node_id,
            node_resources=node_resources
        )



    # Start MeshWeaver
    def start(self):

        self.running = True

        print("\nStarting MeshWeaver Node...")

        # 4. Display components
        self.display_components()
        self.display_resources()

        # 5. Start Heartbeat Monitoring
        print("\nStarting Heartbeat Monitoring...")

        self.heartbeat_thread = threading.Thread(
            target=self.run_heartbeat,
            daemon=True
        )

        self.heartbeat_thread.start()

        print("Heartbeat monitoring started")

        # 6. Start Networking Server
        print("\nStarting Networking Server...")

        self.server_thread = threading.Thread(
            target=server.start_server,
            daemon=True
        )

        self.server_thread.start()

        # 7. Wait for Server
        if server.SERVER_READY.wait(timeout=5):

            print("\nServer is ready!")

            # 8. Start Networking Client
            print("\nStarting Networking Client...")

            client.start_client()

        else:

            print("\nServer failed to start!")

        print("\nMeshWeaver Node execution completed!")

        # Keep node alive for heartbeat monitoring
        # Start live CLI dashboard
        print("\nLaunching MeshWeaver Dashboard...")

        run_live_dashboard(self)

    # Stop Node
    def stop(self):

        self.running = False

        # Stop heartbeat service
        self.heartbeat_monitor.stop()

        print("\nMeshWeaver Node stopped!")


if __name__ == "__main__":

    node = Node()
    node.start()
