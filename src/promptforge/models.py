"""
Prompt Data Model - Core data structures for PromptForge.
"""

import hashlib
import re
import time
import uuid
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any


@dataclass
class PromptVersion:
    """A single version snapshot of a prompt."""
    version: int
    content: str
    system_prompt: Optional[str] = None
    timestamp: float = field(default_factory=time.time)
    change_note: str = ""

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.content.encode()).hexdigest()[:16]

    @property
    def time_str(self) -> str:
        from datetime import datetime
        return datetime.fromtimestamp(self.timestamp).strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "content": self.content,
            "system_prompt": self.system_prompt,
            "timestamp": self.timestamp,
            "change_note": self.change_note,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PromptVersion":
        return cls(**data)


@dataclass
class Prompt:
    """A managed prompt with version history and metadata."""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    name: str = ""
    content: str = ""
    system_prompt: Optional[str] = None
    description: str = ""
    category: str = "general"
    tags: List[str] = field(default_factory=list)
    variables: List[str] = field(default_factory=list)
    versions: List[PromptVersion] = field(default_factory=list)
    current_version: int = 0
    created_at: float = field(default_factory=time.time)
    modified_at: float = field(default_factory=time.time)
    encrypted: bool = False
    score: Optional[Dict[str, float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.content and not self.variables:
            self.variables = self._extract_variables()
        if not self.versions and self.content:
            self.versions = [PromptVersion(version=1, content=self.content, system_prompt=self.system_prompt)]
            self.current_version = 1

    def _extract_variables(self) -> List[str]:
        """Extract {{variable}} placeholders from content."""
        return list(set(re.findall(r'\{\{(\w+)\}\}', self.content)))

    @property
    def latest_version(self) -> Optional[PromptVersion]:
        if self.versions:
            return self.versions[-1]
        return None

    def add_version(self, content: str, system_prompt: Optional[str] = None, note: str = "") -> PromptVersion:
        """Add a new version to the prompt history."""
        new_ver = PromptVersion(
            version=len(self.versions) + 1,
            content=content,
            system_prompt=system_prompt or self.system_prompt,
            timestamp=time.time(),
            change_note=note,
        )
        self.versions.append(new_ver)
        self.content = content
        if system_prompt is not None:
            self.system_prompt = system_prompt
        self.current_version = new_ver.version
        self.modified_at = time.time()
        self.variables = self._extract_variables()
        return new_ver

    def get_version(self, version: int) -> Optional[PromptVersion]:
        for v in self.versions:
            if v.version == version:
                return v
        return None

    def rollback(self, version: int) -> bool:
        """Rollback to a specific version."""
        target = self.get_version(version)
        if target:
            self.content = target.content
            self.system_prompt = target.system_prompt
            self.current_version = version
            self.modified_at = time.time()
            self.variables = self._extract_variables()
            return True
        return False

    def render(self, variables: Dict[str, str]) -> str:
        """Render the prompt with given variable values."""
        result = self.content
        for key, value in variables.items():
            result = result.replace(f"{{{{{key}}}}}", str(value))
        return result

    @property
    def word_count(self) -> int:
        return len(self.content.split())

    @property
    def char_count(self) -> int:
        return len(self.content)

    @property
    def created_str(self) -> str:
        from datetime import datetime
        return datetime.fromtimestamp(self.created_at).strftime("%Y-%m-%d %H:%M:%S")

    @property
    def modified_str(self) -> str:
        from datetime import datetime
        return datetime.fromtimestamp(self.modified_at).strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "content": self.content,
            "system_prompt": self.system_prompt,
            "description": self.description,
            "category": self.category,
            "tags": self.tags,
            "variables": self.variables,
            "versions": [v.to_dict() for v in self.versions],
            "current_version": self.current_version,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
            "encrypted": self.encrypted,
            "score": self.score,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Prompt":
        versions = [PromptVersion.from_dict(v) for v in data.pop("versions", [])]
        data["versions"] = versions
        return cls(**data)


@dataclass
class Template:
    """A reusable prompt template."""
    name: str = ""
    content: str = ""
    description: str = ""
    variables: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)

    def __post_init__(self):
        if self.content and not self.variables:
            self.variables = list(set(re.findall(r'\{\{(\w+)\}\}', self.content)))

    def render(self, variables: Dict[str, str]) -> str:
        result = self.content
        for key, value in variables.items():
            result = result.replace(f"{{{{{key}}}}}", str(value))
        return result

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "content": self.content,
            "description": self.description,
            "variables": self.variables,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Template":
        return cls(**data)


@dataclass
class ScoreResult:
    """Result of prompt quality analysis."""
    overall: float = 0.0
    clarity: float = 0.0
    specificity: float = 0.0
    structure: float = 0.0
    actionability: float = 0.0
    context_richness: float = 0.0
    suggestions: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)

    @property
    def grade(self) -> str:
        if self.overall >= 90:
            return "A+"
        elif self.overall >= 80:
            return "A"
        elif self.overall >= 70:
            return "B"
        elif self.overall >= 60:
            return "C"
        elif self.overall >= 50:
            return "D"
        return "F"

    @property
    def grade_color(self) -> str:
        colors = {"A+": "🟢", "A": "🟢", "B": "🟡", "C": "🟠", "D": "🔴", "F": "🔴"}
        return colors.get(self.grade, "⚪")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall": self.overall,
            "grade": self.grade,
            "clarity": self.clarity,
            "specificity": self.specificity,
            "structure": self.structure,
            "actionability": self.actionability,
            "context_richness": self.context_richness,
            "suggestions": self.suggestions,
            "strengths": self.strengths,
        }
