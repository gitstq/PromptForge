"""Tests for PromptForge encryption."""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from promptforge.crypto import EncryptionEngine


class TestEncryptionEngine(unittest.TestCase):
    def setUp(self):
        self.engine = EncryptionEngine()
        self.key = "test-secret-key-12345"

    def test_encrypt_decrypt(self):
        plaintext = "Hello, World! This is a secret prompt."
        encrypted = self.engine.encrypt(plaintext, self.key)
        decrypted = self.engine.decrypt(encrypted, self.key)
        self.assertEqual(plaintext, decrypted)

    def test_encrypt_different_keys(self):
        plaintext = "Secret message"
        encrypted1 = self.engine.encrypt(plaintext, "key1")
        encrypted2 = self.engine.encrypt(plaintext, "key2")
        self.assertNotEqual(encrypted1, encrypted2)

    def test_decrypt_wrong_key(self):
        plaintext = "Secret message"
        encrypted = self.engine.encrypt(plaintext, "key1")
        with self.assertRaises(ValueError):
            self.engine.decrypt(encrypted, "wrong-key")

    def test_empty_key_raises(self):
        with self.assertRaises(ValueError):
            self.engine.encrypt("test", "")

    def test_unicode_content(self):
        plaintext = "你好世界 🌍 こんにちは"
        encrypted = self.engine.encrypt(plaintext, self.key)
        decrypted = self.engine.decrypt(encrypted, self.key)
        self.assertEqual(plaintext, decrypted)

    def test_generate_key(self):
        key = self.engine.generate_key()
        self.assertEqual(len(key), 32)
        key2 = self.engine.generate_key()
        self.assertNotEqual(key, key2)

    def test_long_content(self):
        plaintext = "A" * 10000
        encrypted = self.engine.encrypt(plaintext, self.key)
        decrypted = self.engine.decrypt(encrypted, self.key)
        self.assertEqual(plaintext, decrypted)


if __name__ == "__main__":
    unittest.main()
