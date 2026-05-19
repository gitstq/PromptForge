"""
Command Handler - Routes CLI commands to appropriate handlers.
"""

import json
import os
import sys
import time
from datetime import datetime
from typing import Optional

from .models import Prompt, Template, ScoreResult
from .vault import Vault
from .scoring import ScoringEngine, compare_prompts
from .exporter import ExportEngine, ImportEngine
from .crypto import EncryptionEngine


class CommandHandler:
    """Handles all CLI command execution."""

    def __init__(self):
        self.vault = Vault()
        self.scoring = ScoringEngine()
        self.exporter = ExportEngine()
        self.importer = ImportEngine()
        self.crypto = EncryptionEngine()

    def execute(self, args):
        """Route command to appropriate handler."""
        handler = getattr(self, f"cmd_{args.command.replace('-', '_')}", None)
        if handler is None:
            print(f"❌ Unknown command: {args.command}")
            sys.exit(1)
        handler(args)

    def _ensure_vault(self):
        """Ensure vault is initialized."""
        if not self.vault.is_initialized:
            print("❌ No prompt vault found. Run 'promptforge init' first.")
            sys.exit(1)

    # ==================== INIT ====================

    def cmd_init(self, args):
        if self.vault.is_initialized:
            print("⚠️  Prompt vault already exists in this directory.")
            return
        self.vault.init(args.path)
        print("🔥 PromptForge vault initialized successfully!")
        print(f"   📁 Vault path: {self.vault.vault_path}")
        print(f"   📋 Run 'promptforge add \"your prompt\"' to create your first prompt.")

    # ==================== ADD ====================

    def cmd_add(self, args):
        self._ensure_vault()
        name = args.name or self._auto_name(args.content)
        if self.vault.get_prompt(name):
            print(f"❌ Prompt '{name}' already exists. Use 'promptforge edit {name}' to modify.")
            sys.exit(1)

        prompt = Prompt(
            name=name,
            content=args.content,
            description=args.desc or "",
            category=args.category,
            tags=[t.strip() for t in args.tags.split(",")] if args.tags else [],
            system_prompt=args.system,
        )

        # Auto-score
        score = self.scoring.score(prompt.content, prompt.system_prompt)
        prompt.score = score.to_dict()

        self.vault.save_prompt(prompt)
        print(f"✅ Prompt '{name}' added successfully!")
        print(f"   📊 Quality Score: {score.grade_color} {score.overall}/100 ({score.grade})")
        if prompt.variables:
            print(f"   🔤 Variables: {', '.join(prompt.variables)}")
        if score.suggestions:
            print(f"   💡 Top suggestion: {score.suggestions[0]}")

    def _auto_name(self, content: str) -> str:
        """Generate a name from prompt content."""
        words = content.split()[:4]
        name = "-".join(w.lower().strip(".,!?;:") for w in words if len(w) > 2)
        name = name[:40]
        # Ensure uniqueness
        base = name
        counter = 1
        while self.vault.get_prompt(name):
            name = f"{base}-{counter}"
            counter += 1
        return name

    # ==================== LIST ====================

    def cmd_list(self, args):
        self._ensure_vault()
        prompts = self.vault.list_prompts()

        # Filter
        if args.category:
            prompts = [p for p in prompts if p.category == args.category]
        if args.tags:
            filter_tags = set(t.strip() for t in args.tags.split(","))
            prompts = [p for p in prompts if filter_tags.issubset(set(p.tags))]

        # Sort
        sort_key = {
            "name": lambda p: p.name.lower(),
            "created": lambda p: p.created_at,
            "modified": lambda p: p.modified_at,
            "score": lambda p: p.score.get("overall", 0) if p.score else 0,
        }.get(args.sort, lambda p: p.modified_at)
        prompts.sort(key=sort_key, reverse=(args.sort != "name"))

        if not prompts:
            print("📭 No prompts found.")
            return

        if args.format == "json":
            data = [p.to_dict() for p in prompts]
            print(json.dumps(data, indent=2, ensure_ascii=False))
            return

        if args.format == "compact":
            for p in prompts:
                score_str = f"{p.score['overall']}" if p.score else "N/A"
                print(f"{p.name} | {p.category} | ⭐{score_str} | {p.description[:50]}")
            return

        # Table format
        print(f"\n{'Name':<25} {'Category':<12} {'Score':<8} {'Vars':<8} {'Tags':<15} {'Modified'}")
        print("─" * 95)
        for p in prompts:
            score_str = f"{p.score['overall']}/{p.score.get('grade', '')}" if p.score else "N/A"
            vars_str = ", ".join(p.variables[:3]) if p.variables else "-"
            if len(p.variables) > 3:
                vars_str += f" +{len(p.variables)-3}"
            tags_str = ", ".join(p.tags[:2]) if p.tags else "-"
            if len(p.tags) > 2:
                tags_str += f" +{len(p.tags)-2}"
            print(f"{p.name:<25} {p.category:<12} {score_str:<8} {vars_str:<8} {tags_str:<15} {p.modified_str}")
        print(f"\n📊 Total: {len(prompts)} prompts\n")

    # ==================== SHOW ====================

    def cmd_show(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        if args.raw:
            print(prompt.content)
            return

        if args.version:
            ver = prompt.get_version(args.version)
            if not ver:
                print(f"❌ Version {args.version} not found.")
                sys.exit(1)
            print(f"📄 Version {ver.version} ({ver.time_str})")
            if ver.change_note:
                print(f"   Note: {ver.change_note}")
            print(f"\n{ver.content}")
            return

        # Full details
        print(f"{'='*60}")
        print(f"📝 {prompt.name}")
        print(f"{'='*60}")
        if prompt.description:
            print(f"📌 Description: {prompt.description}")
        print(f"📂 Category: {prompt.category}")
        print(f"🏷️  Tags: {', '.join(prompt.tags) if prompt.tags else 'None'}")
        print(f"📊 Score: {prompt.score['overall']}/100 ({prompt.score.get('grade', 'N/A')})" if prompt.score else "📊 Score: Not scored")
        print(f"📄 Version: {prompt.current_version}/{len(prompt.versions)}")
        print(f"🔤 Variables: {', '.join(prompt.variables) if prompt.variables else 'None'}")
        print(f"📏 Words: {prompt.word_count} | Characters: {prompt.char_count}")
        print(f"📅 Created: {prompt.created_str} | Modified: {prompt.modified_str}")

        if prompt.system_prompt:
            print(f"\n🔧 System Prompt:")
            print(f"{'─'*40}")
            print(prompt.system_prompt)

        print(f"\n📋 Content:")
        print(f"{'─'*40}")
        print(prompt.content)

        if args.variables and prompt.variables:
            print(f"\n🔤 Extracted Variables:")
            for var in prompt.variables:
                print(f"   {{{{{var}}}}}")

    # ==================== EDIT ====================

    def cmd_edit(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        changes = []
        if args.content:
            prompt.add_version(args.content, note="Content updated")
            changes.append("content")
        if args.desc is not None:
            prompt.description = args.desc
            changes.append("description")
        if args.rename:
            old_name = prompt.name
            self.vault.delete_prompt(old_name)
            prompt.name = args.rename
            changes.append(f"name ({old_name} → {args.rename})")
        if args.system is not None:
            prompt.system_prompt = args.system
            changes.append("system prompt")
        if args.category:
            prompt.category = args.category
            changes.append("category")

        if not changes:
            print("⚠️  No changes specified.")
            return

        # Re-score
        score = self.scoring.score(prompt.content, prompt.system_prompt)
        prompt.score = score.to_dict()
        prompt.modified_at = time.time()

        self.vault.save_prompt(prompt)
        print(f"✅ Prompt '{prompt.name}' updated!")
        print(f"   📝 Changed: {', '.join(changes)}")
        print(f"   📊 New Score: {score.grade_color} {score.overall}/100 ({score.grade})")
        print(f"   📄 Version: {prompt.current_version}")

    # ==================== DELETE ====================

    def cmd_delete(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        if not args.force:
            confirm = input(f"⚠️  Delete prompt '{args.name}'? [y/N] ").strip().lower()
            if confirm != "y":
                print("Cancelled.")
                return

        self.vault.delete_prompt(args.name)
        print(f"🗑️  Prompt '{args.name}' deleted.")

    # ==================== TEST (A/B) ====================

    def cmd_test(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        variants = [prompt.content]
        if args.variants:
            variants.extend(args.variants)
        else:
            print("⚠️  No variants provided. Testing current prompt only.")
            print("   Usage: promptforge test my-prompt -v \"variant1\" \"variant2\"")

        print(f"🧪 A/B Test: {len(variants)} variant(s)\n")

        results = compare_prompts(variants, args.metric)

        if args.json:
            output = []
            for rank, content, score in results:
                output.append({
                    "rank": rank,
                    "score": score.to_dict(),
                    "content_preview": content[:100] + "..." if len(content) > 100 else content,
                })
            print(json.dumps(output, indent=2, ensure_ascii=False))
            return

        print(f"{'Rank':<6} {'Score':<10} {'Grade':<6} {'Clarity':<10} {'Specific':<10} {'Structure':<10} {'Action':<10} {'Context':<10}")
        print("─" * 82)
        for rank, content, score in results:
            print(f"#{rank:<5} {score.overall:<10} {score.grade:<6} {score.clarity:<10} {score.specificity:<10} {score.structure:<10} {score.actionability:<10} {score.context_richness:<10}")
            preview = content[:80].replace("\n", " ")
            print(f"       \"{preview}{'...' if len(content) > 80 else ''}\"")
            print()

        best = results[0]
        print(f"🏆 Best variant: #{best[0]} (Score: {best[2].overall}/100)")

    # ==================== SCORE ====================

    def cmd_score(self, args):
        if args.raw:
            result = self.scoring.score(args.name)
        else:
            self._ensure_vault()
            prompt = self.vault.get_prompt(args.name)
            if not prompt:
                print(f"❌ Prompt '{args.name}' not found.")
                sys.exit(1)
            result = self.scoring.score(prompt.content, prompt.system_prompt)
            # Update stored score
            prompt.score = result.to_dict()
            self.vault.save_prompt(prompt)

        if args.json:
            print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
            return

        print(f"\n{'='*50}")
        print(f"📊 Prompt Quality Analysis")
        print(f"{'='*50}")
        print(f"\n   Overall Score: {result.grade_color} {result.overall}/100 (Grade: {result.grade})")
        print(f"\n   📈 Dimension Breakdown:")
        print(f"   {'─'*40}")
        bar_width = 30
        dimensions = [
            ("Clarity", result.clarity),
            ("Specificity", result.specificity),
            ("Structure", result.structure),
            ("Actionability", result.actionability),
            ("Context", result.context_richness),
        ]
        for dim_name, value in dimensions:
            filled = int(value / 100 * bar_width)
            bar = "█" * filled + "░" * (bar_width - filled)
            print(f"   {dim_name:<15} {bar} {value:.1f}")

        if result.strengths:
            print(f"\n   💪 Strengths:")
            for s in result.strengths:
                print(f"   {s}")

        if result.suggestions:
            print(f"\n   💡 Suggestions:")
            for s in result.suggestions:
                print(f"   {s}")
        print()

    # ==================== OPTIMIZE ====================

    def cmd_optimize(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        result = self.scoring.score(prompt.content, prompt.system_prompt)

        if args.json:
            print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
            return

        print(f"\n{'='*60}")
        print(f"🔧 Optimization Report: {prompt.name}")
        print(f"{'='*60}")
        print(f"\n📊 Current Score: {result.grade_color} {result.overall}/100 ({result.grade})")

        if result.overall >= 80:
            print(f"\n✅ This prompt is already well-optimized!")
            print(f"   Minor tweaks could push it even higher.")
        elif result.overall >= 60:
            print(f"\n🟡 This prompt has room for improvement.")
        else:
            print(f"\n🔴 This prompt needs significant improvement.")

        print(f"\n📋 Optimization Checklist:")
        print(f"{'─'*50}")

        # Generate specific optimization recommendations
        recommendations = []
        text = prompt.content.lower()
        words = prompt.content.split()

        # Length check
        if len(words) < 20:
            recommendations.append(("Expand prompt length", "Add more context, examples, and specific instructions", "high"))
        elif len(words) > 800:
            recommendations.append(("Reduce prompt length", "Break into smaller, focused prompts or remove redundancy", "medium"))

        # Structure check
        if not any(c in prompt.content for c in ['\n\n', '\n1.', '\n-', '\n*']):
            recommendations.append(("Add structure", "Use paragraphs, numbered steps, or bullet points", "high"))

        # Role check
        if not any(w in text for w in ["you are", "act as", "role", "persona"]):
            recommendations.append(("Add role definition", "Start with 'You are a [role]...' to set context", "medium"))

        # Output format
        if not any(w in text for w in ["format", "output", "json", "markdown", "table", "list"]):
            recommendations.append(("Specify output format", "Define expected output format (JSON, Markdown, etc.)", "high"))

        # Examples
        if not any(w in text for w in ["example", "e.g.", "for instance", "such as"]):
            recommendations.append(("Add examples", "Include input/output examples for clarity", "medium"))

        # Constraints
        if not any(w in text for w in ["don't", "do not", "never", "avoid", "must", "should"]):
            recommendations.append(("Add constraints", "Specify what to avoid or boundaries to respect", "low"))

        # Variables
        if prompt.variables and "{{" in prompt.content:
            recommendations.append(("Document variables", f"Variables found: {', '.join(prompt.variables)} - consider documenting them", "low"))

        # Action verb
        if words and words[0].lower() not in ScoringEngine.ACTION_VERBS:
            recommendations.append(("Start with action verb", f"Begin with a clear action verb (e.g., Write, Analyze, Create)", "medium"))

        if not recommendations:
            recommendations.append(("Fine-tune wording", "Consider minor wording improvements for clarity", "low"))

        priority_colors = {"high": "🔴", "medium": "🟡", "low": "🟢"}
        for i, (title, desc, priority) in enumerate(recommendations, 1):
            color = priority_colors.get(priority, "⚪")
            print(f"   {color} {i}. {title}")
            print(f"      → {desc}")

        print(f"\n💡 Quick optimization template:")
        print(f"{'─'*50}")
        optimized_parts = []
        if not any(w in text for w in ["you are", "act as"]):
            optimized_parts.append("[Add: You are a ... expert]")
        optimized_parts.append(prompt.content[:200] + ("..." if len(prompt.content) > 200 else ""))
        if not any(w in text for w in ["format", "output"]):
            optimized_parts.append("\n[Add: Output format: ...]")
        if not any(w in text for w in ["example", "e.g."]):
            optimized_parts.append("\n[Add: Example: ...]")
        print("\n".join(optimized_parts))

    # ==================== EXPORT ====================

    def cmd_export(self, args):
        self._ensure_vault()
        if args.name.lower() == "all":
            prompts = self.vault.load_prompts()
            output = self.exporter.export_prompts(prompts, args.format, args.include_meta)
        else:
            prompt = self.vault.get_prompt(args.name)
            if not prompt:
                print(f"❌ Prompt '{args.name}' not found.")
                sys.exit(1)
            output = self.exporter.export_prompt(prompt, args.format, args.include_meta)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
            print(f"✅ Exported to {args.output}")
        else:
            print(output)

    # ==================== IMPORT ====================

    def cmd_import(self, args):
        self._ensure_vault()
        if not os.path.exists(args.file):
            print(f"❌ File not found: {args.file}")
            sys.exit(1)

        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()

        importers = {
            "json": self.importer.import_json,
            "markdown": self.importer.import_markdown,
            "env": self.importer.import_env,
        }
        importer = importers.get(args.format, self.importer.import_json)

        try:
            prompts_data = importer(content)
        except Exception as e:
            print(f"❌ Import failed: {e}")
            sys.exit(1)

        if not prompts_data:
            print("⚠️  No prompts found in file.")
            return

        imported = 0
        skipped = 0
        for pdata in prompts_data:
            name = pdata.get("name", "")
            if not name or not pdata.get("content"):
                skipped += 1
                continue

            existing = self.vault.get_prompt(name)
            if existing and not args.merge:
                skipped += 1
                continue

            prompt = Prompt(
                name=name,
                content=pdata["content"],
                description=pdata.get("description", ""),
                category=pdata.get("category", args.category or "general"),
                tags=pdata.get("tags", []),
                system_prompt=pdata.get("system_prompt"),
            )

            # Auto-score
            score = self.scoring.score(prompt.content, prompt.system_prompt)
            prompt.score = score.to_dict()

            self.vault.save_prompt(prompt)
            imported += 1

        print(f"✅ Imported {imported} prompt(s), skipped {skipped}")

    # ==================== SEARCH ====================

    def cmd_search(self, args):
        self._ensure_vault()
        prompts = self.vault.list_prompts()
        query = args.query.lower()

        results = []
        for p in prompts:
            match = False
            # Search name and description
            if query in p.name.lower() or query in p.description.lower():
                match = True
            # Search tags
            if any(query in t.lower() for t in p.tags):
                match = True
            # Search content if requested
            if args.content and query in p.content.lower():
                match = True
            # Filter by category
            if args.category and p.category != args.category:
                match = False
            # Filter by tags
            if args.tags:
                filter_tags = set(t.strip() for t in args.tags.split(","))
                if not filter_tags.issubset(set(p.tags)):
                    match = False
            if match:
                results.append(p)

        if not results:
            print(f"📭 No prompts matching '{args.query}'")
            return

        print(f"🔍 Found {len(results)} result(s) for '{args.query}':\n")
        for p in results:
            score_str = f"{p.score['overall']}" if p.score else "N/A"
            desc = p.description[:60] if p.description else p.content[:60].replace("\n", " ")
            print(f"   📝 {p.name} | ⭐{score_str} | {desc}...")

    # ==================== TAG ====================

    def cmd_tag(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        if args.set:
            prompt.tags = [t.strip() for t in args.tags.split(",")]
        else:
            for tag in args.tags.split(","):
                tag = tag.strip()
                if tag.startswith("+"):
                    t = tag[1:]
                    if t not in prompt.tags:
                        prompt.tags.append(t)
                elif tag.startswith("-"):
                    t = tag[1:]
                    if t in prompt.tags:
                        prompt.tags.remove(t)
                else:
                    if tag not in prompt.tags:
                        prompt.tags.append(tag)

        prompt.modified_at = time.time()
        self.vault.save_prompt(prompt)
        print(f"🏷️  Tags for '{prompt.name}': {', '.join(prompt.tags) if prompt.tags else 'None'}")

    # ==================== LOG ====================

    def cmd_log(self, args):
        self._ensure_vault()
        logs = self.vault.get_logs(target=args.name, limit=args.limit)

        if not logs:
            print("📭 No history found.")
            return

        if args.json:
            print(json.dumps(logs, indent=2, ensure_ascii=False))
            return

        print(f"\n📜 Prompt History\n")
        for log in reversed(logs):
            ts = datetime.fromtimestamp(log["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
            action = log["action"].upper()
            target = log["target"]
            msg = log["message"]
            print(f"   [{ts}] {action:<8} {target:<25} {msg}")

    # ==================== DIFF ====================

    def cmd_diff(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        from_ver = args.from_ver or (prompt.current_version - 1)
        to_ver = args.to_ver or prompt.current_version

        v_from = prompt.get_version(from_ver)
        v_to = prompt.get_version(to_ver)

        if not v_from:
            print(f"❌ Version {from_ver} not found.")
            sys.exit(1)
        if not v_to:
            print(f"❌ Version {to_ver} not found.")
            sys.exit(1)

        print(f"\n📝 Diff: {prompt.name} (v{from_ver} → v{to_ver})\n")

        from_lines = v_from.content.splitlines()
        to_lines = v_to.content.splitlines()

        # Simple unified diff
        import difflib
        diff = difflib.unified_diff(
            from_lines, to_lines,
            fromfile=f"v{from_ver} ({v_from.time_str})",
            tofile=f"v{to_ver} ({v_to.time_str})",
            lineterm="",
        )
        for line in diff:
            if line.startswith("+") and not line.startswith("+++"):
                print(f"\033[92m{line}\033[0m")
            elif line.startswith("-") and not line.startswith("---"):
                print(f"\033[91m{line}\033[0m")
            else:
                print(line)

    # ==================== ROLLBACK ====================

    def cmd_rollback(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        if prompt.rollback(args.version):
            # Re-score
            score = self.scoring.score(prompt.content, prompt.system_prompt)
            prompt.score = score.to_dict()
            self.vault.save_prompt(prompt)
            print(f"⏪ Rolled back '{prompt.name}' to version {args.version}")
            print(f"   📊 Score: {score.overall}/100 ({score.grade})")
        else:
            print(f"❌ Version {args.version} not found.")

    # ==================== TEMPLATE ====================

    def cmd_template(self, args):
        self._ensure_vault()
        if not args.tpl_command:
            print("⚠️  Specify a template subcommand: create, list, render")
            return

        if args.tpl_command == "create":
            template = Template(
                name=args.name,
                content=args.content,
            )
            self.vault.save_template(template)
            print(f"✅ Template '{args.name}' created!")
            if template.variables:
                print(f"   🔤 Variables: {', '.join(template.variables)}")

        elif args.tpl_command == "list":
            templates = self.vault.list_templates()
            if not templates:
                print("📭 No templates found.")
                return
            print(f"\n📋 Templates ({len(templates)}):\n")
            for t in templates:
                vars_str = ", ".join(t.variables) if t.variables else "-"
                print(f"   📝 {t.name:<20} Variables: {vars_str}")

        elif args.tpl_command == "render":
            template = self.vault.get_template(args.name)
            if not template:
                print(f"❌ Template '{args.name}' not found.")
                sys.exit(1)
            variables = {}
            if args.vars:
                for v in args.vars:
                    if "=" in v:
                        k, val = v.split("=", 1)
                        variables[k.strip()] = val.strip()
            result = template.render(variables)
            print(result)

    # ==================== STATS ====================

    def cmd_stats(self, args):
        self._ensure_vault()
        prompts = self.vault.list_prompts()
        templates = self.vault.list_templates()

        if args.json:
            stats = {
                "total_prompts": len(prompts),
                "total_templates": len(templates),
                "categories": {},
                "avg_score": 0,
                "total_versions": sum(len(p.versions) for p in prompts),
                "total_words": sum(p.word_count for p in prompts),
            }
            # Category breakdown
            for p in prompts:
                cat = p.category
                stats["categories"][cat] = stats["categories"].get(cat, 0) + 1
            # Average score
            scored = [p.score["overall"] for p in prompts if p.score]
            stats["avg_score"] = round(sum(scored) / len(scored), 1) if scored else 0
            print(json.dumps(stats, indent=2, ensure_ascii=False))
            return

        print(f"\n{'='*50}")
        print(f"📊 PromptForge Vault Statistics")
        print(f"{'='*50}")
        print(f"\n   📝 Total Prompts: {len(prompts)}")
        print(f"   📋 Total Templates: {len(templates)}")
        print(f"   📄 Total Versions: {sum(len(p.versions) for p in prompts)}")
        print(f"   📏 Total Words: {sum(p.word_count for p in prompts)}")

        # Category breakdown
        categories = {}
        for p in prompts:
            categories[p.category] = categories.get(p.category, 0) + 1
        if categories:
            print(f"\n   📂 Categories:")
            for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
                bar = "█" * count
                print(f"      {cat:<20} {bar} ({count})")

        # Score distribution
        scored = [p.score["overall"] for p in prompts if p.score]
        if scored:
            avg = sum(scored) / len(scored)
            print(f"\n   📈 Score Distribution:")
            print(f"      Average: {avg:.1f}")
            print(f"      Highest: {max(scored)}")
            print(f"      Lowest: {min(scored)}")
            # Grade distribution
            grades = {}
            for p in prompts:
                if p.score:
                    g = p.score.get("grade", "N/A")
                    grades[g] = grades.get(g, 0) + 1
            for g in ["A+", "A", "B", "C", "D", "F"]:
                if g in grades:
                    print(f"      {g}: {grades[g]}")

        # Tags
        all_tags = {}
        for p in prompts:
            for t in p.tags:
                all_tags[t] = all_tags.get(t, 0) + 1
        if all_tags:
            top_tags = sorted(all_tags.items(), key=lambda x: -x[1])[:5]
            print(f"\n   🏷️  Top Tags: {', '.join(f'{t}({c})' for t, c in top_tags)}")
        print()

    # ==================== CONFIG ====================

    def cmd_config(self, args):
        self._ensure_vault()

        if args.reset:
            self.vault.destroy()
            self.vault.init()
            print("✅ Configuration reset to defaults.")
            return

        if args.list or (not args.key and not args.value):
            config = self.vault.load_config()
            print(f"\n⚙️  PromptForge Configuration\n")
            for key, value in config.items():
                if key == "encryption_key" and value:
                    value = "***" + value[-4:] if len(value) > 4 else "***"
                print(f"   {key:<25} = {value}")
            return

        if args.key and args.value is not None:
            self.vault.set_config(args.key, args.value)
            print(f"✅ Set {args.key} = {args.value}")
        elif args.key:
            value = self.vault.get_config(args.key)
            print(f"{args.key} = {value}")

    # ==================== ENCRYPT / DECRYPT ====================

    def cmd_encrypt(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        key = args.key or self.vault.get_config("encryption_key", "")
        if not key:
            print("❌ No encryption key provided. Use --key or set in config.")
            sys.exit(1)

        prompt.content = self.crypto.encrypt(prompt.content, key)
        if prompt.system_prompt:
            prompt.system_prompt = self.crypto.encrypt(prompt.system_prompt, key)
        prompt.encrypted = True
        prompt.modified_at = time.time()
        self.vault.save_prompt(prompt)
        print(f"🔐 Prompt '{args.name}' encrypted successfully.")

    def cmd_decrypt(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        key = args.key or self.vault.get_config("encryption_key", "")
        if not key:
            print("❌ No decryption key provided. Use --key or set in config.")
            sys.exit(1)

        try:
            prompt.content = self.crypto.decrypt(prompt.content, key)
            if prompt.system_prompt:
                prompt.system_prompt = self.crypto.decrypt(prompt.system_prompt, key)
            prompt.encrypted = False
            prompt.modified_at = time.time()
            self.vault.save_prompt(prompt)
            print(f"🔓 Prompt '{args.name}' decrypted successfully.")
        except ValueError as e:
            print(f"❌ {e}")

    # ==================== RENDER ====================

    def cmd_render(self, args):
        self._ensure_vault()
        prompt = self.vault.get_prompt(args.name)
        if not prompt:
            print(f"❌ Prompt '{args.name}' not found.")
            sys.exit(1)

        variables = {}
        if args.vars:
            for v in args.vars:
                if "=" in v:
                    k, val = v.split("=", 1)
                    variables[k.strip()] = val.strip()

        # Check for missing variables
        missing = [v for v in prompt.variables if v not in variables]
        if missing:
            print(f"⚠️  Missing variables: {', '.join(missing)}")
            for var in missing:
                value = input(f"   {var} = ").strip()
                if value:
                    variables[var] = value

        result = prompt.render(variables)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(result)
            print(f"✅ Rendered prompt saved to {args.output}")
        else:
            print(result)
