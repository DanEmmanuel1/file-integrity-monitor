import hashlib
import os
import json
from rich.console import Console

console = Console()

def hash_file(filepath):
    sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return None

def take_snapshot(directory):
    snapshot = {}
    total = 0
    try:
        for root, dirs, files in os.walk(directory):
            # Skip system folders that change constantly
            dirs[:] = [d for d in dirs if d not in [
                '$Recycle.Bin', 'System Volume Information',
                'Windows\\Temp', 'Temp', '__pycache__',
                'AppData\\Local\\Temp'
            ]]
            for filename in files:
                filepath = os.path.join(root, filename)
                file_hash = hash_file(filepath)
                if file_hash:
                    snapshot[filepath] = {
                        "hash": file_hash,
                        "size": os.path.getsize(filepath),
                        "modified": os.path.getmtime(filepath)
                    }
                    total += 1
    except PermissionError:
        pass
    except Exception as e:
        pass
    return snapshot

def save_snapshot(snapshot, filename="snapshot.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    console.print(f"[green]✔ Snapshot saved — {len(snapshot)} files[/green]")

def load_snapshot(filename="snapshot.json"):
    if not os.path.exists(filename):
        return None
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

def compare_snapshots(old, new):
    changes = {
        "modified": [],
        "added": [],
        "deleted": []
    }
    for filepath, data in new.items():
        if filepath not in old:
            changes["added"].append(filepath)
        elif data["hash"] != old[filepath]["hash"]:
            changes["modified"].append(filepath)
    for filepath in old:
        if filepath not in new:
            changes["deleted"].append(filepath)
    return changes