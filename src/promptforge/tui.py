"""
Terminal UI components - Rich terminal interface for interactive prompt management.
"""

import os
import sys
import time
import math
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any

try:
    from .models import PromptTemplate
    from .analyzer import PromptAnalyzer
except ImportError:
    # For standalone usage
    pass


class Colors:
    """ANSI color codes for terminal output."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"

    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"

    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

    @classmethod
    def disable(cls):
        """Disable colors (for non-TTY environments)."""
        for attr in dir(cls):
            if attr.isupper() and not attr.startswith("_"):
                setattr(cls, attr, "")

    @classmethod
    def enable(cls):
        """Re-enable colors."""
        cls.RESET = "\033[0m"
        cls.BOLD = "\033[1m"
        cls.DIM = "\033[2m"
        cls.UNDERLINE = "\033[4m"
        cls.BLACK = "\033[30m"
        cls.RED = "\033[31m"
        cls.GREEN = "\033[32m"
        cls.YELLOW = "\033[33m"
        cls.BLUE = "\033[34m"
        cls.MAGENTA = "\033[35m"
        cls.CYAN = "\033[36m"
        cls.WHITE = "\033[37m"
        cls.GRAY = "\033[90m"


# Disable colors if not a TTY
if not sys.stdout.isatty() and os.environ.get("PROMPTFORCE_COLOR") != "1":
    Colors.disable()


class TerminalUI:
    """Rich terminal UI for PromptForge."""

    MAX_WIDTH = 80
    EMOJIS = {
        "success": "✅",
        "error": "❌",
        "warning": "⚠️",
        "info": "ℹ️",
        "star": "⭐",
        "fire": "🔥",
        "rocket": "🚀",
        "sparkles": "✨",
        "search": "🔍",
        "folder": "📁",
        "file": "📄",
        "edit": "✏️",
        "trash": "🗑️",
        "copy": "📋",
        "chart": "📊",
        "tag": "🏷️",
        "clock": "🕐",
        "globe": "🌐",
        "lock": "🔒",
        "key": "🔑",
        "zap": "⚡",
        "heart": "❤️",
        "brain": "🧠",
        "target": "🎯",
        "trophy": "🏆",
        "package": "📦",
        "download": "📥",
        "upload": "📤",
        "refresh": "🔄",
        "plus": "➕",
        "minus": "➖",
        "arrow_right": "→",
        "arrow_left": "←",
        "arrow_up": "↑",
        "arrow_down": "↓",
        "check": "✓",
        "cross": "✗",
        "bullet": "•",
        "diamond": "◆",
        "square": "■",
        "line": "─",
        "double_line": "═",
        "corner_tl": "╔",
        "corner_tr": "╗",
        "corner_bl": "╚",
        "corner_br": "╝",
        "t_down": "╦",
        "t_up": "╩",
        "t_right": "╠",
        "t_left": "╣",
        "pipe": "║",
    }

    @staticmethod
    def colored(text: str, color: str) -> str:
        """Apply color to text."""
        return f"{color}{text}{Colors.RESET}"

    @staticmethod
    def bold(text: str) -> str:
        """Make text bold."""
        return f"{Colors.BOLD}{text}{Colors.RESET}"

    @staticmethod
    def dim(text: str) -> str:
        """Make text dim."""
        return f"{Colors.DIM}{text}{Colors.RESET}"

    @staticmethod
    def underline(text: str) -> str:
        """Make text underlined."""
        return f"{Colors.UNDERLINE}{text}{Colors.RESET}"

    @classmethod
    def emoji(cls, name: str) -> str:
        """Get emoji by name."""
        return cls.EMOJIS.get(name, "")

    @classmethod
    def print_banner(cls):
        """Print the PromptForge banner."""
        banner = f"""
{cls.colored(cls.emoji('sparkles') + " PromptForge", Colors.CYAN + Colors.BOLD)} {cls.colored("v1.0.0", Colors.DIM)}
{cls.colored("Lightweight AI Prompt Template Management & Optimization Engine", Colors.DIM)}
{cls.colored("轻量级AI Prompt模板管理与智能优化引擎", Colors.DIM)}
"""
        print(banner)

    @classmethod
    def print_header(cls, text: str, char: str = "═"):
        """Print a section header."""
        width = cls.MAX_WIDTH
        print()
        print(cls.colored(char * width, Colors.CYAN))
        print(cls.colored(f"  {cls.emoji('diamond')} {text}", Colors.CYAN + Colors.BOLD))
        print(cls.colored(char * width, Colors.CYAN))

    @classmethod
    def print_subheader(cls, text: str):
        """Print a sub-section header."""
        print()
        print(cls.colored(f"  {cls.emoji('arrow_right')} {text}", Colors.YELLOW + Colors.BOLD))

    @classmethod
    def print_success(cls, message: str):
        """Print a success message."""
        print(f"  {cls.emoji('success')} {cls.colored(message, Colors.GREEN)}")

    @classmethod
    def print_error(cls, message: str):
        """Print an error message."""
        print(f"  {cls.emoji('error')} {cls.colored(message, Colors.RED)}")

    @classmethod
    def print_warning(cls, message: str):
        """Print a warning message."""
        print(f"  {cls.emoji('warning')} {cls.colored(message, Colors.YELLOW)}")

    @classmethod
    def print_info(cls, message: str):
        """Print an info message."""
        print(f"  {cls.emoji('info')} {cls.colored(message, Colors.BLUE)}")

    @classmethod
    def print_kv(cls, key: str, value: str, indent: int = 2):
        """Print a key-value pair."""
        pad = " " * indent
        print(f"{pad}{cls.colored(key + ':', Colors.DIM)} {value}")

    @classmethod
    def print_list(cls, items: List[str], bullet: str = None):
        """Print a list of items."""
        b = bullet or cls.emoji('bullet')
        for item in items:
            print(f"  {b} {item}")

    @classmethod
    def print_table(cls, headers: List[str], rows: List[List[str]], col_widths: Optional[List[int]] = None):
        """Print a formatted table."""
        if not rows:
            cls.print_info("No data to display")
            return

        # Calculate column widths
        if col_widths is None:
            col_widths = []
            for i, header in enumerate(headers):
                max_w = len(header)
                for row in rows:
                    if i < len(row):
                        max_w = max(max_w, len(str(row[i])))
                col_widths.append(min(max_w + 2, 40))

        # Print header
        header_line = ""
        for i, header in enumerate(headers):
            header_line += cls.colored(header.ljust(col_widths[i]), Colors.CYAN + Colors.BOLD)
        print(f"  {header_line}")

        # Print separator
        sep = ""
        for w in col_widths:
            sep += cls.colored("─" * w, Colors.DIM)
        print(f"  {sep}")

        # Print rows
        for row in rows:
            row_line = ""
            for i, cell in enumerate(row):
                row_line += str(cell).ljust(col_widths[i])
            print(f"  {row_line}")

    @classmethod
    def print_progress_bar(cls, current: int, total: int, width: int = 30, label: str = ""):
        """Print a progress bar."""
        if total == 0:
            return
        ratio = current / total
        filled = int(width * ratio)
        empty = width - filled

        bar = cls.colored("█" * filled, Colors.GREEN) + cls.colored("░" * empty, Colors.DIM)
        pct = f"{ratio * 100:.0f}%"

        if label:
            print(f"\r  {label} [{bar}] {pct} ({current}/{total})", end="", flush=True)
        else:
            print(f"\r  [{bar}] {pct} ({current}/{total})", end="", flush=True)

        if current >= total:
            print()

    @classmethod
    def print_score_gauge(cls, score: float, label: str = "Score"):
        """Print a visual score gauge."""
        # Determine color based on score
        if score >= 80:
            color = Colors.GREEN
            grade_icon = cls.emoji('trophy')
        elif score >= 60:
            color = Colors.YELLOW
            grade_icon = cls.emoji('star')
        elif score >= 40:
            color = Colors.MAGENTA
            grade_icon = cls.emoji('warning')
        else:
            color = Colors.RED
            grade_icon = cls.emoji('error')

        bar_width = 20
        filled = int(bar_width * score / 100)
        empty = bar_width - filled

        bar = cls.colored("█" * filled, color) + cls.colored("░" * empty, Colors.DIM)
        score_text = cls.colored(f"{score:.1f}/100", color + Colors.BOLD)

        print(f"  {grade_icon} {label}: [{bar}] {score_text}")

    @classmethod
    def print_template_card(cls, template: 'PromptTemplate', show_content: bool = False):
        """Print a template summary card."""
        name = cls.bold(template.name)
        tid = cls.dim(f"#{template.id}")
        desc = template.description or cls.dim("No description")

        print()
        print(f"  {cls.emoji('file')} {name} {tid}")
        print(f"    {desc}")

        meta_items = [
            f"{cls.emoji('folder')} {template.category}",
            f"{cls.emoji('tag')} {', '.join(template.tags) if template.tags else 'None'}",
            f"{cls.emoji('clock')} {template.updated_at[:10]}",
            f"v{template.version}",
        ]
        print(f"    {cls.dim(' | '.join(meta_items))}")

        if template.variables:
            var_str = ", ".join(f"{{{k}}}" for k in template.variables)
            print(f"    {cls.emoji('key')} Variables: {cls.colored(var_str, Colors.CYAN)}")

        if show_content:
            print()
            content_lines = template.content.split('\n')
            for line in content_lines[:10]:
                print(f"    {cls.dim(line)}")
            if len(content_lines) > 10:
                print(f"    {cls.dim(f'... ({len(content_lines) - 10} more lines)')}")

    @classmethod
    def print_analysis_report(cls, analysis: Dict):
        """Print a comprehensive analysis report."""
        template_name = analysis["template_name"]
        scores = analysis["scores"]
        metrics = analysis["metrics"]
        grade = analysis["grade"]
        suggestions = analysis["suggestions"]

        cls.print_header(f"Analysis Report: {template_name}")

        # Grade
        grade_colors = {
            "A+": Colors.GREEN, "A": Colors.GREEN,
            "B": Colors.YELLOW, "C": Colors.MAGENTA,
            "D": Colors.RED, "F": Colors.RED,
        }
        grade_color = grade_colors.get(grade, Colors.WHITE)
        print(f"\n  {cls.emoji('trophy')} Overall Grade: {cls.colored(cls.bold(grade), grade_color)}")

        # Scores
        print()
        cls.print_score_gauge(scores["overall"], "Overall")
        cls.print_score_gauge(scores["quality"], "Quality")
        cls.print_score_gauge(scores["clarity"], "Clarity")
        cls.print_score_gauge(scores["structure"], "Structure")
        cls.print_score_gauge(scores["specificity"], "Specificity")

        # Metrics
        cls.print_subheader("Metrics")
        cls.print_kv("Words", str(metrics["word_count"]))
        cls.print_kv("Characters", str(metrics["char_count"]))
        cls.print_kv("Sentences", str(metrics["sentence_count"]))
        cls.print_kv("Lines", str(metrics["line_count"]))
        cls.print_kv("Paragraphs", str(metrics["paragraph_count"]))
        cls.print_kv("Variables", str(metrics["variable_count"]))
        cls.print_kv("Avg Words/Sentence", str(metrics["avg_words_per_sentence"]))
        cls.print_kv("Reading Time", f"~{metrics['reading_time_minutes']} min")

        if metrics["variables"]:
            print(f"    {cls.emoji('key')} Detected: {', '.join(metrics['variables'])}")

        # Suggestions
        if suggestions:
            cls.print_subheader("Suggestions")
            for s in suggestions:
                stype = s["type"]
                if stype == "positive":
                    icon = cls.emoji('success')
                    color = Colors.GREEN
                elif stype == "warning":
                    icon = cls.emoji('warning')
                    color = Colors.YELLOW
                elif stype == "fix":
                    icon = cls.emoji('error')
                    color = Colors.RED
                else:
                    icon = cls.emoji('info')
                    color = Colors.BLUE

                impact = cls.dim(f"[{s['impact']}]")
                print(f"    {icon} {cls.colored(s['message'], color)} {impact}")

    @classmethod
    def print_stats_dashboard(cls, stats: Dict):
        """Print a statistics dashboard."""
        cls.print_header("Statistics Dashboard")

        print()
        print(f"  {cls.emoji('file')} Total Templates:  {cls.bold(str(stats['total_templates']))}")
        print(f"  {cls.emoji('folder')} Categories:       {cls.bold(str(stats['total_categories']))}")
        print(f"  {cls.emoji('tag')} Tags:             {cls.bold(str(stats['total_tags']))}")
        print(f"  {cls.emoji('fire')} Total Usage:      {cls.bold(str(stats['total_usage']))}")
        print(f"  {cls.emoji('star')} Avg Rating:       {cls.bold(str(stats['avg_rating']))}")
        print(f"  {cls.emoji('refresh')} Avg Version:      {cls.bold(str(stats['avg_version']))}")

        if stats.get("latest_template"):
            print(f"  {cls.emoji('clock')} Latest:           {cls.colored(stats['latest_template'], Colors.CYAN)}")

    @classmethod
    def prompt_input(cls, message: str, default: str = "") -> str:
        """Prompt for user input."""
        if default:
            prompt = f"  {cls.emoji('arrow_right')} {message} [{cls.dim(default)}]: "
        else:
            prompt = f"  {cls.emoji('arrow_right')} {message}: "
        try:
            value = input(prompt).strip()
            return value if value else default
        except (EOFError, KeyboardInterrupt):
            print()
            return default

    @classmethod
    def prompt_confirm(cls, message: str, default: bool = False) -> bool:
        """Prompt for yes/no confirmation."""
        hint = "Y/n" if default else "y/N"
        prompt = f"  {cls.emoji('arrow_right')} {message} [{cls.dim(hint)}]: "
        try:
            value = input(prompt).strip().lower()
            if not value:
                return default
            return value in ("y", "yes")
        except (EOFError, KeyboardInterrupt):
            print()
            return default

    @classmethod
    def prompt_choice(cls, message: str, choices: List[str]) -> int:
        """Prompt user to choose from a list."""
        print(f"\n  {cls.emoji('arrow_right')} {message}")
        for i, choice in enumerate(choices):
            print(f"    {cls.colored(str(i + 1) + '.', Colors.CYAN)} {choice}")

        try:
            value = input(f"\n  {cls.emoji('arrow_right')} Enter choice [1-{len(choices)}]: ").strip()
            idx = int(value) - 1
            if 0 <= idx < len(choices):
                return idx
            cls.print_error("Invalid choice")
            return 0
        except (ValueError, EOFError, KeyboardInterrupt):
            print()
            return 0

    @classmethod
    def clear_screen(cls):
        """Clear the terminal screen."""
        os.system('clear' if os.name != 'nt' else 'cls')

    @classmethod
    def print_box(cls, title: str, content: str, color: str = Colors.CYAN):
        """Print content in a bordered box."""
        width = min(cls.MAX_WIDTH, max(len(title) + 4, 40))
        lines = content.split('\n')

        print()
        print(cls.colored(f"╔{'═' * (width - 2)}╗", color))
        print(cls.colored(f"║ {cls.bold(title).center(width - 4)} ║", color))
        print(cls.colored(f"╠{'═' * (width - 2)}╣", color))
        for line in lines:
            padded = line[:width - 4].ljust(width - 4)
            print(cls.colored(f"║ {padded} ║", color))
        print(cls.colored(f"╚{'═' * (width - 2)}╝", color))
        print()
