"""
Storage engine - JSON file-based persistence for prompt templates.
Supports import/export, backup, and atomic writes.
"""

import json
import os
import shutil
import copy
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .models import PromptTemplate


class StorageEngine:
    """JSON file-based storage engine for prompt templates."""

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or self._default_data_dir())
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.templates_file = self.data_dir / "templates.json"
        self.meta_file = self.data_dir / "meta.json"
        self._ensure_files()

    @staticmethod
    def _default_data_dir() -> str:
        """Get default data directory path."""
        home = Path.home()
        return str(home / ".promptforge" / "data")

    def _ensure_files(self) -> None:
        """Ensure storage files exist."""
        if not self.templates_file.exists():
            self._write_templates({})
        if not self.meta_file.exists():
            self._write_meta({"version": "1.0.0", "total_created": 0, "last_backup": None})

    def _read_templates(self) -> Dict[str, dict]:
        """Read all templates from storage."""
        try:
            with open(self.templates_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _write_templates(self, data: Dict[str, dict]) -> None:
        """Write templates to storage (atomic write)."""
        temp_file = str(self.templates_file) + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(temp_file, str(self.templates_file))

    def _read_meta(self) -> dict:
        """Read metadata from storage."""
        try:
            with open(self.meta_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"version": "1.0.0", "total_created": 0, "last_backup": None}

    def _write_meta(self, data: dict) -> None:
        """Write metadata to storage."""
        with open(self.meta_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_template(self, template: PromptTemplate) -> str:
        """Save a template to storage. Returns the template ID."""
        templates = self._read_templates()
        templates[template.id] = template.to_dict()
        self._write_templates(templates)

        meta = self._read_meta()
        meta["total_created"] = meta.get("total_created", 0) + 1
        self._write_meta(meta)

        return template.id

    def get_template(self, template_id: str) -> Optional[PromptTemplate]:
        """Get a template by ID."""
        templates = self._read_templates()
        data = templates.get(template_id)
        if data:
            return PromptTemplate.from_dict(data)
        return None

    def get_template_by_name(self, name: str) -> Optional[PromptTemplate]:
        """Get a template by name (exact match)."""
        templates = self._read_templates()
        for data in templates.values():
            if data["name"].lower() == name.lower():
                return PromptTemplate.from_dict(data)
        return None

    def list_templates(
        self,
        category: Optional[str] = None,
        tag: Optional[str] = None,
        sort_by: str = "updated_at",
        ascending: bool = False,
        limit: int = 100,
    ) -> List[PromptTemplate]:
        """List templates with optional filtering and sorting."""
        templates = self._read_templates()
        results = []

        for data in templates.values():
            if category and data.get("category") != category:
                continue
            if tag and tag not in data.get("tags", []):
                continue
            results.append(PromptTemplate.from_dict(data))

        # Sort
        reverse = not ascending
        if sort_by == "name":
            results.sort(key=lambda t: t.name.lower(), reverse=reverse)
        elif sort_by == "created_at":
            results.sort(key=lambda t: t.created_at, reverse=reverse)
        elif sort_by == "rating":
            results.sort(key=lambda t: t.rating, reverse=reverse)
        elif sort_by == "usage_count":
            results.sort(key=lambda t: t.usage_count, reverse=reverse)
        elif sort_by == "version":
            results.sort(key=lambda t: t.version, reverse=reverse)
        else:  # updated_at
            results.sort(key=lambda t: t.updated_at, reverse=reverse)

        return results[:limit]

    def delete_template(self, template_id: str) -> bool:
        """Delete a template by ID. Returns True if deleted."""
        templates = self._read_templates()
        if template_id in templates:
            del templates[template_id]
            self._write_templates(templates)
            return True
        return False

    def update_template(self, template: PromptTemplate) -> bool:
        """Update an existing template. Returns True if updated."""
        templates = self._read_templates()
        if template.id in templates:
            template.updated_at = datetime.now(timezone.utc).isoformat()
            templates[template.id] = template.to_dict()
            self._write_templates(templates)
            return True
        return False

    def search_templates(self, query: str) -> List[PromptTemplate]:
        """Search templates by name, description, content, or tags."""
        templates = self._read_templates()
        results = []
        query_lower = query.lower()

        for data in templates.values():
            searchable = " ".join([
                data.get("name", ""),
                data.get("description", ""),
                data.get("content", ""),
                " ".join(data.get("tags", [])),
                data.get("category", ""),
            ]).lower()

            if query_lower in searchable:
                results.append(PromptTemplate.from_dict(data))

        return results

    def get_all_categories(self) -> List[str]:
        """Get all unique categories."""
        templates = self._read_templates()
        categories = set()
        for data in templates.values():
            cat = data.get("category", "general")
            if cat:
                categories.add(cat)
        return sorted(categories)

    def get_all_tags(self) -> List[str]:
        """Get all unique tags."""
        templates = self._read_templates()
        tags = set()
        for data in templates.values():
            for tag in data.get("tags", []):
                if tag:
                    tags.add(tag)
        return sorted(tags)

    def get_stats(self) -> Dict:
        """Get storage statistics."""
        templates = self._read_templates()
        total = len(templates)

        if total == 0:
            return {
                "total_templates": 0,
                "total_categories": 0,
                "total_tags": 0,
                "total_usage": 0,
                "avg_rating": 0.0,
                "avg_version": 0.0,
                "latest_template": None,
            }

        categories = set()
        tags = set()
        total_usage = 0
        total_rating = 0.0
        total_version = 0
        latest = None

        for data in templates.values():
            categories.add(data.get("category", "general"))
            tags.update(data.get("tags", []))
            total_usage += data.get("usage_count", 0)
            total_rating += data.get("rating", 0.0)
            total_version += data.get("version", 1)

            if latest is None or data.get("updated_at", "") > latest.get("updated_at", ""):
                latest = data

        return {
            "total_templates": total,
            "total_categories": len(categories),
            "total_tags": len(tags),
            "total_usage": total_usage,
            "avg_rating": round(total_rating / total, 2),
            "avg_version": round(total_version / total, 1),
            "latest_template": latest.get("name") if latest else None,
        }

    def export_templates(self, filepath: str, format: str = "json") -> Tuple[int, str]:
        """Export all templates to a file. Returns (count, filepath)."""
        templates = self._read_templates()
        export_path = Path(filepath)

        if format == "json":
            with open(export_path, "w", encoding="utf-8") as f:
                json.dump(templates, f, ensure_ascii=False, indent=2)
        elif format == "markdown":
            lines = ["# PromptForge Template Export\n"]
            lines.append(f"Exported at: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
            lines.append(f"Total templates: {len(templates)}\n")
            lines.append("---\n")

            for data in templates.values():
                lines.append(f"## {data['name']}\n")
                lines.append(f"- **ID**: {data['id']}")
                lines.append(f"- **Category**: {data.get('category', 'general')}")
                lines.append(f"- **Tags**: {', '.join(data.get('tags', [])) or 'None'}")
                lines.append(f"- **Version**: {data.get('version', 1)}")
                lines.append(f"- **Description**: {data.get('description', 'No description')}")
                lines.append(f"- **Created**: {data.get('created_at', 'Unknown')}")
                lines.append(f"\n### Content\n")
                lines.append("```")
                lines.append(data["content"])
                lines.append("```\n")
                if data.get("variables"):
                    lines.append("### Variables\n")
                    for k, v in data["variables"].items():
                        lines.append(f"- `{k}`: {v}")
                    lines.append("")

            export_path.write_text("\n".join(lines), encoding="utf-8")
        elif format == "yaml":
            # Simple YAML output without PyYAML dependency
            lines = ["# PromptForge Template Export", f"# Exported: {datetime.now(timezone.utc).isoformat()}", ""]
            for tid, data in templates.items():
                lines.append(f"- id: {tid}")
                lines.append(f"  name: \"{data['name']}\"")
                desc = data.get('description', '').replace('"', '\\"')
                lines.append(f'  description: "{desc}"')
                lines.append(f"  category: {data.get('category', 'general')}")
                tags = data.get("tags", [])
                lines.append(f"  tags: [{', '.join(tags)}]")
                lines.append(f"  version: {data.get('version', 1)}")
                lines.append(f"  content: |")
                for content_line in data["content"].split("\n"):
                    lines.append(f"    {content_line}")
                if data.get("variables"):
                    lines.append(f"  variables:")
                    for k, v in data["variables"].items():
                        lines.append(f"    {k}: \"{v}\"")
                lines.append("")

            export_path.write_text("\n".join(lines), encoding="utf-8")
        else:
            raise ValueError(f"Unsupported export format: {format}. Use json, markdown, or yaml.")

        return len(templates), str(export_path)

    def import_templates(self, filepath: str, format: str = "json", overwrite: bool = False) -> int:
        """Import templates from a file. Returns count of imported templates."""
        import_path = Path(filepath)
        if not import_path.exists():
            raise FileNotFoundError(f"Import file not found: {filepath}")

        templates = self._read_templates()
        imported = 0

        if format == "json":
            with open(import_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            for tid, tdata in data.items():
                if not overwrite and tid in templates:
                    continue
                templates[tid] = tdata
                imported += 1

        elif format == "yaml":
            # Simple YAML parser for our specific format
            content = import_path.read_text(encoding="utf-8")
            current = {}
            in_content = False
            content_lines = []

            for line in content.split("\n"):
                if line.startswith("- id:"):
                    if current.get("id"):
                        tid = current["id"]
                        if not overwrite and tid in templates:
                            continue
                        templates[tid] = current
                        imported += 1
                    current = {"id": line.split(":", 1)[1].strip()}
                    in_content = False
                elif line.strip().startswith("name:"):
                    current["name"] = line.split(":", 1)[1].strip().strip('"')
                elif line.strip().startswith("description:"):
                    current["description"] = line.split(":", 1)[1].strip().strip('"')
                elif line.strip().startswith("category:"):
                    current["category"] = line.split(":", 1)[1].strip()
                elif line.strip().startswith("tags:"):
                    tag_str = line.split(":", 1)[1].strip().strip("[]")
                    current["tags"] = [t.strip() for t in tag_str.split(",") if t.strip()]
                elif line.strip().startswith("version:"):
                    current["version"] = int(line.split(":", 1)[1].strip())
                elif line.strip().startswith("content: |"):
                    in_content = True
                    content_lines = []
                elif in_content:
                    if line.startswith("    "):
                        content_lines.append(line[4:])
                    else:
                        current["content"] = "\n".join(content_lines)
                        in_content = False

            if in_content:
                current["content"] = "\n".join(content_lines)

            if current.get("id"):
                tid = current["id"]
                if not overwrite and tid in templates:
                    pass
                else:
                    templates[tid] = current
                    imported += 1

        else:
            raise ValueError(f"Unsupported import format: {format}. Use json or yaml.")

        self._write_templates(templates)
        return imported

    def backup(self) -> str:
        """Create a backup of all data. Returns backup filepath."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = self.data_dir / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup_path = backup_dir / f"backup_{timestamp}.json"

        templates = self._read_templates()
        meta = self._read_meta()

        backup_data = {
            "meta": meta,
            "templates": templates,
            "backup_time": datetime.now(timezone.utc).isoformat(),
        }

        with open(backup_path, "w", encoding="utf-8") as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2)

        meta["last_backup"] = datetime.now(timezone.utc).isoformat()
        self._write_meta(meta)

        return str(backup_path)

    def restore(self, backup_path: str) -> int:
        """Restore from a backup file. Returns count of restored templates."""
        bp = Path(backup_path)
        if not bp.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_path}")

        with open(bp, "r", encoding="utf-8") as f:
            backup_data = json.load(f)

        templates = backup_data.get("templates", {})
        self._write_templates(templates)

        if "meta" in backup_data:
            self._write_meta(backup_data["meta"])

        return len(templates)

    def count(self) -> int:
        """Get total template count."""
        return len(self._read_templates())
