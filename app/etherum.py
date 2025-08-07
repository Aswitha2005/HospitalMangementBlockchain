from web3 import Web3

# Replace with your Infura Project URL
infura_url = "https://mainnet.infura.io/v3/a12201ab8b344e91b15ef6aa79b78e9c"
web3 = Web3(Web3.HTTPProvider(infura_url))

if web3.isConnected():
    print("Connected to Ethereum!")
else:
    print("Connection failed.")


from ecdsa import SigningKey, SECP256k1
from cryptography.hazmat.primitives import serialization

# Generate Private Key
private_key = SigningKey.generate(curve=SECP256k1)

# Generate Public Key from Private Key
public_key = private_key.get_verifying_key()

# Serialize keys to save or display
private_key_pem = private_key.to_pem().decode('utf-8')  # PEM format for private key
public_key_pem = public_key.to_pem().decode('utf-8')    # PEM format for public key

# Remove the headers and footers
def remove_pem_headers(pem_key):
    """Remove headers and footers from a PEM key."""
    lines = pem_key.splitlines()
    base64_key = "\n".join(line for line in lines if not line.startswith("-----"))
    return base64_key

# Cleaned keys
cleaned_private_key = remove_pem_headers(private_key_pem)
cleaned_public_key = remove_pem_headers(public_key_pem)

print("Cleaned Private Key:")
print(cleaned_private_key)
print("\nCleaned Public Key:")
print(cleaned_public_key)