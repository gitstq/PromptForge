"""Tests for PromptForge exporter."""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from promptforge.exporter import ExportEngine, ImportEngine
from promptforge.models import Prompt


class TestExportEngine(unittest.TestCase):
    def setUp(self):
        self.engine = ExportEngine()
        self.prompt = Prompt(
            name="test-prompt",
            content="Hello {{name}}, you are a {{role}}.",
            description="A greeting prompt",
            category="general",
            tags=["greeting", "template"],
            system_prompt="You are a helpful assistant.",
        )

    def test_export_json(self):
        result = self.engine.export_prompt(self.prompt, "json")
        self.assertIn("test-prompt", result)
        self.assertIn("Hello", result)

    def test_export_markdown(self):
        result = self.engine.export_prompt(self.prompt, "markdown")
        self.assertIn("# test-prompt", result)
        self.assertIn("Hello", result)

    def test_export_yaml(self):
        result = self.engine.export_prompt(self.prompt, "yaml")
        self.assertIn("test-prompt", result)

    def test_export_toml(self):
        result = self.engine.export_prompt(self.prompt, "toml")
        self.assertIn("test-prompt", result)

    def test_export_env(self):
        result = self.engine.export_prompt(self.prompt, "env")
        self.assertIn("TEST_PROMPT_CONTENT", result)

    def test_export_with_meta(self):
        result = self.engine.export_prompt(self.prompt, "json", include_meta=True)
        self.assertIn("metadata", result)

    def test_export_all_json(self):
        prompts = {"p1": self.prompt, "p2": Prompt(name="p2", content="World")}
        result = self.engine.export_prompts(prompts, "json")
        self.assertIn("p1", result)
        self.assertIn("p2", result)


class TestImportEngine(unittest.TestCase):
    def setUp(self):
        self.engine = ImportEngine()

    def test_import_json_single(self):
        json_str = '{"name": "test", "content": "Hello World"}'
        results = self.engine.import_json(json_str)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "test")

    def test_import_json_collection(self):
        json_str = '{"p1": {"content": "Hello"}, "p2": {"content": "World"}}'
        results = self.engine.import_json(json_str)
        self.assertEqual(len(results), 2)

    def test_import_env(self):
        env_str = """# Prompt: test
TEST_CONTENT="Hello World"
TEST_DESC="A test prompt"
TEST_TAGS="greeting,test"
"""
        results = self.engine.import_env(env_str)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["content"], "Hello World")

    def test_import_markdown(self):
        md_str = """# My Prompt

> A test prompt

```
System: You are helpful.
```

```
Hello {{name}}
```"""
        results = self.engine.import_markdown(md_str)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "My Prompt")


if __name__ == "__main__":
    unittest.main()
