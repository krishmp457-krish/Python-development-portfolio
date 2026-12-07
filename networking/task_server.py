
import asyncio
import json
import base64
import binascii
from pathlib import Path

from tasks.serializer import (
    deserialize_task,
    serialize_result
)

from security.ssl_config import create_server_context
from security.signature import verify_signature


HOST = "127.0.0.1"
PORT = 5002

# NODE_A's trusted public key
PUBLIC_KEY_PATH = (
    Path(__file__).parent.parent
    / "security"
    / "keys"
    / "node_a_public.pem"
)


def load_public_key():
    """Load NODE_A's trusted public key."""

    if not PUBLIC_KEY_PATH.exists():
        raise FileNotFoundError(
            f"Public key not found: {PUBLIC_KEY_PATH}"
        )

    return PUBLIC_KEY_PATH.read_bytes()


async def handle_client(reader, writer):
    address = writer.get_extra_info("peername")
    print(f"Connected to Node: {address}")

    response = {}

    try:
        # Load trusted public key
        public_key_bytes = load_public_key()

        # Receive request
        data = await reader.readline()

        if not data:
            raise ValueError("Empty task request received")

        request = json.loads(data.decode("utf-8"))

        # Extract task and signature
        task_bytes = base64.b64decode(
            request["task"],
            validate=True
        )

        signature = base64.b64decode(
            request["signature"],
            validate=True
        )

        # Verify signature BEFORE deserializing
        valid = verify_signature(
            public_key_bytes,
            task_bytes,
            signature
        )

        if not valid:
            print("Invalid signature - task rejected")

            response = {
                "status": "error",
                "message": "Invalid task signature"
            }

        else:
            print("Task signature verified successfully")

            # Deserialize only after verification
            func, args, kwargs = deserialize_task(
                task_bytes
            )

            print(f"Executing function: {func.__name__}")

            # Execute synchronous function without
            # blocking the asyncio event loop
            result = await asyncio.to_thread(
                func,
                *args,
                **kwargs
            )

            result_bytes = serialize_result(result)

            response = {
                "status": "success",
                "result": base64.b64encode(
                    result_bytes
                ).decode("utf-8")
            }

            print(f"Task completed. Result: {result}")

    except (
        json.JSONDecodeError,
        KeyError,
        ValueError,
        binascii.Error
    ) as e:
        print("Invalid task request:", e)

        response = {
            "status": "error",
            "message": "Invalid task request"
        }

    except Exception as e:
        print("Task execution error:", e)

        response = {
            "status": "error",
            "message": str(e)
        }

    try:
        writer.write(
            (json.dumps(response) + "\n").encode("utf-8")
        )

        await writer.drain()

    finally:
        writer.close()
        await writer.wait_closed()


async def start_server():
    # Create TLS server context
    ssl_context = create_server_context()

    # Start server with TLS encryption
    server = await asyncio.start_server(
        handle_client,
        HOST,
        PORT,
        ssl=ssl_context
    )

    print(
        f"MeshWeaver Secure Task Server running "
        f"on {HOST}:{PORT}"
    )

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(start_server())
