"""
Encryption Engine - Simple XOR-based encryption for sensitive prompt storage.
Note: This is NOT cryptographically secure. For production use, consider
using the cryptography library or system keychain.
"""

import base64
import hashlib
import os
from typing import Optional


class EncryptionEngine:
    """Simple encryption for prompt content."""

    @staticmethod
    def _derive_key(key: str, length: int = 32) -> bytes:
        """Derive a fixed-length key from a passphrase."""
        return hashlib.sha256(key.encode()).digest()[:length]

    @staticmethod
    def encrypt(plaintext: str, key: str) -> str:
        """Encrypt text using XOR with derived key."""
        if not key:
            raise ValueError("Encryption key is required")
        derived = EncryptionEngine._derive_key(key)
        data = plaintext.encode("utf-8")
        encrypted = bytes(b ^ derived[i % len(derived)] for i, b in enumerate(data))
        return base64.b64encode(encrypted).decode("ascii")

    @staticmethod
    def decrypt(ciphertext: str, key: str) -> str:
        """Decrypt text using XOR with derived key."""
        if not key:
            raise ValueError("Decryption key is required")
        derived = EncryptionEngine._derive_key(key)
        try:
            data = base64.b64decode(ciphertext)
            decrypted = bytes(b ^ derived[i % len(derived)] for i, b in enumerate(data))
            return decrypted.decode("utf-8")
        except Exception as e:
            raise ValueError(f"Decryption failed: {e}")

    @staticmethod
    def generate_key(length: int = 32) -> str:
        """Generate a random encryption key."""
        return base64.b64encode(os.urandom(length)).decode("ascii")[:length]
