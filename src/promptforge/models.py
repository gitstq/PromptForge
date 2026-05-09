"""
Prompt data model - Core data structures for prompt templates.
"""

import re
import uuid
import copy
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any


class PromptTemplate:
    """Represents a single prompt template with metadata, variables, and versioning."""

    def __init__(
        self,
        name: str,
        content: str,
        description: str = "",
        category: str = "general",
        tags: Optional[List[str]] = None,
        variables: Optional[Dict[str, str]] = None,
        template_id: Optional[str] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
        version: int = 1,
        usage_count: int = 0,
        rating: float = 0.0,
        author: str = "",
        source: str = "",
    ):
        self.id = template_id or str(uuid.uuid4())[:8]
        self.name = name
        self.content = content
        self.description = description
        self.category = category
        self.tags = tags or []
        self.variables = variables or {}
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()
        self.updated_at = updated_at or datetime.now(timezone.utc).isoformat()
        self.version = version
        self.usage_count = usage_count
        self.rating = rating
        self.author = author
        self.source = source

    def extract_variables(self) -> List[str]:
        """Extract {{variable}} placeholders from content."""
        return list(set(re.findall(r"\{\{(\w+(?:\.\w+)*)\}\}", self.content)))

    def render(self, values: Optional[Dict[str, str]] = None) -> str:
        """Render the template by replacing variables with provided values."""
        result = self.content
        merged = {**self.variables, **(values or {})}

        for key, value in merged.items():
            result = result.replace("{{" + key + "}}", str(value))

        # Check for unresolved variables
        unresolved = re.findall(r"\{\{(\w+(?:\.\w+)*)\}\}", result)
        if unresolved:
            for var in unresolved:
                result = result.replace("{{" + var + "}}", f"<{var}>")

        return result

    def update_content(self, new_content: str, bump_version: bool = True) -> None:
        """Update template content and optionally bump version."""
        old_content = self.content
        self.content = new_content
        self.updated_at = datetime.now(timezone.utc).isoformat()
        if bump_version and old_content != new_content:
            self.version += 1

    def to_dict(self) -> Dict[str, Any]:
        """Serialize template to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "content": self.content,
            "description": self.description,
            "category": self.category,
            "tags": self.tags,
            "variables": self.variables,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "version": self.version,
            "usage_count": self.usage_count,
            "rating": self.rating,
            "author": self.author,
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PromptTemplate":
        """Deserialize template from dictionary."""
        # Map 'id' key to 'template_id' parameter
        if "id" in data and "template_id" not in data:
            data = dict(data)
            data["template_id"] = data.pop("id")
        return cls(**data)

    def clone(self, new_name: Optional[str] = None) -> "PromptTemplate":
        """Create a deep copy of this template."""
        new_data = copy.deepcopy(self.to_dict())
        new_data["id"] = str(uuid.uuid4())[:8]
        new_data["name"] = new_name or f"{self.name} (copy)"
        new_data["created_at"] = datetime.now(timezone.utc).isoformat()
        new_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        new_data["version"] = 1
        new_data["usage_count"] = 0
        return PromptTemplate.from_dict(new_data)

    def __repr__(self) -> str:
        return f"PromptTemplate(id={self.id}, name={self.name!r}, version={self.version})"
