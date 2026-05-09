"""
Prompt analysis engine - Quality scoring, optimization suggestions, and metrics.
"""

import re
import math
from typing import Dict, List, Tuple, Optional
from .models import PromptTemplate


class PromptAnalyzer:
    """Analyzes prompt templates for quality, clarity, and effectiveness."""

    # Structural patterns that indicate good prompts
    GOOD_PATTERNS = [
        (r"#{1,3}\s+", "markdown_heading", 5),
        (r"\d+\.\s+", "numbered_list", 4),
        (r"[-*]\s+", "bullet_list", 3),
        (r"```", "code_block", 5),
        (r"\b(example|for instance|such as|e\.g\.)\b", "has_examples", 8),
        (r"\b(step|first|then|next|finally)\b", "has_steps", 5),
        (r"\b(must|should|always|never|ensure|make sure)\b", "has_constraints", 4),
        (r"\b(output|result|return|format|structure)\b", "specifies_output", 6),
        (r"\b(role|you are|act as|as a)\b", "has_role", 7),
        (r"\b(context|background|given)\b", "has_context", 5),
        (r"\{\{\w+\}\}", "has_variables", 3),
        (r"[.!?]\s*\n", "proper_sentences", 2),
        (r"\n{2,}", "paragraph_spacing", 1),
    ]

    # Anti-patterns that reduce quality
    BAD_PATTERNS = [
        (r"\b(hi|hello|hey)\b", "greeting", -3),
        (r"\b(can you|could you|please)\b", "overly_polite", -2),
        (r"\.{3,}", "trailing_dots", -2),
        (r"^[A-Z\s]{1,20}$", "all_caps_short", -3),
        (r"(.)\1{4,}", "repeated_chars", -3),
        (r"\b(do (it|this|that|the thing))\b", "vague_instruction", -5),
        (r"\b(stuff|things|whatever)\b", "vague_language", -4),
    ]

    def analyze(self, template: PromptTemplate) -> Dict:
        """Perform comprehensive analysis of a prompt template."""
        content = template.content

        # Basic metrics
        char_count = len(content)
        word_count = len(content.split())
        sentence_count = len(re.findall(r'[.!?]+', content)) or 1
        line_count = len(content.splitlines())
        paragraph_count = len([p for p in content.split('\n\n') if p.strip()])

        # Variable analysis
        variables = template.extract_variables()
        variable_count = len(variables)

        # Quality scoring
        quality_score = self._calculate_quality_score(content)
        clarity_score = self._calculate_clarity_score(content, word_count, sentence_count)
        structure_score = self._calculate_structure_score(content)
        specificity_score = self._calculate_specificity_score(content)

        # Overall score (weighted average)
        overall_score = (
            quality_score * 0.30 +
            clarity_score * 0.25 +
            structure_score * 0.25 +
            specificity_score * 0.20
        )

        # Optimization suggestions
        suggestions = self._generate_suggestions(
            content, word_count, sentence_count, variables,
            quality_score, clarity_score, structure_score, specificity_score
        )

        return {
            "template_id": template.id,
            "template_name": template.name,
            "metrics": {
                "char_count": char_count,
                "word_count": word_count,
                "sentence_count": sentence_count,
                "line_count": line_count,
                "paragraph_count": paragraph_count,
                "variable_count": variable_count,
                "variables": variables,
                "avg_words_per_sentence": round(word_count / sentence_count, 1),
                "reading_time_minutes": max(1, round(word_count / 200)),
            },
            "scores": {
                "overall": round(overall_score, 1),
                "quality": round(quality_score, 1),
                "clarity": round(clarity_score, 1),
                "structure": round(structure_score, 1),
                "specificity": round(specificity_score, 1),
            },
            "grade": self._score_to_grade(overall_score),
            "suggestions": suggestions,
        }

    def _calculate_quality_score(self, content: str) -> float:
        """Calculate quality score based on pattern matching."""
        score = 50.0  # Base score

        for pattern, name, weight in self.GOOD_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            score += min(len(matches) * weight, weight * 3)  # Cap bonus per pattern

        for pattern, name, weight in self.BAD_PATTERNS:
            matches = re.findall(pattern, content, re.IGNORECASE)
            score += len(matches) * weight

        # Length bonus (optimal range: 50-500 words)
        word_count = len(content.split())
        if 50 <= word_count <= 500:
            score += 10
        elif 20 <= word_count < 50:
            score += 5
        elif word_count > 500:
            score -= 5

        return max(0, min(100, score))

    def _calculate_clarity_score(self, content: str, word_count: int, sentence_count: int) -> float:
        """Calculate clarity score based on readability metrics."""
        score = 50.0

        # Average sentence length (optimal: 10-25 words)
        avg_sentence_len = word_count / max(sentence_count, 1)
        if 10 <= avg_sentence_len <= 25:
            score += 20
        elif 5 <= avg_sentence_len < 10:
            score += 10
        elif 25 < avg_sentence_len <= 35:
            score += 5
        elif avg_sentence_len > 35:
            score -= 10

        # Paragraph structure
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        if len(paragraphs) >= 2:
            score += 10
        if len(paragraphs) >= 4:
            score += 5

        # No very long lines (readability)
        long_lines = sum(1 for line in content.split('\n') if len(line) > 120)
        if long_lines == 0:
            score += 10
        elif long_lines <= 3:
            score += 5
        else:
            score -= 5

        # Consistent formatting
        if content.strip().startswith('#') or content.strip()[0].isupper():
            score += 5

        return max(0, min(100, score))

    def _calculate_structure_score(self, content: str) -> float:
        """Calculate structure score based on formatting elements."""
        score = 30.0

        has_heading = bool(re.search(r"#{1,3}\s+", content))
        has_lists = bool(re.search(r"(\d+\.\s+|[-*]\s+)", content))
        has_code = bool(re.search(r"```", content))
        has_sections = len(re.findall(r"#{1,3}\s+", content)) >= 2

        if has_heading:
            score += 15
        if has_lists:
            score += 15
        if has_code:
            score += 10
        if has_sections:
            score += 15
        if has_heading and has_lists:
            score += 10  # Bonus for combined structure
        if has_heading and has_lists and has_code:
            score += 5  # Triple combo bonus

        # Logical flow detection
        lines = content.strip().split('\n')
        non_empty = [l for l in lines if l.strip()]
        if len(non_empty) >= 3:
            score += 5

        return max(0, min(100, score))

    def _calculate_specificity_score(self, content: str) -> float:
        """Calculate specificity score based on concrete details."""
        score = 40.0

        # Has role definition
        if re.search(r"\b(you are|act as|as a|role)\b", content, re.IGNORECASE):
            score += 15

        # Has output format specification
        if re.search(r"\b(format|output|return|structure|json|xml|markdown|list)\b", content, re.IGNORECASE):
            score += 15

        # Has constraints/rules
        if re.search(r"\b(must|should|always|never|don't|only|limit|constraint|rule)\b", content, re.IGNORECASE):
            score += 10

        # Has examples
        if re.search(r"\b(example|for instance|such as|e\.g\.|like|sample)\b", content, re.IGNORECASE):
            score += 10

        # Has domain-specific terms (heuristic: capitalized terms, technical words)
        tech_terms = re.findall(r"\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b", content)
        if tech_terms:
            score += min(len(tech_terms) * 2, 10)

        return max(0, min(100, score))

    def _generate_suggestions(
        self, content: str, word_count: int, sentence_count: int,
        variables: List[str], quality: float, clarity: float,
        structure: float, specificity: float
    ) -> List[Dict]:
        """Generate actionable optimization suggestions."""
        suggestions = []

        # Length suggestions
        if word_count < 20:
            suggestions.append({
                "type": "warning",
                "category": "length",
                "message": "Prompt is too short. Aim for at least 50 words for better results.",
                "impact": "high",
            })
        elif word_count > 1000:
            suggestions.append({
                "type": "warning",
                "category": "length",
                "message": "Prompt is very long. Consider breaking it into smaller, focused sections.",
                "impact": "medium",
            })

        # Structure suggestions
        if not re.search(r"#{1,3}\s+", content):
            suggestions.append({
                "type": "improvement",
                "category": "structure",
                "message": "Add markdown headings (# ## ###) to organize the prompt into clear sections.",
                "impact": "high",
            })

        if not re.search(r"(\d+\.\s+|[-*]\s+)", content):
            suggestions.append({
                "type": "improvement",
                "category": "structure",
                "message": "Use numbered lists or bullet points to break down complex instructions.",
                "impact": "medium",
            })

        # Role suggestion
        if not re.search(r"\b(you are|act as|as a|role)\b", content, re.IGNORECASE):
            suggestions.append({
                "type": "improvement",
                "category": "role",
                "message": "Define a clear role (e.g., 'You are an expert...') to set context.",
                "impact": "high",
            })

        # Output format suggestion
        if not re.search(r"\b(format|output|return|structure)\b", content, re.IGNORECASE):
            suggestions.append({
                "type": "improvement",
                "category": "output",
                "message": "Specify the expected output format (JSON, markdown, list, etc.).",
                "impact": "high",
            })

        # Examples suggestion
        if not re.search(r"\b(example|for instance|such as|e\.g\.)\b", content, re.IGNORECASE):
            suggestions.append({
                "type": "improvement",
                "category": "examples",
                "message": "Include examples to demonstrate the expected input/output pattern.",
                "impact": "medium",
            })

        # Constraints suggestion
        if not re.search(r"\b(must|should|never|don't|limit|constraint)\b", content, re.IGNORECASE):
            suggestions.append({
                "type": "tip",
                "category": "constraints",
                "message": "Add constraints or rules to guide the AI's behavior more precisely.",
                "impact": "medium",
            })

        # Variables suggestion
        if not variables and "{{" in content:
            suggestions.append({
                "type": "fix",
                "category": "variables",
                "message": "Malformed variable syntax detected. Use {{variable_name}} format.",
                "impact": "low",
            })

        # Clarity suggestions
        avg_sentence = word_count / max(sentence_count, 1)
        if avg_sentence > 30:
            suggestions.append({
                "type": "improvement",
                "category": "clarity",
                "message": "Sentences are too long on average. Break them into shorter ones (10-20 words).",
                "impact": "medium",
            })

        # Score-based suggestions
        if quality < 40:
            suggestions.append({
                "type": "warning",
                "category": "quality",
                "message": "Overall quality is low. Consider rewriting with clearer instructions and structure.",
                "impact": "high",
            })

        if specificity < 40:
            suggestions.append({
                "type": "improvement",
                "category": "specificity",
                "message": "Prompt lacks specificity. Add more concrete details, domain context, and examples.",
                "impact": "high",
            })

        # Positive feedback
        if quality >= 70 and clarity >= 70:
            suggestions.append({
                "type": "positive",
                "category": "overall",
                "message": "Great prompt! Well-structured and clear. Consider adding more examples for even better results.",
                "impact": "low",
            })

        return suggestions

    def _score_to_grade(self, score: float) -> str:
        """Convert numeric score to letter grade."""
        if score >= 90:
            return "A+"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 60:
            return "C"
        elif score >= 50:
            return "D"
        else:
            return "F"

    def compare_templates(self, template_a: PromptTemplate, template_b: PromptTemplate) -> Dict:
        """Compare two templates side by side."""
        analysis_a = self.analyze(template_a)
        analysis_b = self.analyze(template_b)

        return {
            "template_a": {
                "name": template_a.name,
                "scores": analysis_a["scores"],
                "grade": analysis_a["grade"],
            },
            "template_b": {
                "name": template_b.name,
                "scores": analysis_b["scores"],
                "grade": analysis_b["grade"],
            },
            "winner": template_a.name if analysis_a["scores"]["overall"] > analysis_b["scores"]["overall"] else template_b.name,
            "score_difference": round(abs(analysis_a["scores"]["overall"] - analysis_b["scores"]["overall"]), 1),
        }

    def batch_analyze(self, templates: List[PromptTemplate]) -> List[Dict]:
        """Analyze multiple templates and return ranked results."""
        results = []
        for template in templates:
            analysis = self.analyze(template)
            results.append(analysis)

        results.sort(key=lambda x: x["scores"]["overall"], reverse=True)
        return results
