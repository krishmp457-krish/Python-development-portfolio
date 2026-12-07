
import asyncio
import json
import base64
from pathlib import Path

from tasks.serializer import (
    serialize_task,
    deserialize_result
)

from security.ssl_config import create_client_context
from security.signature import sign_request


HOST = "127.0.0.1"
PORT = 5002

# NODE_A's private key
PRIVATE_KEY_PATH = (
    Path(__file__).parent.parent
    / "security"
    / "keys"
    / "node_a_private.pem"
)


# Function that will execute on the remote node
def multiply(a, b):
    return a * b


def load_private_key():
    """Load NODE_A's private key."""

    if not PRIVATE_KEY_PATH.exists():
        raise FileNotFoundError(
            f"Private key not found: {PRIVATE_KEY_PATH}"
        )

    return PRIVATE_KEY_PATH.read_bytes()


async def send_task(func, *args, host=HOST, port=PORT, **kwargs):

    # Load NODE_A's private key
    private_key_bytes = load_private_key()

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

        # Serialize task
        task_bytes = serialize_task(
            func,
            args,
            kwargs
        )

        # Sign the exact serialized task bytes
        signature = sign_request(
            private_key_bytes,
            task_bytes
        )

        # Encode task and signature for JSON transmission
        request = {
            "task": base64.b64encode(
                task_bytes
            ).decode("utf-8"),

            "signature": base64.b64encode(
                signature
            ).decode("utf-8")
        }

        # Send task and signature
        writer.write(
            (json.dumps(request) + "\n").encode("utf-8")
        )

        await writer.drain()

        print("Task signed and sent securely!")

        # Receive server response
        response_data = await reader.readline()

        if not response_data:
            raise RuntimeError(
                "Connection closed before receiving response"
            )

        response = json.loads(
            response_data.decode("utf-8")
        )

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
    result = await send_task(multiply, 20, 20)
    print("Final result:", result)


if __name__ == "__main__":
    asyncio.run(main())
