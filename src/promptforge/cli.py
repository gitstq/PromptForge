#!/usr/bin/env python3
"""
PromptForge CLI - Main entry point
Lightweight AI Prompt Template Management & Optimization Engine

Usage:
    promptforge init                  Initialize with built-in templates
    promptforge list                  List all templates
    promptforge add                   Create a new template
    promptforge show <id|name>        Show template details
    promptforge edit <id|name>        Edit a template
    promptforge delete <id|name>      Delete a template
    promptforge search <query>        Search templates
    promptforge analyze <id|name>     Analyze template quality
    promptforge optimize <id|name>    Optimize a template
    promptforge render <id|name>      Render template with variables
    promptforge categories            List all categories
    promptforge tags                  List all tags
    promptforge stats                 Show statistics dashboard
    promptforge export <file>         Export templates (json/markdown/yaml)
    promptforge import <file>         Import templates
    promptforge backup                Create backup
    promptforge restore <file>        Restore from backup
    promptforge builtin               List built-in templates
    promptforge install <name>        Install a built-in template
    promptforge version               Show version info
"""

import sys
import os
import argparse
import json

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from promptforge.models import PromptTemplate
from promptforge.storage import StorageEngine
from promptforge.analyzer import PromptAnalyzer
from promptforge.optimizer import PromptOptimizer
from promptforge.tui import TerminalUI, Colors
from promptforge.library import get_builtin_templates, get_builtin_template_names, BUILTIN_TEMPLATES


def cmd_init(args):
    """Initialize PromptForge with built-in templates."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    existing = storage.count()
    if existing > 0:
        if not ui.prompt_confirm(f"Found {existing} existing templates. Add built-in templates alongside?", default=True):
            ui.print_info("Initialization cancelled.")
            return

    templates = get_builtin_templates()
    installed = 0

    for template in templates:
        # Check if template with same name exists
        existing_t = storage.get_template_by_name(template.name)
        if existing_t:
            continue
        storage.save_template(template)
        installed += 1

    ui.print_success(f"Initialized PromptForge with {installed} built-in templates!")
    ui.print_info(f"Data directory: {storage.data_dir}")
    ui.print_info("Run 'promptforge list' to see all templates.")


def cmd_list(args):
    """List all templates."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    templates = storage.list_templates(
        category=args.category,
        tag=args.tag,
        sort_by=args.sort,
        limit=args.limit,
    )

    if not templates:
        ui.print_info("No templates found. Run 'promptforge init' to get started.")
        return

    ui.print_header(f"Templates ({len(templates)})")

    headers = ["ID", "Name", "Category", "Tags", "Version", "Updated"]
    rows = []
    for t in templates:
        tags = ", ".join(t.tags[:2]) + ("..." if len(t.tags) > 2 else "") if t.tags else "-"
        updated = t.updated_at[:10] if t.updated_at else "-"
        rows.append([
            t.id,
            t.name[:25],
            t.category[:12],
            tags[:20],
            f"v{t.version}",
            updated,
        ])

    ui.print_table(headers, rows)


