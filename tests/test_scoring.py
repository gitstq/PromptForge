"""Tests for PromptForge scoring engine."""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from promptforge.scoring import ScoringEngine, compare_prompts


class TestScoringEngine(unittest.TestCase):
    def setUp(self):
        self.engine = ScoringEngine()

    def test_basic_scoring(self):
        result = self.engine.score("Hello, how are you?")
        self.assertGreater(result.overall, 0)
        self.assertLessEqual(result.overall, 100)

    def test_well_structured_prompt(self):
        prompt = """You are an expert Python developer.

Please write a function that:
1. Takes a list of integers as input
2. Returns the sum of all even numbers
3. Handles empty lists gracefully

Output format: Python code block with type hints."""
        result = self.engine.score(prompt)
        self.assertGreater(result.overall, 50)
        self.assertGreater(result.structure, 50)

    def test_vague_prompt_low_score(self):
        prompt = "do something with that thing"
        result = self.engine.score(prompt)
        self.assertLess(result.overall, 60)

    def test_role_definition_boosts_context(self):
        prompt_without = "Write a marketing email"
        prompt_with = "You are a senior marketing strategist at a tech startup. Write a marketing email for a new AI product launch targeting enterprise clients."
        r1 = self.engine.score(prompt_without)
        r2 = self.engine.score(prompt_with)
        self.assertGreater(r2.context_richness, r1.context_richness)

    def test_specificity_with_numbers(self):
        prompt_simple = "Write an article about AI"
        prompt_specific = "Write a 1500-word article about the top 5 AI trends in 2026, focusing on enterprise adoption, with examples from Fortune 500 companies."
        r1 = self.engine.score(prompt_simple)
        r2 = self.engine.score(prompt_specific)
        self.assertGreater(r2.specificity, r1.specificity)

    def test_actionability_with_verb(self):
        prompt_passive = "An email about the meeting"
        prompt_active = "Write a professional email to schedule a Q3 planning meeting with the engineering team, including 3 proposed time slots."
        r1 = self.engine.score(prompt_passive)
        r2 = self.engine.score(prompt_active)
        self.assertGreater(r2.actionability, r1.actionability)

    def test_suggestions_generated(self):
        result = self.engine.score("hi")
        self.assertTrue(len(result.suggestions) > 0)

    def test_strengths_identified(self):
        prompt = """You are an expert software architect.

Step 1: Analyze the requirements
Step 2: Design the system architecture
Step 3: Create implementation plan

Output: Markdown document with diagrams."""
        result = self.engine.score(prompt)
        self.assertTrue(len(result.strengths) > 0)

    def test_system_prompt_included(self):
        prompt = "Summarize the following text"
        result_no_system = self.engine.score(prompt)
        result_with_system = self.engine.score(prompt, system_prompt="You are a helpful assistant that provides concise summaries.")
        self.assertGreaterEqual(result_with_system.context_richness, result_no_system.context_richness)

    def test_compare_prompts(self):
        prompts = [
            "do something",
            "Write a detailed analysis of the top 3 programming languages for web development in 2026, considering performance, ecosystem, and community support.",
        ]
        results = compare_prompts(prompts)
        self.assertEqual(len(results), 2)
        self.assertGreater(results[0][2].overall, results[1][2].overall)


if __name__ == "__main__":
    unittest.main()
