
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey
)

from cryptography.hazmat.primitives import serialization


def generate_key_pair():
    """Generate an Ed25519 public/private key pair."""

    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    return private_bytes, public_bytes


def sign_request(private_key_bytes, request_data):
    """Sign the task request."""

    private_key = serialization.load_pem_private_key(
        private_key_bytes,
        password=None
    )

    signature = private_key.sign(request_data)

    return signature


def verify_signature(public_key_bytes, request_data, signature):
    """Verify the task request signature."""

    try:
        public_key = serialization.load_pem_public_key(
            public_key_bytes
        )

        public_key.verify(
            signature,
            request_data
        )

        return True

    except Exception:
        return False
