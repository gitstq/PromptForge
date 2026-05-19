"""
Export/Import Engine - Multi-format prompt export and import support.
Supports JSON, YAML-like, Markdown, TOML-like, and ENV formats.
"""

import json
import re
from datetime import datetime
from typing import Optional, List, Dict, Any

from .models import Prompt, Template


class ExportEngine:
    """Handles exporting prompts to various formats."""

    def export_prompt(
        self,
        prompt: Prompt,
        format: str = "json",
        include_meta: bool = False,
    ) -> str:
        """Export a single prompt to the specified format."""
        exporters = {
            "json": self._export_json,
            "yaml": self._export_yaml,
            "markdown": self._export_markdown,
            "toml": self._export_toml,
            "env": self._export_env,
        }
        exporter = exporters.get(format, self._export_json)
        return exporter(prompt, include_meta)

    def export_prompts(
        self,
        prompts: Dict[str, Prompt],
        format: str = "json",
        include_meta: bool = False,
    ) -> str:
        """Export all prompts to the specified format."""
        if format == "json":
            return self._export_all_json(prompts, include_meta)
        elif format == "markdown":
            return self._export_all_markdown(prompts, include_meta)
        elif format == "env":
            return self._export_all_env(prompts)
        else:
            # For other formats, export each prompt separately
            parts = []
            for name, prompt in prompts.items():
                parts.append(f"# Prompt: {name}\n")
                parts.append(self.export_prompt(prompt, format, include_meta))
                parts.append("\n" + "=" * 60 + "\n")
            return "\n".join(parts)

    def _export_json(self, prompt: Prompt, include_meta: bool) -> str:
        data = {
            "name": prompt.name,
            "content": prompt.content,
        }
        if prompt.system_prompt:
            data["system_prompt"] = prompt.system_prompt
        if prompt.variables:
            data["variables"] = prompt.variables
        if prompt.description:
            data["description"] = prompt.description
        if prompt.tags:
            data["tags"] = prompt.tags
        if include_meta:
            data["metadata"] = {
                "category": prompt.category,
                "created_at": prompt.created_str,
                "modified_at": prompt.modified_str,
                "version": prompt.current_version,
                "word_count": prompt.word_count,
                "char_count": prompt.char_count,
            }
            if prompt.score:
                data["metadata"]["score"] = prompt.score
        return json.dumps(data, indent=2, ensure_ascii=False)

    def _export_all_json(self, prompts: Dict[str, Prompt], include_meta: bool) -> str:
        data = {}
        for name, prompt in prompts.items():
            exported = json.loads(self._export_json(prompt, include_meta))
            data[name] = exported
        return json.dumps(data, indent=2, ensure_ascii=False)

    def _export_yaml(self, prompt: Prompt, include_meta: bool) -> str:
        lines = [f"name: \"{prompt.name}\""]
        lines.append(f"content: |")
        for line in prompt.content.split("\n"):
            lines.append(f"  {line}")
        if prompt.system_prompt:
            lines.append(f"system_prompt: |")
            for line in prompt.system_prompt.split("\n"):
                lines.append(f"  {line}")
        if prompt.variables:
            lines.append(f"variables: [{', '.join(prompt.variables)}]")
        if prompt.description:
            lines.append(f"description: \"{prompt.description}\"")
        if prompt.tags:
            lines.append(f"tags: [{', '.join(prompt.tags)}]")
        if include_meta:
            lines.append(f"category: \"{prompt.category}\"")
            lines.append(f"version: {prompt.current_version}")
            lines.append(f"created_at: \"{prompt.created_str}\"")
            lines.append(f"modified_at: \"{prompt.modified_str}\"")
        return "\n".join(lines)

    def _export_markdown(self, prompt: Prompt, include_meta: bool) -> str:
        lines = [f"# {prompt.name}"]
        if prompt.description:
            lines.append(f"\n> {prompt.description}\n")
        if include_meta:
            meta = [
                f"- **Category**: {prompt.category}",
                f"- **Version**: {prompt.current_version}",
                f"- **Created**: {prompt.created_str}",
                f"- **Modified**: {prompt.modified_str}",
                f"- **Words**: {prompt.word_count}",
            ]
            if prompt.tags:
                meta.append(f"- **Tags**: {', '.join(prompt.tags)}")
            if prompt.variables:
                meta.append(f"- **Variables**: {', '.join(prompt.variables)}")
            if prompt.score:
                meta.append(f"- **Score**: {prompt.score.get('overall', 'N/A')}/100")
            lines.append("\n## Metadata\n")
            lines.extend(meta)
            lines.append("")
        if prompt.system_prompt:
            lines.append("## System Prompt\n")
            lines.append("```")
            lines.append(prompt.system_prompt)
            lines.append("```\n")
        lines.append("## Prompt\n")
        lines.append("```")
        lines.append(prompt.content)
        lines.append("```")
        return "\n".join(lines)

    def _export_all_markdown(self, prompts: Dict[str, Prompt], include_meta: bool) -> str:
        lines = ["# PromptForge - Prompt Collection", ""]
        lines.append(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Total: {len(prompts)} prompts\n")
        lines.append("---\n")
        for name, prompt in prompts.items():
            lines.append(self._export_markdown(prompt, include_meta))
            lines.append("\n---\n")
        return "\n".join(lines)

    def _export_toml(self, prompt: Prompt, include_meta: bool) -> str:
        lines = [f"[prompt]"]
        lines.append(f'name = "{prompt.name}"')
        lines.append(f'content = """')
        lines.append(prompt.content)
        lines.append('"""')
        if prompt.system_prompt:
            lines.append(f'system_prompt = """')
            lines.append(prompt.system_prompt)
            lines.append('"""')
        if prompt.variables:
            vars_str = ", ".join(f'"{v}"' for v in prompt.variables)
            lines.append(f"variables = [{vars_str}]")
        if prompt.description:
            lines.append(f'description = "{prompt.description}"')
        if prompt.tags:
            tags_str = ", ".join(f'"{t}"' for t in prompt.tags)
            lines.append(f"tags = [{tags_str}]")
        if include_meta:
            lines.append(f"category = \"{prompt.category}\"")
            lines.append(f"version = {prompt.current_version}")
        return "\n".join(lines)

    def _export_env(self, prompt: Prompt, include_meta: bool) -> str:
        # Convert prompt to environment variable format
        safe_name = re.sub(r'[^A-Za-z0-9]', '_', prompt.name).upper()
        lines = [f"# Prompt: {prompt.name}"]
        lines.append(f'{safe_name}_CONTENT="{prompt.content}"')
        if prompt.system_prompt:
            lines.append(f'{safe_name}_SYSTEM="{prompt.system_prompt}"')
        if prompt.description:
            lines.append(f'{safe_name}_DESC="{prompt.description}"')
        if prompt.tags:
            lines.append(f'{safe_name}_TAGS="{",".join(prompt.tags)}"')
        return "\n".join(lines)

    def _export_all_env(self, prompts: Dict[str, Prompt]) -> str:
        parts = []
        for name, prompt in prompts.items():
            parts.append(self._export_env(prompt, False))
            parts.append("")
        return "\n".join(parts)


class ImportEngine:
    """Handles importing prompts from various formats."""

    def import_json(self, content: str) -> List[Dict[str, Any]]:
        """Import prompts from JSON format."""
        data = json.loads(content)
        prompts = []
        if isinstance(data, dict):
            # Check if it's a single prompt or a collection
            if "content" in data and "name" in data:
                prompts.append(data)
            else:
                for name, pdata in data.items():
                    if isinstance(pdata, dict) and "content" in pdata:
                        pdata.setdefault("name", name)
                        prompts.append(pdata)
        elif isinstance(data, list):
            prompts.extend(data)
        return prompts

    def import_markdown(self, content: str) -> List[Dict[str, Any]]:
        """Import prompts from Markdown format."""
        prompts = []
        # Split by --- separators
        sections = re.split(r'\n---\n', content)
        for section in sections:
            section = section.strip()
            if not section:
                continue
            # Extract name from heading
            name_match = re.search(r'^#\s+(.+)$', section, re.MULTILINE)
            name = name_match.group(1).strip() if name_match else ""
            # Extract prompt content from code blocks
            code_blocks = re.findall(r'```\n(.*?)```', section, re.DOTALL)
            prompt_content = code_blocks[-1] if code_blocks else ""
            # Extract system prompt (first code block if multiple)
            system_prompt = code_blocks[0] if len(code_blocks) > 1 else None
            # Extract description from blockquote
            desc_match = re.search(r'^>\s+(.+)$', section, re.MULTILINE)
            description = desc_match.group(1).strip() if desc_match else ""
            if prompt_content and name:
                data = {"name": name, "content": prompt_content}
                if system_prompt:
                    data["system_prompt"] = system_prompt
                if description:
                    data["description"] = description
                prompts.append(data)
        return prompts

    def import_env(self, content: str) -> List[Dict[str, Any]]:
        """Import prompts from ENV format."""
        prompts = []
        current_prompt = {}
        for line in content.split("\n"):
            line = line.strip()
            if not line or line.startswith("#"):
                if line.startswith("# Prompt:"):
                    if current_prompt.get("content"):
                        prompts.append(current_prompt)
                    current_prompt = {"name": line.replace("# Prompt:", "").strip()}
                continue
            match = re.match(r'(\w+)="(.*)"', line)
            if match:
                key, value = match.groups()
                if key.endswith("_CONTENT"):
                    current_prompt["content"] = value
                elif key.endswith("_SYSTEM"):
                    current_prompt["system_prompt"] = value
                elif key.endswith("_DESC"):
                    current_prompt["description"] = value
                elif key.endswith("_TAGS"):
                    current_prompt["tags"] = [t.strip() for t in value.split(",")]
        if current_prompt.get("content"):
            prompts.append(current_prompt)
        return prompts
