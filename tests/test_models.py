"""Tests for PromptForge models."""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from promptforge.models import Prompt, Template, PromptVersion, ScoreResult


class TestPromptVersion(unittest.TestCase):
    def test_content_hash(self):
        v = PromptVersion(version=1, content="Hello World")
        self.assertEqual(len(v.content_hash), 16)

    def test_time_str(self):
        v = PromptVersion(version=1, content="Test")
        self.assertIsNotNone(v.time_str)

    def test_to_dict(self):
        v = PromptVersion(version=1, content="Test", change_note="initial")
        d = v.to_dict()
        self.assertEqual(d["version"], 1)
        self.assertEqual(d["content"], "Test")
        self.assertEqual(d["change_note"], "initial")

    def test_from_dict(self):
        data = {"version": 2, "content": "Hello", "timestamp": 1000.0, "change_note": "update"}
        v = PromptVersion.from_dict(data)
        self.assertEqual(v.version, 2)
        self.assertEqual(v.content, "Hello")


class TestPrompt(unittest.TestCase):
    def test_create_prompt(self):
        p = Prompt(name="test", content="Hello {{name}}")
        self.assertEqual(p.name, "test")
        self.assertEqual(p.variables, ["name"])
        self.assertEqual(len(p.versions), 1)
        self.assertEqual(p.current_version, 1)

    def test_extract_variables(self):
        p = Prompt(content="Hello {{name}}, you are {{role}}")
        self.assertIn("name", p.variables)
        self.assertIn("role", p.variables)

    def test_add_version(self):
        p = Prompt(name="test", content="v1")
        p.add_version("v2", note="updated")
        self.assertEqual(len(p.versions), 2)
        self.assertEqual(p.content, "v2")
        self.assertEqual(p.current_version, 2)

    def test_rollback(self):
        p = Prompt(name="test", content="v1")
        p.add_version("v2")
        p.add_version("v3")
        self.assertTrue(p.rollback(1))
        self.assertEqual(p.content, "v1")

    def test_render(self):
        p = Prompt(content="Hello {{name}}, welcome to {{place}}")
        result = p.render({"name": "Alice", "place": "Wonderland"})
        self.assertEqual(result, "Hello Alice, welcome to Wonderland")

    def test_word_count(self):
        p = Prompt(content="Hello World Foo Bar")
        self.assertEqual(p.word_count, 4)

    def test_to_dict_from_dict(self):
        p = Prompt(name="test", content="Hello {{name}}", description="A test prompt")
        d = p.to_dict()
        p2 = Prompt.from_dict(d)
        self.assertEqual(p2.name, "test")
        self.assertEqual(p2.content, "Hello {{name}}")
        self.assertEqual(p2.variables, ["name"])


class TestTemplate(unittest.TestCase):
    def test_create_template(self):
        t = Template(name="greet", content="Hello {{name}}")
        self.assertEqual(t.variables, ["name"])

    def test_render(self):
        t = Template(name="tpl", content="Dear {{name}},\n\n{{message}}")
        result = t.render({"name": "Bob", "message": "Welcome!"})
        self.assertIn("Dear Bob", result)
        self.assertIn("Welcome!", result)

    def test_to_dict_from_dict(self):
        t = Template(name="tpl", content="Hello {{x}}")
        d = t.to_dict()
        t2 = Template.from_dict(d)
        self.assertEqual(t2.name, "tpl")
        self.assertEqual(t2.variables, ["x"])


class TestScoreResult(unittest.TestCase):
    def test_grades(self):
        r = ScoreResult(overall=95)
        self.assertEqual(r.grade, "A+")
        r = ScoreResult(overall=85)
        self.assertEqual(r.grade, "A")
        r = ScoreResult(overall=75)
        self.assertEqual(r.grade, "B")
        r = ScoreResult(overall=65)
        self.assertEqual(r.grade, "C")
        r = ScoreResult(overall=55)
        self.assertEqual(r.grade, "D")
        r = ScoreResult(overall=30)
        self.assertEqual(r.grade, "F")

    def test_to_dict(self):
        r = ScoreResult(overall=80, clarity=85, suggestions=["test"])
        d = r.to_dict()
        self.assertEqual(d["overall"], 80)
        self.assertEqual(d["grade"], "A")
        self.assertEqual(len(d["suggestions"]), 1)


if __name__ == "__main__":
    unittest.main()
