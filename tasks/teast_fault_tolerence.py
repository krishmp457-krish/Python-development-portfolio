
from tasks.task_dispatcher import TaskDispatcher
from tasks.task_recovery import TaskRecovery


def multiply(a, b):
    return a * b


# Create dispatcher and recovery manager
dispatcher = TaskDispatcher()

recovery = TaskRecovery(dispatcher)


# Node resource information
node_resources = {
    "NODE_A": {
        "cpu_usage": 30,
        "status": "ONLINE"
    },

    "NODE_B": {
        "cpu_usage": 10,
        "status": "ONLINE"
    }
}


print("Initially, NODE_B has lower CPU usage.")

# Simulate NODE_B going offline
# Create a task that was running on NODE_B
task_id = dispatcher.manager.create_task(
    "multiply",
    str((10, 20))
)

# Save original execution details
dispatcher.manager.set_execution_details(
    task_id,
    multiply,
    (10, 20)
)

# Assign task to NODE_B
dispatcher.manager.assign_task(
    task_id,
    "NODE_B"
)

dispatcher.manager.update_status(
    task_id,
    "RUNNING"
)
node_resources["NODE_B"]["status"] = "OFFLINE"

print("\nNODE_B is now OFFLINE.")

# Recover and reroute the task
result = recovery.handle_node_failure(
    failed_node_id="NODE_B",
    func=multiply,
    args=(10, 20),
    node_resources=node_resources
)

print("\nFinal Result:", result)
