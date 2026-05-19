"""Tests for PromptForge vault storage."""

import sys
import os
import shutil
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from promptforge.vault import Vault
from promptforge.models import Prompt, Template


class TestVault(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.vault = Vault(self.temp_dir)
        self.vault.init(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_init(self):
        self.assertTrue(self.vault.is_initialized)
        self.assertTrue(self.vault.vault_path.exists())

    def test_double_init(self):
        result = self.vault.init(self.temp_dir)
        self.assertFalse(result)

    def test_save_and_get_prompt(self):
        p = Prompt(name="test", content="Hello {{name}}")
        self.vault.save_prompt(p)
        retrieved = self.vault.get_prompt("test")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.content, "Hello {{name}}")
        self.assertEqual(retrieved.variables, ["name"])

    def test_delete_prompt(self):
        p = Prompt(name="test", content="Hello")
        self.vault.save_prompt(p)
        self.assertTrue(self.vault.delete_prompt("test"))
        self.assertIsNone(self.vault.get_prompt("test"))

    def test_list_prompts(self):
        self.vault.save_prompt(Prompt(name="a", content="A"))
        self.vault.save_prompt(Prompt(name="b", content="B"))
        prompts = self.vault.list_prompts()
        self.assertEqual(len(prompts), 2)

    def test_save_and_get_template(self):
        t = Template(name="greet", content="Hello {{name}}")
        self.vault.save_template(t)
        retrieved = self.vault.get_template("greet")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.content, "Hello {{name}}")

    def test_config(self):
        self.vault.set_config("test_key", "test_value")
        self.assertEqual(self.vault.get_config("test_key"), "test_value")

    def test_logs(self):
        p = Prompt(name="test", content="Hello")
        self.vault.save_prompt(p)
        logs = self.vault.get_logs()
        self.assertTrue(len(logs) > 0)

    def test_destroy(self):
        self.assertTrue(self.vault.is_initialized)
        self.vault.destroy()
        self.assertFalse(self.vault.is_initialized)


if __name__ == "__main__":
    unittest.main()
