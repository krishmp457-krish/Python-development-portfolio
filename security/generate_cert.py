
from pathlib import Path
from datetime import datetime, timedelta, timezone
import ipaddress

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization


# Certificate folder
CERT_DIR = Path(__file__).parent / "certificates"
CERT_DIR.mkdir(exist_ok=True)

# Generate private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

# Certificate identity
subject = issuer = x509.Name([
    x509.NameAttribute(
        NameOID.COMMON_NAME,
        "localhost"
    )
])

# Generate certificate
now = datetime.now(timezone.utc)

certificate = (
    x509.CertificateBuilder()
    .subject_name(subject)
    .issuer_name(issuer)
    .public_key(private_key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now)
    .not_valid_after(now + timedelta(days=365))
    .add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(
                ipaddress.ip_address("127.0.0.1")
            )
        ]),
        critical=False
    )
    .add_extension(
        x509.BasicConstraints(
            ca=False,
            path_length=None
        ),
        critical=True
    )
    .sign(private_key, hashes.SHA256())
)

# Save certificate
with open(CERT_DIR / "server.crt", "wb") as file:
    file.write(
        certificate.public_bytes(
            serialization.Encoding.PEM
        )
    )

# Save private key
with open(CERT_DIR / "server.key", "wb") as file:
    file.write(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
    )

print("Certificate generated successfully!")
print("server.crt and server.key created.")
