"""
Prompt Quality Scoring Engine - Analyzes prompt quality across multiple dimensions.
Zero external dependencies - Pure rule-based analysis.
"""

import re
import math
from typing import List, Optional, Tuple

from .models import ScoreResult


class ScoringEngine:
    """Analyzes prompt quality using rule-based heuristics."""

    # Common vague words that reduce specificity
    VAGUE_WORDS = {
        "thing", "stuff", "something", "somehow", "maybe", "perhaps",
        "kind of", "sort of", "a bit", "somewhat", "probably", "basically",
        "actually", "literally", "just", "really", "very", "quite",
        "pretty", "rather", "fairly", "somewhat", "slightly",
    }

    # Good structural indicators
    STRUCTURE_INDICATORS = {
        "step": 3, "steps": 3, "first": 2, "second": 2, "third": 2,
        "finally": 2, "example": 3, "for example": 3, "such as": 2,
        "note": 1, "important": 2, "must": 2, "should": 1, "ensure": 2,
        "follow": 2, "guidelines": 2, "rules": 2, "format": 2,
        "output": 2, "input": 2, "requirement": 2, "constraint": 2,
        "instruction": 2, "instruction": 2, "please": 1, "make sure": 2,
        "do not": 2, "don't": 1, "never": 2, "always": 2, "avoid": 2,
        "include": 1, "exclude": 1, "specifically": 2, "in particular": 2,
        "numbered": 2, "bullet": 2, "list": 1, "section": 2,
    }

    # Action verbs that improve actionability
    ACTION_VERBS = {
        "write", "create", "generate", "analyze", "explain", "describe",
        "summarize", "translate", "convert", "format", "extract",
        "classify", "compare", "evaluate", "identify", "list",
        "provide", "give", "show", "demonstrate", "illustrate",
        "calculate", "compute", "solve", "find", "search", "filter",
        "transform", "rewrite", "edit", "review", "check", "validate",
        "optimize", "improve", "refine", "simplify", "expand",
        "compress", "organize", "sort", "group", "categorize",
        "design", "plan", "outline", "draft", "build", "implement",
        "debug", "fix", "test", "verify", "document", "annotate",
    }

    # Context indicators
    CONTEXT_INDICATORS = {
        "context": 3, "background": 2, "scenario": 2, "situation": 2,
        "role": 3, "persona": 3, "you are": 3, "act as": 3,
        "imagine": 2, "assume": 2, "given": 2, "consider": 2,
        "audience": 2, "target": 2, "purpose": 2, "goal": 2,
        "objective": 2, "tone": 2, "style": 2, "language": 2,
        "format": 2, "length": 2, "detail level": 2,
        "domain": 2, "field": 1, "industry": 1,
    }

    def score(self, prompt: str, system_prompt: Optional[str] = None) -> ScoreResult:
        """Score a prompt across multiple dimensions."""
        combined = prompt
        if system_prompt:
            combined = f"{system_prompt}\n\n{prompt}"

        clarity = self._score_clarity(combined)
        specificity = self._score_specificity(combined)
        structure = self._score_structure(combined)
        actionability = self._score_actionability(combined)
        context_richness = self._score_context(combined)

        # Weighted overall score
        overall = (
            clarity * 0.25 +
            specificity * 0.25 +
            structure * 0.20 +
            actionability * 0.15 +
            context_richness * 0.15
        )
        overall = round(min(100, overall), 1)

        result = ScoreResult(
            overall=overall,
            clarity=round(clarity, 1),
            specificity=round(specificity, 1),
            structure=round(structure, 1),
            actionability=round(actionability, 1),
            context_richness=round(context_richness, 1),
        )
        result.suggestions = self._generate_suggestions(result, combined)
        result.strengths = self._identify_strengths(result)
        return result

    def _score_clarity(self, text: str) -> float:
        """Score how clear and unambiguous the prompt is."""
        score = 50.0  # Base score

        # Length appropriateness (too short or too long reduces clarity)
        words = text.split()
        word_count = len(words)
        if 20 <= word_count <= 500:
            score += 15
        elif 10 <= word_count <= 1000:
            score += 8
        elif word_count < 10:
            score -= 10
        else:
            score -= 5

        # Sentence length (shorter sentences are clearer)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if sentences:
            avg_sentence_len = sum(len(s.split()) for s in sentences) / len(sentences)
            if 5 <= avg_sentence_len <= 25:
                score += 10
            elif avg_sentence_len <= 35:
                score += 5
            else:
                score -= 5

        # Penalize vague words
        text_lower = text.lower()
        vague_count = sum(1 for w in self.VAGUE_WORDS if w in text_lower)
        score -= vague_count * 3

        # Reward clear separators (newlines, numbered lists)
        if re.search(r'\n\s*\d+[.)]', text):
            score += 8
        if re.search(r'\n\s*[-•*]', text):
            score += 5

        # Reward explicit instructions
        if re.search(r'(please|make sure|ensure|must|should|need to)', text_lower):
            score += 5

        # Penalize excessive punctuation
        if text.count('!') > 3:
            score -= 5
        if text.count('?') > 5:
            score -= 3

        return max(0, min(100, score))

    def _score_specificity(self, text: str) -> float:
        """Score how specific and detailed the prompt is."""
        score = 40.0  # Base score

        words = text.split()
        word_count = len(words)

        # More words generally means more specific (up to a point)
        if word_count >= 50:
            score += 15
        elif word_count >= 30:
            score += 10
        elif word_count >= 15:
            score += 5

        # Specific numbers, dates, names
        specific_patterns = [
            r'\d+',           # Numbers
            r'\b\d{4}\b',     # Years
            r'[A-Z][a-z]+',   # Proper nouns
            r'"[^"]+"',       # Quoted strings
            r"'[^']+'",       # Single-quoted strings
            r'`[^`]+`',       # Backtick-quoted strings
        ]
        pattern_count = sum(len(re.findall(p, text)) for p in specific_patterns)
        score += min(20, pattern_count * 2)

        # Examples and samples
        if re.search(r'(example|sample|instance|case|e\.g\.|for instance)', text.lower()):
            score += 10

        # Output format specification
        if re.search(r'(format|output|json|xml|markdown|csv|html|table|list)', text.lower()):
            score += 8

        # Constraints and requirements
        if re.search(r'(constraint|requirement|limit|maximum|minimum|at least|at most|no more than)', text.lower()):
            score += 8

        # Domain-specific terminology (longer words tend to be more specific)
        long_words = [w for w in words if len(w) > 8]
        score += min(10, len(long_words) * 1.5)

        return max(0, min(100, score))

    def _score_structure(self, text: str) -> float:
        """Score how well-structured the prompt is."""
        score = 30.0  # Base score

        # Paragraph separation
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        if len(paragraphs) >= 3:
            score += 15
        elif len(paragraphs) >= 2:
            score += 10
        elif len(paragraphs) == 1 and len(text) > 200:
            score -= 5

        # Numbered steps
        numbered = re.findall(r'(?:^|\n)\s*\d+[.)]\s+', text)
        if len(numbered) >= 3:
            score += 15
        elif len(numbered) >= 1:
            score += 8

        # Bullet points
        bullets = re.findall(r'(?:^|\n)\s*[-•*]\s+', text)
        if len(bullets) >= 3:
            score += 12
        elif len(bullets) >= 1:
            score += 6

        # Headers / sections (markdown-style)
        headers = re.findall(r'(?:^|\n)#{1,6}\s+', text)
        if len(headers) >= 2:
            score += 12
        elif len(headers) == 1:
            score += 5

        # Structural keywords
        text_lower = text.lower()
        structure_score = sum(
            weight for word, weight in self.STRUCTURE_INDICATORS.items()
            if word in text_lower
        )
        score += min(15, structure_score)

        # Consistent formatting
        if re.search(r'[:：]\s*\n', text):  # Colon followed by newline (definition list)
            score += 5

        return max(0, min(100, score))

    def _score_actionability(self, text: str) -> float:
        """Score how actionable the prompt is (clear task definition)."""
        score = 35.0  # Base score

        text_lower = text.lower()

        # Action verbs at the beginning
        first_words = text_lower.split()[:5]
        action_start = any(w in self.ACTION_VERBS for w in first_words)
        if action_start:
            score += 15

        # Imperative mood (starts with verb)
        if first_words and first_words[0] in self.ACTION_VERBS:
            score += 10

        # Any action verbs present
        action_count = sum(1 for v in self.ACTION_VERBS if v in text_lower)
        score += min(15, action_count * 2)

        # Clear output expectation
        output_indicators = [
            r'(return|output|produce|generate|create|provide|give me)',
            r'(in the form of|as a|formatted as)',
            r'(result|response|answer|output)',
        ]
        output_count = sum(len(re.findall(p, text_lower)) for p in output_indicators)
        score += min(15, output_count * 5)

        # Negative instructions (what NOT to do)
        if re.search(r"(don't|do not|never|avoid|skip|without|no need)", text_lower):
            score += 8

        # Quality criteria
        if re.search(r'(quality|accurate|correct|precise|complete|thorough|detailed)', text_lower):
            score += 7

        return max(0, min(100, score))

    def _score_context(self, text: str) -> float:
        """Score how much context is provided."""
        score = 30.0  # Base score

        text_lower = text.lower()

        # Role/persona definition
        role_patterns = [
            r"(you are|act as|role|persona|character)",
            r"(as a|as an|pretend you|imagine you)",
        ]
        role_count = sum(len(re.findall(p, text_lower)) for p in role_patterns)
        score += min(15, role_count * 8)

        # Context indicators
        context_score = sum(
            weight for word, weight in self.CONTEXT_INDICATORS.items()
            if word in text_lower
        )
        score += min(20, context_score)

        # Background information (longer descriptive sections)
        sentences = re.split(r'[.!?]+', text)
        descriptive = [s for s in sentences if len(s.split()) > 15]
        score += min(10, len(descriptive) * 3)

        # Target audience definition
        if re.search(r'(audience|reader|user|beginner|expert|professional|student)', text_lower):
            score += 8

        # Domain context
        domain_words = [
            "python", "javascript", "java", "react", "api", "database",
            "machine learning", "ai", "web", "mobile", "cloud", "security",
            "marketing", "finance", "medical", "legal", "education",
        ]
        domain_count = sum(1 for w in domain_words if w in text_lower)
        score += min(10, domain_count * 3)

        # Examples provided
        if re.search(r'(for example|e\.g\.|such as|like this|example:)', text_lower):
            score += 8

        return max(0, min(100, score))

    def _generate_suggestions(self, result: ScoreResult, text: str) -> List[str]:
        """Generate improvement suggestions based on scores."""
        suggestions = []

        if result.clarity < 60:
            suggestions.append("💡 Add more structure with numbered steps or bullet points to improve clarity")
        if result.clarity < 70:
            words = text.split()
            if len(words) < 20:
                suggestions.append("💡 Expand your prompt with more detail - it's currently too brief")
            text_lower = text.lower()
            vague_found = [w for w in self.VAGUE_WORDS if w in text_lower]
            if vague_found:
                suggestions.append(f"💡 Replace vague words ({', '.join(vague_found[:3])}) with specific terms")

        if result.specificity < 60:
            suggestions.append("💡 Include concrete examples, numbers, or specific constraints")
        if result.specificity < 70:
            suggestions.append("💡 Specify the expected output format (JSON, Markdown, table, etc.)")

        if result.structure < 60:
            suggestions.append("💡 Organize your prompt with clear sections using headers or numbered steps")
        if result.structure < 70:
            if '\n\n' not in text:
                suggestions.append("💡 Break your prompt into paragraphs for better readability")

        if result.actionability < 60:
            suggestions.append("💡 Start with a clear action verb (write, analyze, create, explain, etc.)")
        if result.actionability < 70:
            suggestions.append("💡 Clearly define what the expected output should look like")

        if result.context_richness < 50:
            suggestions.append("💡 Add role/context definition (e.g., 'You are an expert in...')")
        if result.context_richness < 65:
            suggestions.append("💡 Specify the target audience and domain context")

        if not suggestions:
            suggestions.append("✅ Your prompt is well-crafted! Consider adding examples for even better results.")

        return suggestions

    def _identify_strengths(self, result: ScoreResult) -> List[str]:
        """Identify what the prompt does well."""
        strengths = []
        if result.clarity >= 75:
            strengths.append("✨ Clear and well-articulated instructions")
        if result.specificity >= 75:
            strengths.append("✨ Highly specific with concrete details")
        if result.structure >= 75:
            strengths.append("✨ Excellent organizational structure")
        if result.actionability >= 75:
            strengths.append("✨ Strong action-oriented task definition")
        if result.context_richness >= 75:
            strengths.append("✨ Rich context and role definition")
        if not strengths:
            strengths.append("✨ Prompt covers the basic requirements")
        return strengths


def compare_prompts(prompts: List[str], metric: str = "overall") -> List[Tuple[int, str, ScoreResult]]:
    """Compare multiple prompts and rank them."""
    engine = ScoringEngine()
    results = []
    for i, prompt in enumerate(prompts):
        score = engine.score(prompt)
        results.append((i + 1, prompt, score))

    results.sort(key=lambda x: getattr(x[2], metric), reverse=True)
    return results
