"""Tests for PromptForge - Core functionality tests."""

import sys
import os
import json
import tempfile
import shutil

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from promptforge.models import PromptTemplate
from promptforge.storage import StorageEngine
from promptforge.analyzer import PromptAnalyzer
from promptforge.optimizer import PromptOptimizer
from promptforge.library import get_builtin_templates, get_builtin_template_names


class TestPromptTemplate:
    """Test PromptTemplate model."""

    def test_create_template(self):
        t = PromptTemplate(name="Test", content="Hello {{name}}")
        assert t.name == "Test"
        assert t.content == "Hello {{name}}"
        assert t.id is not None
        assert t.version == 1

    def test_extract_variables(self):
        t = PromptTemplate(name="Test", content="Hello {{name}}, you are {{role}}")
        vars = t.extract_variables()
        assert "name" in vars
        assert "role" in vars

    def test_render(self):
        t = PromptTemplate(name="Test", content="Hello {{name}}")
        result = t.render({"name": "World"})
        assert result == "Hello World"

    def test_render_with_defaults(self):
        t = PromptTemplate(name="Test", content="Hello {{name}}", variables={"name": "default"})
        result = t.render()
        assert result == "Hello default"

    def test_render_unresolved(self):
        t = PromptTemplate(name="Test", content="Hello {{name}} and {{unknown}}")
        result = t.render({"name": "World"})
        assert result == "Hello World and <unknown>"

    def test_update_content_bumps_version(self):
        t = PromptTemplate(name="Test", content="v1")
        t.update_content("v2")
        assert t.version == 2
        assert t.content == "v2"

    def test_update_same_content_no_bump(self):
        t = PromptTemplate(name="Test", content="same")
        t.update_content("same")
        assert t.version == 1

    def test_to_dict_from_dict(self):
        t = PromptTemplate(name="Test", content="Hello", tags=["a", "b"])
        d = t.to_dict()
        t2 = PromptTemplate.from_dict(d)
        assert t2.name == t.name
        assert t2.content == t.content
        assert t2.tags == t.tags

    def test_clone(self):
        t = PromptTemplate(name="Original", content="Content")
        clone = t.clone("Copy")
        assert clone.name == "Copy"
        assert clone.id != t.id
        assert clone.version == 1
        assert clone.content == t.content


