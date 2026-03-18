import os
import time
import schedule
from rich.console import Console
from rich.panel import Panel
from hasher import take_snapshot, save_snapshot, load_snapshot, compare_snapshots
from reporter import print_changes, save_report
from emailer import send_alert

console = Console()

# ============================================================
MONITOR_DIRECTORY = "C:\\test-monitor" # Change this to any folder
CHECK_INTERVAL_MINUTES = 1        # How often to check
EMAIL_ON_CHANGE = True            # Email when changes found
# ============================================================

def run_check():
    console.print(f"\n[bold cyan]═══ INTEGRITY CHECK ═══[/bold cyan]")
    console.print(f"[yellow]Scanning: {MONITOR_DIRECTORY}[/yellow]\n")

    old_snapshot = load_snapshot()

    if old_snapshot is None:
        console.print("[yellow]No baseline snapshot found — creating one now...[/yellow]")
        snapshot = take_snapshot(MONITOR_DIRECTORY)
        save_snapshot(snapshot)
        console.print("[green]✔ Baseline created — future scans will compare against this[/green]")
        return

    new_snapshot = take_snapshot(MONITOR_DIRECTORY)
    changes = compare_snapshots(old_snapshot, new_snapshot)
    print_changes(changes)
    save_report(changes, MONITOR_DIRECTORY)

    if EMAIL_ON_CHANGE:
        send_alert(changes, MONITOR_DIRECTORY)

    save_snapshot(new_snapshot)
    console.print(f"\n[yellow]Next check in {CHECK_INTERVAL_MINUTES} minute(s)...[/yellow]")

def main():
    console.print(Panel.fit(
        "[bold cyan]File Integrity Monitor[/bold cyan]\n"
        "[yellow]Version 1.0 — Free & Open Source[/yellow]\n"
        "[white]Detects unauthorized file changes in real time[/white]",
        border_style="cyan"
    ))

    console.print(f"\n[bold white]Monitoring:[/bold white] [cyan]{MONITOR_DIRECTORY}[/cyan]")
    console.print(f"[bold white]Check interval:[/bold white] [cyan]Every {CHECK_INTERVAL_MINUTES} minute(s)[/cyan]")
    console.print("[yellow]Press Ctrl+C to stop[/yellow]\n")

    run_check()

    schedule.every(CHECK_INTERVAL_MINUTES).minutes.do(run_check)

    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    main()