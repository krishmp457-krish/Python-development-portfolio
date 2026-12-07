
from security.signature import (
    generate_key_pair,
    sign_request,
    verify_signature
)


# Generate keys for NODE_A
private_key, public_key = generate_key_pair()

# Create a task request
request_data = b'{"task": "multiply", "args": [10, 20]}'

# Sign the request
signature = sign_request(
    private_key,
    request_data
)

# Verify the original request
result = verify_signature(
    public_key,
    request_data,
    signature
)

print("Original request valid:", result)


# Modify the request
modified_request = b'{"task": "multiply", "args": [10, 50]}'

# Verify the modified request
result = verify_signature(
    public_key,
    modified_request,
    signature
)

print("Modified request valid:", result)
