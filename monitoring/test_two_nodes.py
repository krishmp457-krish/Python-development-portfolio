
import time
import threading

from node import Node


# Create two nodes with different heartbeat ports
node_a = Node(heartbeat_port=6001)
node_b = Node(heartbeat_port=6002)


# Register NODE_B in NODE_A's heartbeat monitor
node_a.heartbeat_monitor.add_peer(
    node_b.node_id,
    "127.0.0.1",
    6002
)

# Register NODE_A in NODE_B's heartbeat monitor
node_b.heartbeat_monitor.add_peer(
    node_a.node_id,
    "127.0.0.1",
    6001
)


# Start heartbeat services in separate threads
thread_a = threading.Thread(
    target=node_a.run_heartbeat,
    daemon=True
)

thread_b = threading.Thread(
    target=node_b.run_heartbeat,
    daemon=True
)


try:
    # Start both nodes
    print("\nStarting NODE_A and NODE_B...")
    thread_a.start()
    thread_b.start()

    # Allow both nodes to exchange heartbeats
    print("\nBoth nodes are running for 5 seconds...")
    time.sleep(5)

    # Stop NODE_A only
    print("\nStopping NODE_A...")
    node_a.stop()

    # NODE_B continues running
    print("\nNODE_B is still running and monitoring NODE_A...")
    print("Waiting 10 seconds to detect NODE_A as OFFLINE...")

    time.sleep(10)

    # Stop NODE_B
    print("\nStopping NODE_B...")
    node_b.stop()

    print("\nHeartbeat test completed!")

except KeyboardInterrupt:
    print("\nTest interrupted by user.")

    node_a.stop()
    node_b.stop()