def cmd_add(args):
    """Create a new template."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    ui.print_header("Create New Template")

    name = ui.prompt_input("Template name")
    if not name:
        ui.print_error("Template name is required.")
        return

    description = ui.prompt_input("Description")
    category = ui.prompt_input("Category", "general")
    tags_str = ui.prompt_input("Tags (comma-separated)", "")
    tags = [t.strip() for t in tags_str.split(",") if t.strip()]

    ui.print_info("Enter template content (Ctrl+D or empty line to finish):")
    content_lines = []
    try:
        while True:
            line = input("    ")
            if not line:
                break
            content_lines.append(line)
    except EOFError:
        pass

    content = "\n".join(content_lines)
    if not content:
        ui.print_error("Template content is required.")
        return

    template = PromptTemplate(
        name=name,
        content=content,
        description=description,
        category=category,
        tags=tags,
    )

    # Extract and show detected variables
    variables = template.extract_variables()
    if variables:
        ui.print_info(f"Detected variables: {', '.join(variables)}")

    template_id = storage.save_template(template)
    ui.print_success(f"Template '{name}' created with ID: {template_id}")


def cmd_show(args):
    """Show template details."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    template = _find_template(storage, args.identifier)
    if not template:
        ui.print_error(f"Template not found: {args.identifier}")
        return

    ui.print_header(f"Template: {template.name}")

    ui.print_kv("ID", template.id)
    ui.print_kv("Description", template.description or "None")
    ui.print_kv("Category", template.category)
    ui.print_kv("Tags", ", ".join(template.tags) if template.tags else "None")
    ui.print_kv("Version", str(template.version))
    ui.print_kv("Usage Count", str(template.usage_count))
    ui.print_kv("Rating", str(template.rating))
    ui.print_kv("Created", template.created_at)
    ui.print_kv("Updated", template.updated_at)

    variables = template.extract_variables()
    if variables:
        ui.print_kv("Variables", ", ".join(f"{{{v}}}" for v in variables))

    ui.print_subheader("Content")
    print()
    for line in template.content.split("\n"):
        print(f"    {line}")


def cmd_edit(args):
    """Edit a template."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    template = _find_template(storage, args.identifier)
    if not template:
        ui.print_error(f"Template not found: {args.identifier}")
        return

    ui.print_header(f"Edit Template: {template.name}")
    ui.print_info("Leave blank to keep current value.")

    new_name = ui.prompt_input("Name", template.name)
    new_desc = ui.prompt_input("Description", template.description)
    new_category = ui.prompt_input("Category", template.category)
    new_tags = ui.prompt_input("Tags (comma-separated)", ", ".join(template.tags))

    if new_name != template.name:
        template.name = new_name
    if new_desc != template.description:
        template.description = new_desc
    if new_category != template.category:
        template.category = new_category

    new_tags_list = [t.strip() for t in new_tags.split(",") if t.strip()]
    template.tags = new_tags_list

    if args.content:
        ui.print_info("Enter new content (Ctrl+D or empty line to finish):")
        content_lines = []
        try:
            while True:
                line = input("    ")
                if not line:
                    break
                content_lines.append(line)
        except EOFError:
            pass
        new_content = "\n".join(content_lines)
        if new_content:
            template.update_content(new_content)

    storage.update_template(template)
    ui.print_success(f"Template '{template.name}' updated (v{template.version}).")


def cmd_delete(args):
    """Delete a template."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    template = _find_template(storage, args.identifier)
    if not template:
        ui.print_error(f"Template not found: {args.identifier}")
        return

    if not args.force:
        if not ui.prompt_confirm(f"Delete template '{template.name}'?", default=False):
            ui.print_info("Deletion cancelled.")
            return

    if storage.delete_template(template.id):
        ui.print_success(f"Template '{template.name}' deleted.")
    else:
        ui.print_error("Failed to delete template.")


def cmd_search(args):
    """Search templates."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    results = storage.search_templates(args.query)

    if not results:
        ui.print_info(f"No templates matching '{args.query}'.")
        return

    ui.print_header(f"Search Results ({len(results)})")

    headers = ["ID", "Name", "Category", "Match"]
    rows = []
    for t in results:
        # Show context of match
        query_lower = args.query.lower()
        searchable = f"{t.name} {t.description} {t.content}".lower()
        idx = searchable.find(query_lower)
        context = ""
        if idx >= 0:
            start = max(0, idx - 20)
            end = min(len(searchable), idx + len(args.query) + 20)
            context = searchable[start:end]
            if start > 0:
                context = "..." + context
            if end < len(searchable):
                context = context + "..."

        rows.append([
            t.id,
            t.name[:25],
            t.category[:12],
            context[:35],
        ])

    ui.print_table(headers, rows)


def cmd_analyze(args):
    """Analyze template quality."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)
    analyzer = PromptAnalyzer()

    template = _find_template(storage, args.identifier)
    if not template:
        ui.print_error(f"Template not found: {args.identifier}")
        return

    analysis = analyzer.analyze(template)
    ui.print_analysis_report(analysis)


