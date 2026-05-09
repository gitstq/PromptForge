"""
Prompt optimizer - Rule-based prompt optimization engine.
Generates improved versions of prompts with concrete suggestions.
"""

import re
from typing import Dict, List, Optional, Tuple
from .models import PromptTemplate


class PromptOptimizer:
    """Rule-based prompt optimization engine that generates improved prompt versions."""

    # Optimization rules: (pattern, replacement, description, category)
    OPTIMIZATION_RULES = [
        # Remove filler words
        (
            r"\b(can you please|could you please|would you please)\b",
            "",
            "Removed overly polite filler phrases",
            "clarity"
        ),
        (
            r"\b(i want you to|i need you to)\b",
            "",
            "Removed redundant instruction prefixes",
            "clarity"
        ),
        (
            r"\b(in order to)\b",
            "to",
            "Simplified verbose phrase",
            "clarity"
        ),
        (
            r"\b(due to the fact that|owing to the fact that)\b",
            "because",
            "Simplified verbose phrase",
            "clarity"
        ),
        (
            r"\b(for the purpose of)\b",
            "for",
            "Simplified verbose phrase",
            "clarity"
        ),
        (
            r"\b(in the event that)\b",
            "if",
            "Simplified verbose phrase",
            "clarity"
        ),
        (
            r"\b(at this point in time)\b",
            "now",
            "Simplified verbose phrase",
            "clarity"
        ),
        (
            r"\b(a large number of)\b",
            "many",
            "Simplified verbose phrase",
            "clarity"
        ),
        # Add structure hints
        (
            r"(?<!^)(?<!\n)(?<!#)(You are|Act as|As a)\b",
            "\n\n## Role\n\\1",
            "Added section heading for role definition",
            "structure"
        ),
        # Improve constraints
        (
            r"\b(make sure|ensure that)\b",
            "**Must**",
            "Strengthened constraint language",
            "specificity"
        ),
        (
            r"\b(try to|attempt to)\b",
            "",
            "Removed weak verbs - use direct instructions",
            "specificity"
        ),
    ]

    # Section templates for structure enhancement
    SECTION_TEMPLATES = {
        "role": "## Role\n{role}",
        "context": "## Context\n{context}",
        "task": "## Task\n{task}",
        "constraints": "## Constraints\n{constraints}",
        "output_format": "## Output Format\n{output_format}",
        "examples": "## Examples\n{examples}",
    }

    def optimize(self, template: PromptTemplate) -> Dict:
        """Generate an optimized version of the prompt with detailed changes."""
        original = template.content
        optimized = original
        changes = []

        # Apply optimization rules
        for pattern, replacement, description, category in self.OPTIMIZATION_RULES:
            matches = list(re.finditer(pattern, optimized, re.IGNORECASE))
            if matches:
                optimized = re.sub(pattern, replacement, optimized, flags=re.IGNORECASE)
                changes.append({
                    "type": "substitution",
                    "category": category,
                    "description": description,
                    "count": len(matches),
                })

        # Clean up multiple blank lines
        optimized = re.sub(r'\n{3,}', '\n\n', optimized)
        changes_clean = len(re.findall(r'\n{3,}', original))
        if changes_clean > 0:
            changes.append({
                "type": "cleanup",
                "category": "formatting",
                "description": "Cleaned up excessive blank lines",
                "count": changes_clean,
            })

        # Clean up trailing whitespace
        optimized_lines = [line.rstrip() for line in optimized.split('\n')]
        optimized = '\n'.join(optimized_lines)

        # Clean up leading/trailing whitespace
        optimized = optimized.strip()

        # Calculate improvement metrics
        original_words = len(original.split())
        optimized_words = len(optimized.split())
        word_reduction = original_words - optimized_words

        # Check if structure sections are missing and add suggestions
        structure_suggestions = self._check_structure(optimized)

        return {
            "original": original,
            "optimized": optimized,
            "changes": changes,
            "structure_suggestions": structure_suggestions,
            "metrics": {
                "original_word_count": original_words,
                "optimized_word_count": optimized_words,
                "word_reduction": word_reduction,
                "reduction_percentage": round(word_reduction / max(original_words, 1) * 100, 1),
            },
            "has_changes": original != optimized,
        }

    def _check_structure(self, content: str) -> List[Dict]:
        """Check for missing structural elements and suggest additions."""
        suggestions = []

        has_role = bool(re.search(r"#{1,3}\s*(role|persona|identity)", content, re.IGNORECASE))
        has_context = bool(re.search(r"#{1,3}\s*(context|background|situation)", content, re.IGNORECASE))
        has_task = bool(re.search(r"#{1,3}\s*(task|instruction|what to do|objective)", content, re.IGNORECASE))
        has_constraints = bool(re.search(r"#{1,3}\s*(constraint|rule|requirement|limitation)", content, re.IGNORECASE))
        has_output = bool(re.search(r"#{1,3}\s*(output|format|result|response)", content, re.IGNORECASE))
        has_examples = bool(re.search(r"#{1,3}\s*(example|sample|demonstration)", content, re.IGNORECASE))

        if not has_role:
            suggestions.append({
                "section": "role",
                "priority": "high",
                "message": "Add a 'Role' section to define who the AI should be",
                "template": self.SECTION_TEMPLATES["role"],
            })

        if not has_context:
            suggestions.append({
                "section": "context",
                "priority": "medium",
                "message": "Add a 'Context' section to provide background information",
                "template": self.SECTION_TEMPLATES["context"],
            })

        if not has_task:
            suggestions.append({
                "section": "task",
                "priority": "high",
                "message": "Add a 'Task' section to clearly state what needs to be done",
                "template": self.SECTION_TEMPLATES["task"],
            })

        if not has_constraints:
            suggestions.append({
                "section": "constraints",
                "priority": "medium",
                "message": "Add a 'Constraints' section to define rules and limitations",
                "template": self.SECTION_TEMPLATES["constraints"],
            })

        if not has_output:
            suggestions.append({
                "section": "output_format",
                "priority": "high",
                "message": "Add an 'Output Format' section to specify expected response format",
                "template": self.SECTION_TEMPLATES["output_format"],
            })

        if not has_examples:
            suggestions.append({
                "section": "examples",
                "priority": "low",
                "message": "Add an 'Examples' section with input/output demonstrations",
                "template": self.SECTION_TEMPLATES["examples"],
            })

        return suggestions

    def auto_structure(self, template: PromptTemplate) -> str:
        """Automatically add structural sections to a prompt that lacks them."""
        content = template.content.strip()
        lines = content.split('\n')

        # Detect existing sections
        has_sections = bool(re.search(r"#{1,3}\s+", content))

        if has_sections:
            return content  # Already has structure

        # Try to intelligently add sections
        result_parts = []

        # Detect role definition
        role_match = re.search(r"(you are|act as|as a|role:)\s*(.+?)(?:\.|\n|$)", content, re.IGNORECASE)
        if role_match:
            result_parts.append(f"## Role\n{role_match.group(0).strip()}")
            content = content.replace(role_match.group(0), "").strip()

        # Detect task/instruction
        if content:
            result_parts.append(f"## Task\n{content}")

        return "\n\n".join(result_parts) if result_parts else content

    def generate_variants(self, template: PromptTemplate, count: int = 3) -> List[Dict]:
        """Generate multiple prompt variants with different optimization strategies."""
        content = template.content
        variants = []

        # Variant 1: Concise version
        concise = self._make_concise(content)
        variants.append({
            "name": f"{template.name} (Concise)",
            "strategy": "concise",
            "content": concise,
            "description": "Removed filler words and verbose phrases for maximum clarity",
        })

        # Variant 2: Structured version
        structured = self.auto_structure(template)
        variants.append({
            "name": f"{template.name} (Structured)",
            "strategy": "structured",
            "content": structured,
            "description": "Added markdown headings and section organization",
        })

        # Variant 3: Detailed version
        detailed = self._make_detailed(content)
        variants.append({
            "name": f"{template.name} (Detailed)",
            "strategy": "detailed",
            "content": detailed,
            "description": "Enhanced with additional context, constraints, and output specification",
        })

        return variants[:count]

    def _make_concise(self, content: str) -> str:
        """Create a concise version by removing verbosity."""
        result = content

        # Remove common filler phrases
        fillers = [
            r"\b(can you please|could you please|would you please)\b\s*",
            r"\b(i want you to|i need you to|i would like you to)\b\s*",
            r"\b(in order to)\b",
            r"\b(due to the fact that)\b",
            r"\b(for the purpose of)\b",
            r"\b(in the event that)\b",
            r"\b(at this point in time)\b",
            r"\b(it is important to note that)\b",
            r"\b(it should be noted that)\b",
            r"\b(as a matter of fact)\b",
            r"\b(the reason being that)\b",
        ]

        for filler in fillers:
            result = re.sub(filler, "", result, flags=re.IGNORECASE)

        # Clean up
        result = re.sub(r'\s+', ' ', result)
        result = re.sub(r'\.+\.', '.', result)
        result = re.sub(r'\n{3,}', '\n\n', result)

        return result.strip()

    def _make_detailed(self, content: str) -> str:
        """Create a detailed version by adding structure and specificity."""
        result = content.strip()

        # Add output format section if missing
        if not re.search(r"\b(output|format|response|result)\b", result, re.IGNORECASE):
            result += "\n\n## Output Format\nProvide a clear, well-structured response."

        # Add constraints section if missing
        if not re.search(r"\b(must|should|never|constraint|limit)\b", result, re.IGNORECASE):
            result += "\n\n## Constraints\n- Be accurate and factual\n- Provide specific examples when possible"

        # Add quality check
        if not re.search(r"\b(check|verify|review|ensure)\b", result, re.IGNORECASE):
            result += "\n\n## Quality Check\nBefore responding, verify that your answer addresses all aspects of the request."

        return result.strip()
