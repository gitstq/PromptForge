"""
Vault Storage - Persistent storage for prompts, templates, and config.
Uses JSON files for zero-dependency operation.
"""

import json
import os
import shutil
from pathlib import Path
from typing import Optional, List, Dict, Any

from .models import Prompt, Template


VAULT_DIR = ".promptforge"
PROMPTS_FILE = "prompts.json"
TEMPLATES_FILE = "templates.json"
CONFIG_FILE = "config.json"
LOG_FILE = "history.json"


class Vault:
    """Manages persistent storage for the prompt vault."""

    def __init__(self, vault_path: str = "."):
        self.vault_path = Path(vault_path) / VAULT_DIR
        self._prompts_cache: Optional[Dict[str, Prompt]] = None
        self._templates_cache: Optional[Dict[str, Template]] = None
        self._config_cache: Optional[Dict[str, Any]] = None

    @property
    def is_initialized(self) -> bool:
        return self.vault_path.exists()

    def init(self, vault_path: str = ".") -> bool:
        """Initialize a new prompt vault."""
        self.vault_path = Path(vault_path) / VAULT_DIR
        if self.is_initialized:
            return False
        self.vault_path.mkdir(parents=True, exist_ok=True)
        # Create default config
        default_config = {
            "version": "1.0.0",
            "default_category": "general",
            "default_export_format": "json",
            "auto_score": True,
            "max_versions": 50,
            "editor": os.environ.get("EDITOR", "vi"),
            "encryption_key": "",
            "color_output": True,
        }
        self._write_json(CONFIG_FILE, default_config)
        self._write_json(PROMPTS_FILE, {})
        self._write_json(TEMPLATES_FILE, {})
        self._write_json(LOG_FILE, [])
        self._prompts_cache = {}
        self._templates_cache = {}
        self._config_cache = default_config
        return True

    # --- Prompts ---

    def load_prompts(self) -> Dict[str, Prompt]:
        if self._prompts_cache is not None:
            return self._prompts_cache
        data = self._read_json(PROMPTS_FILE, {})
        prompts = {}
        for name, pdata in data.items():
            try:
                prompts[name] = Prompt.from_dict(pdata)
            except Exception:
                continue
        self._prompts_cache = prompts
        return prompts

    def save_prompts(self, prompts: Dict[str, Prompt]) -> None:
        data = {name: p.to_dict() for name, p in prompts.items()}
        self._write_json(PROMPTS_FILE, data)
        self._prompts_cache = prompts

    def get_prompt(self, name: str) -> Optional[Prompt]:
        prompts = self.load_prompts()
        # Support lookup by name or ID
        if name in prompts:
            return prompts[name]
        for p in prompts.values():
            if p.id == name:
                return p
        # Fuzzy match
        name_lower = name.lower()
        for key, p in prompts.items():
            if key.lower() == name_lower:
                return p
        return None

    def save_prompt(self, prompt: Prompt) -> None:
        prompts = self.load_prompts()
        prompts[prompt.name] = prompt
        self.save_prompts(prompts)
        self._add_log("save", prompt.name, f"Saved prompt '{prompt.name}'")

    def delete_prompt(self, name: str) -> bool:
        prompts = self.load_prompts()
        if name in prompts:
            del prompts[name]
            self.save_prompts(prompts)
            self._add_log("delete", name, f"Deleted prompt '{name}'")
            return True
        return False

    def list_prompts(self) -> List[Prompt]:
        return list(self.load_prompts().values())

    # --- Templates ---

    def load_templates(self) -> Dict[str, Template]:
        if self._templates_cache is not None:
            return self._templates_cache
        data = self._read_json(TEMPLATES_FILE, {})
        templates = {}
        for name, tdata in data.items():
            try:
                templates[name] = Template.from_dict(tdata)
            except Exception:
                continue
        self._templates_cache = templates
        return templates

    def save_template(self, template: Template) -> None:
        templates = self.load_templates()
        templates[template.name] = template
        data = {name: t.to_dict() for name, t in templates.items()}
        self._write_json(TEMPLATES_FILE, data)
        self._templates_cache = templates

    def get_template(self, name: str) -> Optional[Template]:
        templates = self.load_templates()
        return templates.get(name)

    def list_templates(self) -> List[Template]:
        return list(self.load_templates().values())

    def delete_template(self, name: str) -> bool:
        templates = self.load_templates()
        if name in templates:
            del templates[name]
            data = {n: t.to_dict() for n, t in templates.items()}
            self._write_json(TEMPLATES_FILE, data)
            self._templates_cache = templates
            return True
        return False

    # --- Config ---

    def load_config(self) -> Dict[str, Any]:
        if self._config_cache is not None:
            return self._config_cache
        config = self._read_json(CONFIG_FILE, {})
        self._config_cache = config
        return config

    def save_config(self, config: Dict[str, Any]) -> None:
        self._write_json(CONFIG_FILE, config)
        self._config_cache = config

    def get_config(self, key: str, default: Any = None) -> Any:
        config = self.load_config()
        return config.get(key, default)

    def set_config(self, key: str, value: Any) -> None:
        config = self.load_config()
        config[key] = value
        self.save_config(config)

    # --- History Log ---

    def _add_log(self, action: str, target: str, message: str) -> None:
        import time
        logs = self._read_json(LOG_FILE, [])
        logs.append({
            "action": action,
            "target": target,
            "message": message,
            "timestamp": time.time(),
        })
        # Keep last 1000 entries
        if len(logs) > 1000:
            logs = logs[-1000:]
        self._write_json(LOG_FILE, logs)

    def get_logs(self, target: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        logs = self._read_json(LOG_FILE, [])
        if target:
            logs = [l for l in logs if l.get("target") == target]
        return logs[-limit:]

    # --- Internal ---

    def _read_json(self, filename: str, default: Any = None) -> Any:
        filepath = self.vault_path / filename
        if not filepath.exists():
            return default if default is not None else {}
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return default if default is not None else {}

    def _write_json(self, filename: str, data: Any) -> None:
        filepath = self.vault_path / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

    def destroy(self) -> bool:
        """Remove the vault directory."""
        if self.is_initialized:
            shutil.rmtree(self.vault_path)
            self._prompts_cache = None
            self._templates_cache = None
            self._config_cache = None
            return True
        return False
