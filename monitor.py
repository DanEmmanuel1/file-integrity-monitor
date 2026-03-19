import os
import time
import string
import schedule
from rich.console import Console
from rich.panel import Panel
from hasher import take_snapshot, save_snapshot, load_snapshot, compare_snapshots
from reporter import print_changes, save_report
from emailer import send_alert

console = Console()

# ============================================================
CHECK_INTERVAL_MINUTES = 1
EMAIL_ON_CHANGE = True

WHITELIST = [
    "AppData\\Roaming\\Opera Software",
    "AppData\\Local\\Temp",
    "AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cache",
    "AppData\\Roaming\\Microsoft\\Windows\\Recent",
]

IMPORTANT_DIRS = [
    "C:\\Users\\emman\\Documents",
    "C:\\Users\\emman\\Desktop",
    "C:\\Users\\emman\\Downloads",
    "C:\\Users\\emman\\AppData\\Roaming",
    "C:\\Windows\\System32\\drivers",
    "C:\\Program Files",
]

QUICK_SNAPSHOT = "snapshot_quick.json"
FULL_SNAPSHOT = "snapshot_full.json"
# ============================================================

def get_all_drives():
    drives = []
    for letter in string.ascii_uppercase:
        drive = f"{letter}:\\"
        if os.path.exists(drive):
            drives.append(drive)
    return drives

def take_multi_snapshot(directories):
    combined = {}
    for directory in directories:
        if os.path.exists(directory):
            console.print(f"[yellow]  Scanning: {directory}[/yellow]")
            partial = take_snapshot(directory)
            combined.update(partial)
    return combined

def run_full_scan():
    console.print(f"\n[bold red]═══ FULL DRIVE SCAN ═══[/bold red]")
    drives = get_all_drives()
    console.print(f"[yellow]Found drives: {', '.join(drives)}[/yellow]")
    console.print("[yellow]This may take several minutes...[/yellow]\n")

    old = load_snapshot(FULL_SNAPSHOT)

    if old is None:
        console.print("[yellow]No full baseline found — creating one now...[/yellow]")
        snapshot = take_multi_snapshot(drives)
        save_snapshot(snapshot, FULL_SNAPSHOT)
        console.print("\n[green]✔ Full baseline created across all drives[/green]")
        return

    console.print("[yellow]Comparing against full baseline...[/yellow]\n")
    new = take_multi_snapshot(drives)
    changes = compare_snapshots(old, new)
    total = len(changes["modified"]) + len(changes["added"]) + len(changes["deleted"])

    print_changes(changes)
    save_report(changes, "ALL DRIVES — FULL SCAN")

    if EMAIL_ON_CHANGE and total > 0:
        send_alert(changes, "ALL DRIVES — FULL SCAN")

    save_snapshot(new, FULL_SNAPSHOT)

    if total == 0:
        console.print("[green]✔ Full scan complete — no threats found[/green]")
    else:
        console.print(f"[bold red]⚠ Full scan found {total} change(s)[/bold red]")

def prompt_full_scan():
    console.print("\n[bold yellow]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold yellow]")
    console.print("[bold yellow]  QUICK SCAN COMPLETE[/bold yellow]")
    console.print("[bold yellow]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold yellow]\n")
    console.print("  [cyan]1[/cyan] — Run a full scan of all drives now")
    console.print("  [cyan]2[/cyan] — Continue quick monitoring")
    console.print("  [cyan]3[/cyan] — Exit\n")

    while True:
        choice = input("Choose an option (1/2/3): ").strip()
        if choice == "1":
            return "full"
        elif choice == "2":
            return "continue"
        elif choice == "3":
            return "exit"
        else:
            console.print("[red]Invalid — choose 1, 2 or 3[/red]")

def run_quick_check(interactive=False):
    console.print(f"\n[bold cyan]═══ QUICK CHECK — IMPORTANT FOLDERS ═══[/bold cyan]")

    old = load_snapshot(QUICK_SNAPSHOT)

    if old is None:
        console.print("[yellow]No baseline found — creating quick baseline...[/yellow]")
        snapshot = take_multi_snapshot(IMPORTANT_DIRS)
        save_snapshot(snapshot, QUICK_SNAPSHOT)
        console.print("[green]✔ Quick baseline created[/green]")
        if interactive:
            choice = prompt_full_scan()
            if choice == "full":
                run_full_scan()
                console.print(f"\n[yellow]Resuming quick monitoring every {CHECK_INTERVAL_MINUTES} minute(s)...[/yellow]")
            elif choice == "exit":
                console.print("\n[cyan]Monitoring stopped. Goodbye![/cyan]")
                raise SystemExit
            else:
                console.print(f"\n[yellow]Starting quick monitoring every {CHECK_INTERVAL_MINUTES} minute(s)...[/yellow]")
        return

    new = take_multi_snapshot(IMPORTANT_DIRS)
    changes = compare_snapshots(old, new)

    # Filter out whitelisted paths
    for change_type in ["modified", "added", "deleted"]:
        changes[change_type] = [
            f for f in changes[change_type]
            if not any(w.lower() in f.lower() for w in WHITELIST)
        ]

    total = len(changes["modified"]) + len(changes["added"]) + len(changes["deleted"])

    print_changes(changes)
    save_report(changes, "IMPORTANT FOLDERS")

    if EMAIL_ON_CHANGE and total > 0:
        send_alert(changes, "IMPORTANT FOLDERS")

    save_snapshot(new, QUICK_SNAPSHOT)

    if total == 0:
        console.print("[green]✔ All important folders clean[/green]")
    else:
        console.print(f"[bold red]⚠ {total} change(s) detected[/bold red]")

    if interactive:
        choice = prompt_full_scan()
        if choice == "full":
            run_full_scan()
            console.print(f"\n[yellow]Resuming quick monitoring every {CHECK_INTERVAL_MINUTES} minute(s)...[/yellow]")
        elif choice == "exit":
            console.print("\n[cyan]Monitoring stopped. Goodbye![/cyan]")
            raise SystemExit
        else:
            console.print(f"\n[yellow]Continuing quick monitoring every {CHECK_INTERVAL_MINUTES} minute(s)...[/yellow]")
    else:
        console.print(f"\n[yellow]Next check in {CHECK_INTERVAL_MINUTES} minute(s)...[/yellow]")

def main():
    console.print(Panel.fit(
        "[bold cyan]File Integrity Monitor[/bold cyan]\n"
        "[yellow]Version 3.0 — Smart Scanning[/yellow]\n"
        "[white]Monitors important folders — full scan on demand[/white]",
        border_style="cyan"
    ))

    console.print(f"\n[bold white]Mode:[/bold white] [cyan]Quick Scan (Important Folders)[/cyan]")
    console.print(f"[bold white]Interval:[/bold white] [cyan]Every {CHECK_INTERVAL_MINUTES} minute(s)[/cyan]")
    console.print(f"[bold white]Monitoring:[/bold white]")
    for d in IMPORTANT_DIRS:
        if os.path.exists(d):
            console.print(f"  [green]✔[/green] {d}")
        else:
            console.print(f"  [red]✘[/red] {d} (not found)")

    console.print("\n[yellow]Press Ctrl+C at any time to stop[/yellow]\n")

    run_quick_check(interactive=True)

    schedule.every(CHECK_INTERVAL_MINUTES).minutes.do(run_quick_check, interactive=False)

    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    main()