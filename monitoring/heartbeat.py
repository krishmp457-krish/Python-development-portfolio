
import asyncio
import json
import time
import threading


class HeartbeatProtocol(asyncio.DatagramProtocol):

    def __init__(self, monitor):
        self.monitor = monitor

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, address):
        try:
            message = json.loads(data.decode())

            if message.get("type") == "heartbeat":
                node_id = message.get("node_id")

                if node_id:
                    self.monitor.record_heartbeat(node_id)

        except (json.JSONDecodeError, UnicodeDecodeError):
            print("Invalid heartbeat message received")


class HeartbeatMonitor:

    def __init__(
        self,
        node_id,
        host="127.0.0.1",
        port=6000,
        interval=2,
        timeout=6
    ):

        self.node_id = node_id
        self.host = host
        self.port = port

        self.interval = interval
        self.timeout = timeout

        self.peers = {}
        self.last_seen = {}
        self.peers_status = {}

        self.transport = None
        self.running = False
        self.on_peer_offline = None

    # Register a peer
    def add_peer(self, peer_id, host, port):

        self.peers[peer_id] = (host, port)

        self.last_seen[peer_id] = time.time()
        self.peers_status[peer_id] = "UNKNOWN"

        print(f"Peer registered: {peer_id}")

    # Record received heartbeat
    def record_heartbeat(self, peer_id):

        if peer_id in self.peers:

            self.last_seen[peer_id] = time.time()

            if self.peers_status[peer_id] != "ONLINE":
                print(f"{peer_id} - ONLINE")

            self.peers_status[peer_id] = "ONLINE"

    # Start heartbeat service
    async def start(self):

        loop = asyncio.get_running_loop()

        try:
            self.transport, _ = await loop.create_datagram_endpoint(
                lambda: HeartbeatProtocol(self),
                local_addr=(self.host, self.port)
            )

            self.running = True

            print(
                f"Heartbeat service started for "
                f"{self.node_id} on port {self.port}"
            )

            await self.send_heartbeats()

        finally:

            self.running = False

            if self.transport:
                self.transport.close()
                self.transport = None

    # Send heartbeat messages periodically
    async def send_heartbeats(self):

        while self.running:

            message = {
                "type": "heartbeat",
                "node_id": self.node_id
            }

            data = json.dumps(message).encode()

            for peer_id, address in self.peers.items():

                self.transport.sendto(data, address)

            self.check_nodes()

            await asyncio.sleep(self.interval)

    # Detect offline nodes

    # Detect offline nodes and notify recovery
    def check_nodes(self):

        current_time = time.time()

        for peer_id, last_time in self.last_seen.items():

            elapsed = current_time - last_time

            if elapsed > self.timeout:
                status = "OFFLINE"
            elif self.peers_status[peer_id] == "UNKNOWN":
                status = "UNKNOWN"
            else:
                status = "ONLINE"

            if self.peers_status[peer_id] != status:

                print(f"{peer_id} - {status}")

                self.peers_status[peer_id] = status

                # Trigger recovery when a peer goes offline
                if status == "OFFLINE" and self.on_peer_offline:

                    threading.Thread(
                        target=self.on_peer_offline,
                        args=(peer_id,),
                        daemon=True
                    ).start()


    # Stop heartbeat service
    def stop(self):

        if not self.running and self.transport is None:
            return

        self.running = False

        if self.transport:
            self.transport.close()
            self.transport = None

        print(f"Heartbeat service stopped for {self.node_id}")
