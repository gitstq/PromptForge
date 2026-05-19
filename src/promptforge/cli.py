"""
PromptForge CLI Entry Point
"""

import sys
import argparse
from . import __version__


def main():
    parser = argparse.ArgumentParser(
        prog="promptforge",
        description="🔥 PromptForge - Lightweight AI Prompt Engineering Management & Optimization CLI Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  promptforge init                    Initialize a new prompt vault
  promptforge add "Hello {{name}}"    Add a new prompt
  promptforge list                    List all prompts
  promptforge show my-prompt          Show prompt details
  promptforge edit my-prompt          Edit a prompt
  promptforge test my-prompt          Run A/B test on prompt variants
  promptforge score my-prompt         Analyze prompt quality score
  promptforge optimize my-prompt      Get optimization suggestions
  promptforge export my-prompt        Export prompt to file
  promptforge search "keyword"        Search prompts by keyword
  promptforge tag my-prompt +ai,chat  Add tags to a prompt
  promptforge log                     Show prompt change history
  promptforge diff my-prompt          Show prompt version diff
  promptforge rollback my-prompt      Rollback to previous version
  promptforge template create tpl     Create a template
  promptforge render tpl name=Alice   Render a template with variables
        """,
    )

    parser.add_argument("-v", "--version", action="version", version=f"PromptForge v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- init ---
    p_init = subparsers.add_parser("init", help="Initialize a new prompt vault in current directory")
    p_init.add_argument("--path", default=".", help="Custom vault path (default: current directory)")

    # --- add ---
    p_add = subparsers.add_parser("add", help="Add a new prompt to the vault")
    p_add.add_argument("content", help="Prompt content (use {{var}} for variables)")
    p_add.add_argument("-n", "--name", help="Prompt name (auto-generated if omitted)")
    p_add.add_argument("-d", "--desc", help="Prompt description")
    p_add.add_argument("-t", "--tags", help="Comma-separated tags")
    p_add.add_argument("-c", "--category", default="general", help="Prompt category")
    p_add.add_argument("--system", help="System prompt (for chat-style prompts)")

    # --- list ---
    p_list = subparsers.add_parser("list", help="List all prompts in the vault")
    p_list.add_argument("-c", "--category", help="Filter by category")
    p_list.add_argument("-t", "--tags", help="Filter by tags (comma-separated)")
    p_list.add_argument("--sort", choices=["name", "created", "modified", "score"], default="modified", help="Sort order")
    p_list.add_argument("--format", choices=["table", "json", "compact"], default="table", help="Output format")

    # --- show ---
    p_show = subparsers.add_parser("show", help="Show prompt details")
    p_show.add_argument("name", help="Prompt name or ID")
    p_show.add_argument("--version", type=int, help="Show specific version")
    p_show.add_argument("--variables", action="store_true", help="Show extracted variables")
    p_show.add_argument("--raw", action="store_true", help="Show raw content only")

    # --- edit ---
    p_edit = subparsers.add_parser("edit", help="Edit an existing prompt")
    p_edit.add_argument("name", help="Prompt name")
    p_edit.add_argument("-c", "--content", help="New content")
    p_edit.add_argument("-d", "--desc", help="New description")
    p_edit.add_argument("-n", "--rename", help="Rename prompt")
    p_edit.add_argument("--system", help="New system prompt")
    p_edit.add_argument("--category", help="New category")

    # --- delete ---
    p_del = subparsers.add_parser("delete", help="Delete a prompt from the vault")
    p_del.add_argument("name", help="Prompt name")
    p_del.add_argument("-f", "--force", action="store_true", help="Skip confirmation")

    # --- test ---
    p_test = subparsers.add_parser("test", help="Run A/B test on prompt variants")
    p_test.add_argument("name", help="Prompt name to test")
    p_test.add_argument("-v", "--variants", nargs="+", help="Variant contents to test against")
    p_test.add_argument("-m", "--metric", choices=["length", "clarity", "specificity", "structure", "overall"],
                        default="overall", help="Scoring metric")
    p_test.add_argument("--json", action="store_true", help="Output as JSON")

    # --- score ---
    p_score = subparsers.add_parser("score", help="Analyze prompt quality score")
    p_score.add_argument("name", help="Prompt name or prompt content (if --raw)")
    p_score.add_argument("--raw", action="store_true", help="Treat name as raw prompt content")
    p_score.add_argument("--json", action="store_true", help="Output as JSON")

    # --- optimize ---
    p_opt = subparsers.add_parser("optimize", help="Get optimization suggestions for a prompt")
    p_opt.add_argument("name", help="Prompt name")
    p_opt.add_argument("--json", action="store_true", help="Output as JSON")

    # --- export ---
    p_export = subparsers.add_parser("export", help="Export prompt(s) to file")
    p_export.add_argument("name", help="Prompt name or 'all'")
    p_export.add_argument("-f", "--format", choices=["json", "yaml", "markdown", "toml", "env"], default="json",
                          help="Export format")
    p_export.add_argument("-o", "--output", help="Output file path (default: stdout)")
    p_export.add_argument("--include-meta", action="store_true", help="Include metadata")

    # --- import ---
    p_import = subparsers.add_parser("import", help="Import prompts from file")
    p_import.add_argument("file", help="Input file path")
    p_import.add_argument("-f", "--format", choices=["json", "yaml", "markdown", "toml", "env"], default="json",
                           help="Import format")
    p_import.add_argument("--merge", action="store_true", help="Merge with existing prompts")
    p_import.add_argument("--category", help="Default category for imported prompts")

    # --- search ---
    p_search = subparsers.add_parser("search", help="Search prompts by keyword")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("-c", "--category", help="Filter by category")
    p_search.add_argument("-t", "--tags", help="Filter by tags")
    p_search.add_argument("--content", action="store_true", help="Search in content (not just name/desc)")

    # --- tag ---
    p_tag = subparsers.add_parser("tag", help="Manage prompt tags")
    p_tag.add_argument("name", help="Prompt name")
    p_tag.add_argument("tags", help="Tags to manage (+tag to add, -tag to remove, or comma-separated list to set)")
    p_tag.add_argument("--set", action="store_true", help="Set tags (replace all)")

    # --- log ---
    p_log = subparsers.add_parser("log", help="Show prompt change history")
    p_log.add_argument("name", nargs="?", help="Prompt name (omit for all)")
    p_log.add_argument("-n", "--limit", type=int, default=20, help="Number of entries")
    p_log.add_argument("--json", action="store_true", help="Output as JSON")

    # --- diff ---
    p_diff = subparsers.add_parser("diff", help="Show diff between prompt versions")
    p_diff.add_argument("name", help="Prompt name")
    p_diff.add_argument("--from", dest="from_ver", type=int, help="Source version (default: previous)")
    p_diff.add_argument("--to", dest="to_ver", type=int, help="Target version (default: current)")

    # --- rollback ---
    p_rb = subparsers.add_parser("rollback", help="Rollback prompt to a previous version")
    p_rb.add_argument("name", help="Prompt name")
    p_rb.add_argument("version", type=int, help="Target version number")

    # --- template ---
    p_tpl = subparsers.add_parser("template", help="Template management")
    tpl_sub = p_tpl.add_subparsers(dest="tpl_command")
    tpl_create = tpl_sub.add_parser("create", help="Create a new template")
    tpl_create.add_argument("name", help="Template name")
    tpl_create.add_argument("content", help="Template content with {{variables}}")
    tpl_list = tpl_sub.add_parser("list", help="List all templates")
    tpl_render = tpl_sub.add_parser("render", help="Render a template")
    tpl_render.add_argument("name", help="Template name")
    tpl_render.add_argument("vars", nargs="*", help="Variable assignments (key=value)")

    # --- stats ---
    p_stats = subparsers.add_parser("stats", help="Show vault statistics")
    p_stats.add_argument("--json", action="store_true", help="Output as JSON")

    # --- config ---
    p_cfg = subparsers.add_parser("config", help="Manage PromptForge configuration")
    p_cfg.add_argument("key", nargs="?", help="Config key")
    p_cfg.add_argument("value", nargs="?", help="Config value")
    p_cfg.add_argument("--list", action="store_true", help="List all config")
    p_cfg.add_argument("--reset", action="store_true", help="Reset to defaults")

    # --- encrypt / decrypt ---
    p_enc = subparsers.add_parser("encrypt", help="Encrypt a prompt for secure storage")
    p_enc.add_argument("name", help="Prompt name")
    p_enc.add_argument("--key", help="Encryption key (default: from config)")

    p_dec = subparsers.add_parser("decrypt", help="Decrypt an encrypted prompt")
    p_dec.add_argument("name", help="Prompt name")
    p_dec.add_argument("--key", help="Decryption key (default: from config)")

    # --- render ---
    p_render = subparsers.add_parser("render", help="Render a prompt with variables")
    p_render.add_argument("name", help="Prompt name")
    p_render.add_argument("vars", nargs="*", help="Variable assignments (key=value)")
    p_render.add_argument("-o", "--output", help="Output file path (default: stdout)")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Lazy import to keep startup fast
    from .commands import CommandHandler

    handler = CommandHandler()
    try:
        handler.execute(args)
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled.")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
