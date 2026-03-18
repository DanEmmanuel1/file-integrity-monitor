from datetime import datetime
from rich.console import Console
from rich.table import Table

console = Console()

REPORT_FILE = "integrity_report.txt"

def print_changes(changes):
    total = len(changes["modified"]) + len(changes["added"]) + len(changes["deleted"])

    if total == 0:
        console.print("[green]✔ No changes detected — all files are intact[/green]")
        return

    console.print(f"\n[bold red]⚠ {total} change(s) detected![/bold red]\n")

    if changes["modified"]:
        table = Table(title="Modified Files", show_header=True, header_style="bold yellow")
        table.add_column("File", style="yellow")
        for f in changes["modified"]:
            table.add_row(f)
        console.print(table)

    if changes["added"]:
        table = Table(title="New Files Added", show_header=True, header_style="bold green")
        table.add_column("File", style="green")
        for f in changes["added"]:
            table.add_row(f)
        console.print(table)

    if changes["deleted"]:
        table = Table(title="Deleted Files", show_header=True, header_style="bold red")
        table.add_column("File", style="red")
        for f in changes["deleted"]:
            table.add_row(f)
        console.print(table)

def save_report(changes, directory):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = len(changes["modified"]) + len(changes["added"]) + len(changes["deleted"])

    lines = []
    lines.append("=" * 50)
    lines.append(f"Date:      {now}")
    lines.append(f"Directory: {directory}")
    lines.append(f"Changes:   {total}")
    lines.append("")

    if changes["modified"]:
        lines.append("MODIFIED FILES:")
        for f in changes["modified"]:
            lines.append(f"  - {f}")

    if changes["added"]:
        lines.append("ADDED FILES:")
        for f in changes["added"]:
            lines.append(f"  - {f}")

    if changes["deleted"]:
        lines.append("DELETED FILES:")
        for f in changes["deleted"]:
            lines.append(f"  - {f}")

    lines.append("=" * 50)
    lines.append("")

    with open(REPORT_FILE, "a", encoding="utf-8", errors="replace") as f:
        f.write("\n".join(lines) + "\n")

    console.print(f"[green]✔ Report saved to {REPORT_FILE}[/green]")