def cmd_optimize(args):
    """Optimize a template."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)
    optimizer = PromptOptimizer()

    template = _find_template(storage, args.identifier)
    if not template:
        ui.print_error(f"Template not found: {args.identifier}")
        return

    ui.print_header(f"Optimizing: {template.name}")

    result = optimizer.optimize(template)

    if result["has_changes"]:
        ui.print_success(f"Applied {len(result['changes'])} optimizations:")
        for change in result["changes"]:
            icon = {
                "substitution": "✏️",
                "cleanup": "🧹",
            }.get(change["type"], "🔧")
            print(f"    {icon} {change['description']}")

        ui.print_subheader("Optimized Content")
        print()
        for line in result["optimized"].split("\n"):
            print(f"    {line}")

        if result["structure_suggestions"]:
            ui.print_subheader("Structure Suggestions")
            for s in result["structure_suggestions"]:
                priority_color = {
                    "high": Colors.RED,
                    "medium": Colors.YELLOW,
                    "low": Colors.BLUE,
                }.get(s["priority"], Colors.WHITE)
                print(f"    [{ui.colored(s['priority'].upper(), priority_color)}] {s['message']}")

        ui.print_subheader("Metrics")
        metrics = result["metrics"]
        ui.print_kv("Word Reduction", f"{metrics['word_reduction']} words ({metrics['reduction_percentage']}%)")

        if args.apply:
            template.update_content(result["optimized"])
            storage.update_template(template)
            ui.print_success(f"Template updated to v{template.version}.")
    else:
        ui.print_info("No optimizations needed - prompt is already well-structured!")


def cmd_render(args):
    """Render a template with variable values."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    template = _find_template(storage, args.identifier)
    if not template:
        ui.print_error(f"Template not found: {args.identifier}")
        return

    variables = template.extract_variables()
    if not variables:
        ui.print_info("No variables found. Template content:")
        print()
        print(template.content)
        return

    ui.print_header(f"Render: {template.name}")
    ui.print_info(f"Variables: {', '.join(variables)}")

    values = {}
    for var in variables:
        default = template.variables.get(var, "")
        value = ui.prompt_input(f"  {var}", default)
        values[var] = value

    rendered = template.render(values)

    ui.print_subheader("Rendered Output")
    print()
    print(rendered)

    # Copy to clipboard hint
    if args.copy:
        try:
            import subprocess
            process = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
            process.communicate(rendered.encode('utf-8'))
            ui.print_success("Copied to clipboard!")
        except Exception:
            ui.print_info("Could not copy to clipboard (not supported on this platform).")


def cmd_categories(args):
    """List all categories."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    categories = storage.get_all_categories()
    if not categories:
        ui.print_info("No categories found.")
        return

    ui.print_header("Categories")
    for cat in categories:
        count = len(storage.list_templates(category=cat))
        print(f"  {ui.emoji('folder')} {cat} ({count} templates)")


def cmd_tags(args):
    """List all tags."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    tags = storage.get_all_tags()
    if not tags:
        ui.print_info("No tags found.")
        return

    ui.print_header("Tags")
    for tag in tags:
        count = len(storage.list_templates(tag=tag))
        print(f"  {ui.emoji('tag')} {tag} ({count} templates)")


def cmd_stats(args):
    """Show statistics dashboard."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    stats = storage.get_stats()
    ui.print_stats_dashboard(stats)


def cmd_export(args):
    """Export templates to file."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    fmt = args.format or "json"
    filepath = args.filepath

    if not filepath:
        filepath = f"promptforge_export_{args.format or 'json'}.{fmt}"

    try:
        count, path = storage.export_templates(filepath, fmt)
        ui.print_success(f"Exported {count} templates to {path}")
    except Exception as e:
        ui.print_error(f"Export failed: {e}")