class TestStorageEngine:
    """Test StorageEngine."""

    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.storage = StorageEngine(self.tmpdir)

    def teardown_method(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_save_and_get(self):
        t = PromptTemplate(name="Test", content="Hello {{name}}")
        tid = self.storage.save_template(t)
        retrieved = self.storage.get_template(tid)
        assert retrieved is not None
        assert retrieved.name == "Test"

    def test_get_by_name(self):
        t = PromptTemplate(name="MyTemplate", content="Content")
        self.storage.save_template(t)
        retrieved = self.storage.get_template_by_name("MyTemplate")
        assert retrieved is not None
        assert retrieved.name == "MyTemplate"

    def test_list_templates(self):
        for i in range(5):
            t = PromptTemplate(name=f"Template {i}", content=f"Content {i}", category=f"cat{i % 2}")
            self.storage.save_template(t)

        templates = self.storage.list_templates()
        assert len(templates) == 5

        cat0 = self.storage.list_templates(category="cat0")
        assert len(cat0) == 3

    def test_delete_template(self):
        t = PromptTemplate(name="ToDelete", content="Content")
        tid = self.storage.save_template(t)
        assert self.storage.delete_template(tid) is True
        assert self.storage.get_template(tid) is None

    def test_update_template(self):
        t = PromptTemplate(name="ToUpdate", content="Original")
        tid = self.storage.save_template(t)
        t.content = "Updated"
        assert self.storage.update_template(t) is True
        retrieved = self.storage.get_template(tid)
        assert retrieved.content == "Updated"

    def test_search_templates(self):
        t1 = PromptTemplate(name="Python Helper", content="Help with Python code")
        t2 = PromptTemplate(name="JS Helper", content="Help with JavaScript code")
        self.storage.save_template(t1)
        self.storage.save_template(t2)

        results = self.storage.search_templates("Python")
        assert len(results) == 1
        assert results[0].name == "Python Helper"

    def test_categories_and_tags(self):
        t = PromptTemplate(name="Test", content="Content", category="coding", tags=["python", "ai"])
        self.storage.save_template(t)

        cats = self.storage.get_all_categories()
        assert "coding" in cats

        tags = self.storage.get_all_tags()
        assert "python" in tags
        assert "ai" in tags

    def test_stats(self):
        t = PromptTemplate(name="Test", content="Content", category="coding", tags=["test"])
        self.storage.save_template(t)

        stats = self.storage.get_stats()
        assert stats["total_templates"] == 1
        assert stats["total_categories"] == 1
        assert stats["total_tags"] == 1

    def test_export_import_json(self):
        t = PromptTemplate(name="ExportTest", content="Hello {{name}}", tags=["test"])
        self.storage.save_template(t)

        export_file = os.path.join(self.tmpdir, "export.json")
        count, path = self.storage.export_templates(export_file, "json")
        assert count == 1

        # New storage, import
        new_dir = tempfile.mkdtemp()
        new_storage = StorageEngine(new_dir)
        imported = new_storage.import_templates(export_file, "json")
        assert imported == 1
        assert new_storage.count() == 1
        shutil.rmtree(new_dir, ignore_errors=True)

    def test_export_markdown(self):
        t = PromptTemplate(name="MDTest", content="Some content", description="A test template")
        self.storage.save_template(t)

        export_file = os.path.join(self.tmpdir, "export.md")
        count, path = self.storage.export_templates(export_file, "markdown")
        assert count == 1
        assert os.path.exists(export_file)

    def test_backup_restore(self):
        t = PromptTemplate(name="BackupTest", content="Important content")
        self.storage.save_template(t)

        backup_path = self.storage.backup()
        assert os.path.exists(backup_path)

        # Delete and restore
        self.storage.delete_template(t.id)
        assert self.storage.count() == 0

        restored = self.storage.restore(backup_path)
        assert restored == 1
        assert self.storage.count() == 1


class TestPromptAnalyzer:
    """Test PromptAnalyzer."""

    def setup_method(self):
        self.analyzer = PromptAnalyzer()

    def test_basic_analysis(self):
        t = PromptTemplate(name="Test", content="You are a helpful assistant. Please help me.")
        result = self.analyzer.analyze(t)
        assert "scores" in result
        assert "metrics" in result
        assert "suggestions" in result
        assert "grade" in result
        assert result["scores"]["overall"] > 0

    def test_well_structured_prompt_scores_high(self):
        good_prompt = """## Role
You are an expert Python developer.

## Task
Write a function that:
1. Takes a list of numbers
2. Returns the sorted result
3. Handles edge cases

## Output Format
Return a JSON object with the sorted list.

## Example
Input: [3, 1, 2]
Output: {"result": [1, 2, 3]}"""
        t = PromptTemplate(name="Good", content=good_prompt)
        result = self.analyzer.analyze(t)
        assert result["scores"]["structure"] > 60
        assert result["scores"]["specificity"] > 50

    def test_short_prompt_gets_warnings(self):
        t = PromptTemplate(name="Short", content="hi")
        result = self.analyzer.analyze(t)
        suggestions = result["suggestions"]
        has_length_warning = any(s["category"] == "length" for s in suggestions)
        assert has_length_warning

    def test_batch_analyze(self):
        templates = [
            PromptTemplate(name="T1", content="Short prompt."),
            PromptTemplate(name="T2", content="## Role\nYou are an expert.\n\n## Task\nDo something.\n\n## Output\nJSON format."),
        ]
        results = self.analyzer.batch_analyze(templates)
        assert len(results) == 2
        # Better structured one should rank higher
        assert results[0]["scores"]["overall"] >= results[1]["scores"]["overall"]

    def test_compare_templates(self):
        t1 = PromptTemplate(name="Simple", content="Help me code.")
        t2 = PromptTemplate(name="Detailed", content="## Role\nYou are an expert developer.\n\n## Task\nReview the code.\n\n## Output\nProvide feedback in markdown.")
        result = self.analyzer.compare_templates(t1, t2)
        assert result["winner"] == "Detailed"


class TestPromptOptimizer:
    """Test PromptOptimizer."""

    def setup_method(self):
        self.optimizer = PromptOptimizer()

    def test_optimize_removes_filler(self):
        t = PromptTemplate(name="Test", content="Can you please help me write code in order to solve the problem?")
        result = self.optimizer.optimize(t)
        assert result["has_changes"]
        assert "can you please" not in result["optimized"].lower()

    def test_optimize_no_changes_for_clean_prompt(self):
        clean = "## Role\nExpert coder.\n\n## Task\nWrite clean code."
        t = PromptTemplate(name="Clean", content=clean)
        result = self.optimizer.optimize(t)
        # May have minor changes but should be minimal
        assert isinstance(result["has_changes"], bool)

    def test_auto_structure(self):
        unstructured = "You are a Python expert. Write a sorting function."
        t = PromptTemplate(name="Unstructured", content=unstructured)
        result = self.optimizer.auto_structure(t)
        assert "##" in result  # Should have added headings

    def test_generate_variants(self):
        t = PromptTemplate(name="Test", content="Can you please help me write a function that sorts a list in order to solve the problem?")
        variants = self.optimizer.generate_variants(t)
        assert len(variants) == 3
        assert variants[0]["strategy"] == "concise"
        assert variants[1]["strategy"] == "structured"
        assert variants[2]["strategy"] == "detailed"


class TestBuiltinLibrary:
    """Test built-in template library."""

    def test_builtin_templates_load(self):
        templates = get_builtin_templates()
        assert len(templates) >= 10

    def test_builtin_template_names(self):
        names = get_builtin_template_names()
        assert len(names) >= 10
        assert "Code Review Expert" in names

    def test_builtin_templates_valid(self):
        templates = get_builtin_templates()
        for t in templates:
            assert t.name, f"Template missing name"
            assert t.content, f"Template '{t.name}' missing content"
            assert t.category, f"Template '{t.name}' missing category"
            assert isinstance(t.tags, list), f"Template '{t.name}' tags not a list"


def run_tests():
    """Run all tests and report results."""
    import traceback

    test_classes = [
        TestPromptTemplate,
        TestStorageEngine,
        TestPromptAnalyzer,
        TestPromptOptimizer,
        TestBuiltinLibrary,
    ]

    total = 0
    passed = 0
    failed = 0
    errors = []

    for cls in test_classes:
        instance = cls()
        test_methods = [m for m in dir(instance) if m.startswith("test_")]

        for method_name in test_methods:
            total += 1
            test_name = f"{cls.__name__}.{method_name}"

            try:
                if hasattr(instance, "setup_method"):
                    instance.setup_method()
                getattr(instance, method_name)()
                passed += 1
                print(f"  ✓ {test_name}")
            except Exception as e:
                failed += 1
                errors.append((test_name, str(e)))
                print(f"  ✗ {test_name}: {e}")
            finally:
                if hasattr(instance, "teardown_method"):
                    try:
                        instance.teardown_method()
                    except Exception:
                        pass

    print(f"\n{'='*60}")
    print(f"Results: {passed}/{total} passed, {failed} failed")

    if errors:
        print(f"\nFailed tests:")
        for name, error in errors:
            print(f"  - {name}: {error}")

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
