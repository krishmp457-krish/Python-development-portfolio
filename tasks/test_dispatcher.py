
from tasks.task_dispatcher import TaskDispatcher
from networking.task_client import multiply


dispatcher = TaskDispatcher()

# CPU reports from available nodes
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

# Submit task through the dispatcher
result = dispatcher.dispatch_task(
    multiply,
    (20, 20),
    node_resources
)

print("\nFinal Result:", result)

print("\nTask Details:")
print(dispatcher.manager.get_all_tasks())

