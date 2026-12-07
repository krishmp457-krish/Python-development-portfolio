
from pathlib import Path

from security.signature import generate_key_pair


# Create keys directory
KEY_DIR = Path(__file__).parent / "keys"
KEY_DIR.mkdir(exist_ok=True)

# Key file paths
PRIVATE_KEY_PATH = KEY_DIR / "node_a_private.pem"
PUBLIC_KEY_PATH = KEY_DIR / "node_a_public.pem"

# Avoid accidentally replacing existing keys
if PRIVATE_KEY_PATH.exists() or PUBLIC_KEY_PATH.exists():
    print("Keys already exist. Not overwriting them.")
else:
    # Generate key pair
    private_key, public_key = generate_key_pair()

    # Save private key
    PRIVATE_KEY_PATH.write_bytes(private_key)

    # Save public key
    PUBLIC_KEY_PATH.write_bytes(public_key)

    print("NODE_A keys generated successfully!")
    print("Private key:", PRIVATE_KEY_PATH)
    print("Public key:", PUBLIC_KEY_PATH)
