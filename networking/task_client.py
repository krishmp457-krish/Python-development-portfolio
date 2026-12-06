
import asyncio
import json
import base64

from tasks.serializer import (
    serialize_task,
    deserialize_result
)

from security.ssl_config import create_client_context


HOST = "127.0.0.1"
PORT = 5002


# Function that will execute on the remote node
def multiply(a, b):
    return a * b


async def send_task(func, *args, host=HOST, port=PORT, **kwargs):

    # Create TLS client context
    ssl_context = create_client_context()

    # Establish secure TLS connection
    reader, writer = await asyncio.open_connection(
        host,
        port,
        ssl=ssl_context,
        server_hostname="localhost"
    )

    try:
        print("Securely connected to MeshWeaver Node")

        task_bytes = serialize_task(func, args, kwargs)

        request = {
            "task": base64.b64encode(
                task_bytes
            ).decode()
        }

        writer.write(
            (json.dumps(request) + "\n").encode()
        )

        await writer.drain()

        print("Task sent securely!")

        response_data = await reader.readline()

        response = json.loads(response_data.decode())

        if response["status"] == "success":

            result_bytes = base64.b64decode(
                response["result"]
            )

            result = deserialize_result(result_bytes)

            print("Remote execution successful!")
            print("Result received:", result)

            # Return result to Task Dispatcher
            return result

        else:
            raise RuntimeError(
                response.get(
                    "message",
                    "Remote execution failed"
                )
            )

    finally:
        writer.close()
        await writer.wait_closed()


async def main():
    await send_task(multiply, 20, 20)


if __name__ == "__main__":
    asyncio.run(main())
