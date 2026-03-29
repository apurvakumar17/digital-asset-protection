"""
Cryptography Module
Handles password-based encryption, decryption and hashing.
"""

import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def get_hash(data: str) -> str:
    """
    Generate SHA256 hash of the input data.
    Useful for proving ownership.
    """
    sha256 = hashlib.sha256()
    sha256.update(data.encode('utf-8'))
    return sha256.hexdigest()

def derive_key(password: str, salt: bytes = b'ip_protection_salt') -> bytes:
    """
    Derive a strong key from the user's password using PBKDF2.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
    return key

def encrypt_data(data: str, password: str) -> str:
    """
    Encrypt string data using AES via Fernet with a password-derived key.
    """
    if not password:
        return data  # No encryption if password is not provided

    key = derive_key(password)
    f = Fernet(key)
    encrypted = f.encrypt(data.encode('utf-8'))
    return base64.b64encode(encrypted).decode('utf-8')

def decrypt_data(encrypted_data_str: str, password: str) -> str:
    """
    Decrypt string data using AES via Fernet with a password-derived key.
    """
    if not password:
        return encrypted_data_str

    try:
        key = derive_key(password)
        f = Fernet(key)
        encrypted_bytes = base64.b64decode(encrypted_data_str.encode('utf-8'))
        decrypted = f.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    except Exception as e:
        raise ValueError("Decryption failed. Invalid password or corrupted data.") from e
