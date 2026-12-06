
import ssl
from pathlib import Path


CERT_DIR = Path(__file__).parent / "certificates"

CERT_FILE = CERT_DIR / "server.crt"
KEY_FILE = CERT_DIR / "server.key"


def create_server_context():
    """Create a TLS context for the server."""

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    context.load_cert_chain(
        certfile=str(CERT_FILE),
        keyfile=str(KEY_FILE)
    )

    return context


def create_client_context():
    """Create a TLS context for the client."""

    context = ssl.create_default_context(
        ssl.Purpose.SERVER_AUTH,
        cafile=str(CERT_FILE)
    )

    return context
