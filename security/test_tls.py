
import asyncio

from security.ssl_config import (
    create_server_context,
    create_client_context
)


HOST = "127.0.0.1"
PORT = 6003


async def handle_client(reader, writer):
    print("Secure client connected!")

    data = await reader.read(1024)

    print("Received:", data.decode())

    writer.write(b"Secure response from server")
    await writer.drain()

    writer.close()
    await writer.wait_closed()


async def main():
    server_context = create_server_context()

    server = await asyncio.start_server(
        handle_client,
        HOST,
        PORT,
        ssl=server_context
    )

    print("TLS server started")

    async with server:
        client_context = create_client_context()

        reader, writer = await asyncio.open_connection(
            HOST,
            PORT,
            ssl=client_context,
            server_hostname="localhost"
        )

        print("TLS connection established!")

        writer.write(b"Hello from secure client")
        await writer.drain()

        response = await reader.read(1024)

        print("Server response:", response.decode())

        writer.close()
        await writer.wait_closed()


if __name__ == "__main__":
    asyncio.run(main())