def cmd_import(args):
    """Import templates from file."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    fmt = args.format or "json"
    overwrite = args.overwrite

    try:
        count = storage.import_templates(args.filepath, fmt, overwrite)
        ui.print_success(f"Imported {count} templates from {args.filepath}")
    except Exception as e:
        ui.print_error(f"Import failed: {e}")


def cmd_backup(args):
    """Create a backup."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    path = storage.backup()
    ui.print_success(f"Backup created: {path}")


def cmd_restore(args):
    """Restore from backup."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    if not ui.prompt_confirm("This will replace all current templates. Continue?", default=False):
        ui.print_info("Restore cancelled.")
        return

    try:
        count = storage.restore(args.filepath)
        ui.print_success(f"Restored {count} templates from {args.filepath}")
    except Exception as e:
        ui.print_error(f"Restore failed: {e}")


def cmd_builtin(args):
    """List built-in templates."""
    ui = TerminalUI()
    templates = get_builtin_templates()

    ui.print_header(f"Built-in Templates ({len(templates)})")

    headers = ["Name", "Category", "Tags", "Description"]
    rows = []
    for t in templates:
        desc = t.description[:40] + ("..." if len(t.description) > 40 else "")
        tags = ", ".join(t.tags[:2]) + ("..." if len(t.tags) > 2 else "")
        rows.append([
            t.name[:25],
            t.category[:12],
            tags[:20],
            desc,
        ])

    ui.print_table(headers, rows)


def cmd_install(args):
    """Install a built-in template."""
    ui = TerminalUI()
    storage = StorageEngine(args.data_dir)

    # Find template by name (fuzzy match)
    builtin = get_builtin_templates()
    matched = None

    for t in builtin:
        if args.name.lower() == t.name.lower():
            matched = t
            break

    if not matched:
        # Try partial match
        for t in builtin:
            if args.name.lower() in t.name.lower():
                matched = t
                break

    if not matched:
        ui.print_error(f"Built-in template not found: {args.name}")
        ui.print_info("Run 'promptforge builtin' to see available templates.")
        return

    # Check if already exists
    existing = storage.get_template_by_name(matched.name)
    if existing:
        if not ui.prompt_confirm(f"Template '{matched.name}' already exists. Overwrite?", default=False):
            ui.print_info("Installation cancelled.")
            return
        storage.delete_template(existing.id)

    template_id = storage.save_template(matched)
    ui.print_success(f"Installed '{matched.name}' (ID: {template_id})")


def cmd_version(args):
    """Show version info."""
    from promptforge import __version__
    ui = TerminalUI()
    ui.print_banner()
    ui.print_kv("Version", __version__)
    ui.print_kv("Python", sys.version.split()[0])
    ui.print_kv("Data Dir", StorageEngine(args.data_dir).data_dir)


def _find_template(storage: StorageEngine, identifier: str) -> PromptTemplate:
    """Find a template by ID or name."""
    # Try ID first
    template = storage.get_template(identifier)
    if template:
        return template

    # Try exact name match
    template = storage.get_template_by_name(identifier)
    if template:
        return template

    # Try partial name match
    templates = storage.search_templates(identifier)
    if len(templates) == 1:
        return templates[0]
    elif len(templates) > 1:
        return templates[0]

    return None


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="promptforge",
        description="⚡ PromptForge - Lightweight AI Prompt Template Management & Optimization Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument("--data-dir", "-d", default=None, help="Custom data directory")
    parser.add_argument("--version", "-v", action="store_true", help="Show version")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # init
    sub_init = subparsers.add_parser("init", help="Initialize with built-in templates")
    sub_init.set_defaults(func=cmd_init)

    # list
    sub_list = subparsers.add_parser("list", help="List all templates")
    sub_list.add_argument("--category", "-c", help="Filter by category")
    sub_list.add_argument("--tag", "-t", help="Filter by tag")
    sub_list.add_argument("--sort", "-s", default="updated_at", help="Sort by (name/updated_at/created_at/rating/usage_count)")
    sub_list.add_argument("--limit", "-l", type=int, default=50, help="Max results")
    sub_list.set_defaults(func=cmd_list)

    # add
    sub_add = subparsers.add_parser("add", help="Create a new template")
    sub_add.set_defaults(func=cmd_add)

    # show
    sub_show = subparsers.add_parser("show", help="Show template details")
    sub_show.add_argument("identifier", help="Template ID or name")
    sub_show.set_defaults(func=cmd_show)

    # edit
    sub_edit = subparsers.add_parser("edit", help="Edit a template")
    sub_edit.add_argument("identifier", help="Template ID or name")
    sub_edit.add_argument("--content", action="store_true", help="Edit content")
    sub_edit.set_defaults(func=cmd_edit)

    # delete
    sub_delete = subparsers.add_parser("delete", help="Delete a template")
    sub_delete.add_argument("identifier", help="Template ID or name")
    sub_delete.add_argument("--force", "-f", action="store_true", help="Skip confirmation")
    sub_delete.set_defaults(func=cmd_delete)

    # search
    sub_search = subparsers.add_parser("search", help="Search templates")
    sub_search.add_argument("query", help="Search query")
    sub_search.set_defaults(func=cmd_search)

    # analyze
    sub_analyze = subparsers.add_parser("analyze", help="Analyze template quality")
    sub_analyze.add_argument("identifier", help="Template ID or name")
    sub_analyze.set_defaults(func=cmd_analyze)

    # optimize
    sub_optimize = subparsers.add_parser("optimize", help="Optimize a template")
    sub_optimize.add_argument("identifier", help="Template ID or name")
    sub_optimize.add_argument("--apply", "-a", action="store_true", help="Apply optimizations")
    sub_optimize.set_defaults(func=cmd_optimize)

    # render
    sub_render = subparsers.add_parser("render", help="Render template with variables")
    sub_render.add_argument("identifier", help="Template ID or name")
    sub_render.add_argument("--copy", "-c", action="store_true", help="Copy to clipboard")
    sub_render.set_defaults(func=cmd_render)

    # categories
    sub_cat = subparsers.add_parser("categories", help="List all categories")
    sub_cat.set_defaults(func=cmd_categories)

    # tags
    sub_tags = subparsers.add_parser("tags", help="List all tags")
    sub_tags.set_defaults(func=cmd_tags)

    # stats
    sub_stats = subparsers.add_parser("stats", help="Show statistics")
    sub_stats.set_defaults(func=cmd_stats)

    # export
    sub_export = subparsers.add_parser("export", help="Export templates")
    sub_export.add_argument("filepath", nargs="?", help="Output file path")
    sub_export.add_argument("--format", "-f", choices=["json", "markdown", "yaml"], default="json")
    sub_export.set_defaults(func=cmd_export)

    # import
    sub_import = subparsers.add_parser("import", help="Import templates")
    sub_import.add_argument("filepath", help="Input file path")
    sub_import.add_argument("--format", "-f", choices=["json", "yaml"], default="json")
    sub_import.add_argument("--overwrite", "-o", action="store_true", help="Overwrite existing")
    sub_import.set_defaults(func=cmd_import)

    # backup
    sub_backup = subparsers.add_parser("backup", help="Create backup")
    sub_backup.set_defaults(func=cmd_backup)

    # restore
    sub_restore = subparsers.add_parser("restore", help="Restore from backup")
    sub_restore.add_argument("filepath", help="Backup file path")
    sub_restore.set_defaults(func=cmd_restore)

    # builtin
    sub_builtin = subparsers.add_parser("builtin", help="List built-in templates")
    sub_builtin.set_defaults(func=cmd_builtin)

    # install
    sub_install = subparsers.add_parser("install", help="Install a built-in template")
    sub_install.add_argument("name", help="Template name")
    sub_install.set_defaults(func=cmd_install)

    # version
    sub_version = subparsers.add_parser("version", help="Show version info")
    sub_version.set_defaults(func=cmd_version)

    args = parser.parse_args()

    if args.version:
        from promptforge import __version__
        print(f"PromptForge v{__version__}")
        return

    if not args.command:
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()
