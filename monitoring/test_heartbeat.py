
import asyncio

from monitoring.heartbeat import HeartbeatMonitor


async def main():

    # Create two heartbeat monitors with different ports
    node_a = HeartbeatMonitor(
        node_id="NODE_A",
        host="127.0.0.1",
        port=6001,
        interval=2,
        timeout=6
    )

    node_b = HeartbeatMonitor(
        node_id="NODE_B",
        host="127.0.0.1",
        port=6002,
        interval=2,
        timeout=6
    )

    # Register each node as a peer
    node_a.add_peer(
        "NODE_B",
        "127.0.0.1",
        6002
    )

    node_b.add_peer(
        "NODE_A",
        "127.0.0.1",
        6001
    )

    # Start both heartbeat services
    print("\nStarting NODE_A and NODE_B...")

    task_a = asyncio.create_task(node_a.start())
    task_b = asyncio.create_task(node_b.start())

    try:
        # Allow both nodes to exchange heartbeats
        print("\nBoth nodes are running for 5 seconds...")
        await asyncio.sleep(5)

        # Stop NODE_A
        print("\nStopping NODE_A...")
        node_a.stop()

        # Wait for NODE_B to detect NODE_A failure
        print("\nNODE_B is monitoring NODE_A...")
        print("Waiting 10 seconds for failure detection...")

        await asyncio.sleep(10)

        # Stop NODE_B
        print("\nStopping NODE_B...")
        node_b.stop()

    finally:
        # Ensure both services are stopped
        node_a.stop()
        node_b.stop()

        await asyncio.gather(
            task_a,
            task_b,
            return_exceptions=True
        )

    print("\nHeartbeat test completed!")


if __name__ == "__main__":
    asyncio.run(main())
