
import asyncio

from monitoring.heartbeat import HeartbeatMonitor
from tasks.task_dispatcher import TaskDispatcher
from tasks.task_recovery import TaskRecovery


def multiply(a, b):
    return a * b


async def main():
    print("\nInitializing automatic recovery test...")

    dispatcher = TaskDispatcher()
    recovery = TaskRecovery(dispatcher)

    node_a = HeartbeatMonitor(
        "NODE_A", host="127.0.0.1", port=6001,
        interval=2, timeout=6
    )

    node_b = HeartbeatMonitor(
        "NODE_B", host="127.0.0.1", port=6002,
        interval=2, timeout=6
    )

    node_a.add_peer("NODE_B", "127.0.0.1", 6002)
    node_b.add_peer("NODE_A", "127.0.0.1", 6001)

    # Simulate a running task on NODE_B
    task_id = dispatcher.manager.create_task(
        "multiply", str((10, 20))
    )

    dispatcher.manager.set_execution_details(
        task_id, multiply, (10, 20)
    )

    dispatcher.manager.assign_task(task_id, "NODE_B")
    dispatcher.manager.update_status(task_id, "RUNNING")

    # NODE_A detects NODE_B failure and recovers its task
    def recover(failed_node_id):
        node_resources = {
            "NODE_A": {
                "cpu_usage": 30,
                "status": "ONLINE"
            },
            "NODE_B": {
                "cpu_usage": 10,
                "status": "OFFLINE"
            }
        }

        recovery.handle_node_failure(
            failed_node_id, node_resources
        )

    node_a.on_peer_offline = recover

    task_a = asyncio.create_task(node_a.start())
    task_b = asyncio.create_task(node_b.start())

    try:
        print("\nWaiting for heartbeat connection...")
        await asyncio.sleep(5)

        print("\nStopping NODE_B to simulate failure...")
        node_b.stop()

        print("\nWaiting for automatic recovery...")
        await asyncio.sleep(10)

    finally:
        node_a.stop()
        node_b.stop()

        await asyncio.gather(
            task_a, task_b,
            return_exceptions=True
        )

    print("\nFinal task information:")
    print(dispatcher.manager.get_task(task_id))


if __name__ == "__main__":
    asyncio.run(main())
