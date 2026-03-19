import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from rich.console import Console

console = Console()

# ============================================================
SENDER_EMAIL = "emmanuelshugadan@gmail.com"
SENDER_APP_PASSWORD = "zattmchvramyebzn"
RECEIVER_EMAIL = "emmanuelshugadan@gmail.com"
# ============================================================

def send_alert(changes, directory):
    total = len(changes["modified"]) + len(changes["added"]) + len(changes["deleted"])
    if total == 0:
        return

    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECEIVER_EMAIL
        msg["Subject"] = f"⚠ File Integrity Alert — {total} Change(s) Detected"

        lines = []
        lines.append(f"File Integrity Monitor detected {total} change(s) in:")
        lines.append(f"Directory: {directory}")
        lines.append("")

        if changes["modified"]:
            lines.append("MODIFIED FILES:")
            for f in changes["modified"]:
                lines.append(f"  - {f}")
            lines.append("")

        if changes["added"]:
            lines.append("NEW FILES ADDED:")
            for f in changes["added"]:
                lines.append(f"  - {f}")
            lines.append("")

        if changes["deleted"]:
            lines.append("DELETED FILES:")
            for f in changes["deleted"]:
                lines.append(f"  - {f}")

        msg.attach(MIMEText("\n".join(lines), "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())

        console.print("[green]✔ Alert email sent[/green]")

    except Exception as e:
        console.print(f"[red]✘ Email failed: {e}[/red]")