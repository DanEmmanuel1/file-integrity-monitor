# File Integrity Monitor

A command-line security tool built in Python that monitors directories for unauthorized file changes, detects additions, modifications and deletions in real time, and sends email alerts when tampering is detected.

---

## 🔍 What It Does

- **Baseline Snapshot** — creates a cryptographic fingerprint of all monitored files
- **Change Detection** — detects modified, added and deleted files automatically
- **Real Time Monitoring** — checks for changes on a configurable schedule
- **Email Alerts** — sends instant email notifications when changes are detected
- **Audit Reports** — saves a full timestamped log of all detected changes
- **SHA-256 Hashing** — uses industry standard cryptographic hashing to detect even the smallest file changes

---

## 🛠️ Built With

- Python 3.14
- [rich](https://pypi.org/project/rich/) — formatted CLI output
- [schedule](https://pypi.org/project/schedule/) — automated scheduling
- [colorama](https://pypi.org/project/colorama/) — terminal colors
- SHA-256 cryptographic hashing — built into Python standard library

---

## 🔐 How It Works

1. On first run, the tool scans the target directory and records the **SHA-256 hash**, size and modification time of every file
2. This baseline is saved to `snapshot.json`
3. On every subsequent check, it rescans the directory and compares against the baseline
4. Any **new**, **modified** or **deleted** files are flagged immediately
5. Changes are displayed in the terminal, saved to a report and emailed to you

---

## 🚀 Getting Started

### Requirements
- Windows 10/11
- Python 3.8+

### Installation

1. Clone the repository:
```
git clone https://github.com/DanEmmanuel1/file-integrity-monitor.git
cd file-integrity-monitor
```

2. Create and activate a virtual environment:
```
python -m venv venv
.\venv\Scripts\activate
```

3. Install dependencies:
```
pip install -r requirements.txt
```

4. Set up email alerts in `emailer.py`:
```python
SENDER_EMAIL = "your_gmail@gmail.com"
SENDER_APP_PASSWORD = "your_app_password"
RECEIVER_EMAIL = "your_gmail@gmail.com"
```

---

## ⚙️ Configuration

Open `monitor.py` and update these settings:
```python
MONITOR_DIRECTORY = "C:\\Users\\YourName\\Documents"  # Folder to monitor
CHECK_INTERVAL_MINUTES = 1                             # How often to check
EMAIL_ON_CHANGE = True                                 # Email when changes found
```

---

## 💻 Usage
```
py monitor.py
```

**First run** — creates a baseline snapshot of all files

**Subsequent runs** — compares against baseline and reports changes

---

## 📊 What Gets Detected

| Change Type | Description |
|-------------|-------------|
| ✅ Modified | File content was changed |
| ✅ Added | New file was created |
| ✅ Deleted | File was removed |

---

## 📁 Project Structure
```
file-integrity-monitor/
├── monitor.py          # Main entry point & scheduler
├── hasher.py           # SHA-256 hashing & snapshot engine
├── reporter.py         # Change reporting & audit logs
├── emailer.py          # Email alert system
└── requirements.txt    # Project dependencies
```

---

## ⚠️ Disclaimer

This tool is intended for use on systems and directories you own or have explicit permission to monitor. Unauthorized monitoring of systems is illegal.

---

## 👤 Author

**DanEmmanuel1**
- GitHub: [@DanEmmanuel1](https://github.com/DanEmmanuel1)