import customtkinter as ctk
import os
import sys

class HelpView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self._build()

    def _build(self):
        # Title
        title = ctk.CTkLabel(self, text="DocFlow Help", font=("Segoe UI", 18, "bold"))
        title.pack(anchor="w", padx=10, pady=(10, 6))

        # Action bar (optional): copy text and open logs folder
        actions = ctk.CTkFrame(self)
        actions.pack(fill="x", padx=10, pady=(0, 8))
        ctk.CTkButton(actions, text="Copy Help", width=130, command=self._copy_help).pack(side="left")
        ctk.CTkButton(actions, text="Open Logs Folder", width=160, command=self._open_logs).pack(side="left", padx=(8, 0))

        # Texto com rolagem
        self.text = ctk.CTkTextbox(self, height=480, wrap="word")
        self.text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.text.configure(state="normal")
        self.text.insert("end", self._help_text())
        self.text.configure(state="disabled")

    def _copy_help(self):
        try:
            content = self._help_text()
            top = self.winfo_toplevel()
            top.clipboard_clear()
            top.clipboard_append(content)
        except Exception:
            pass

    def _open_logs(self):
        """Open logs directory (cross-platform)"""
        import subprocess
        # Log path according to utils/logger.py
        logs_dir = os.path.join(os.path.expanduser('~'), '.docflow', 'logs')
        try:
            os.makedirs(logs_dir, exist_ok=True)
            if sys.platform.startswith('win'):
                os.startfile(logs_dir)
            elif sys.platform == 'darwin':  # macOS
                subprocess.run(['open', logs_dir])
            else:  # Linux and others
                subprocess.run(['xdg-open', logs_dir])
        except Exception:
            pass

    def _help_text(self) -> str:
        user_home = os.path.expanduser("~")
        settings_path = os.path.join(user_home, ".docflow", "settings.json")
        backups_dir = os.path.join(user_home, ".docflow", "backups")
        last_backup = os.path.join(user_home, ".docflow", "settings.backup.json")
        logs_dir = os.path.join(user_home, ".docflow", "logs")
        return f"""
What This System Does
- Reads unread emails (INBOX) via IMAP and applies filters to find invoices (XML documents).
- For each accepted email, processes attachments:
  - XML (Invoice): extracts data, saves to correct folder (Company A, Company B, or Others) and adds to daily spreadsheet.
  - PDF (Invoice PDF): prints only if XML is present in the same email, avoiding improper printing.
- At the end, attempts to move inconsistency XMLs to the Others folder.

Requirements Before Starting
- Email account with IMAP enabled (e.g., Gmail).
- App Password (Gmail): create in your Google Account (Security > App passwords). Use this password in the "Email Password" field.
- Access to network folders (if applicable) with read and write permissions.
- Default printer configured (or specify printer name in Settings).

First Steps (Configuration)
1) Open the "Settings" tab and click "Edit".
2) Fill in:
   - IMAP Server: imap.gmail.com (or your provider)
   - Email (username): account address that will receive invoices
   - Password: app password (for Gmail)
   - Folders:
     • TEMP: where attachments are initially saved
     • Company A: final folder for Company A documents
     • Company B: final folder for Company B documents
     • Others: final folder for other companies
   - Company A Tax ID and Company B Tax ID: used to decide if XML goes to Company A/B folder
   - Authorized senders file: one email per line (only these senders will be accepted)
   - Required subject keywords: e.g., "invoice,invoices,billing"
   - Keywords to ignore: e.g., "cancel,cancellation,correction"
3) Click "Save Configuration" and then "Lock".
4) Return to "Process" tab when you want to start.

How The System Decides What To Process
- Only "Unread" emails (INBOX).
- Filters applied to email header:
  • sender_ok: sender must be in authorized senders file.
  • subject_ok: subject must contain at least one required keyword.
  • ignore_ok: subject must NOT contain any blocked keywords.
- Only if all three are true (sender_ok AND subject_ok AND ignore_ok) the email is processed.
- PDFs are only saved/printed if there is at least one XML in the same email.

Attachment Processing (What Happens To Each File)
- XML (.xml):
  • System reads file and extracts: Supplier Tax ID, Supplier, Invoice Number, Operation Type, Value, and Issue Date.
  • Destination:
    - If Supplier Tax ID = Company A Tax ID → Company A folder
    - If Supplier Tax ID = Company B Tax ID → Company B folder
    - Otherwise → Others folder
  • Daily spreadsheet: in <destination>/RELATORIO/<date>.xlsx, with columns: Supplier, Invoice Number, Operation Type, Value, Issue Date.
- PDF (.pdf):
  • Saved to Others/PDF/<date>/ and printed to configured printer (or system default).
  • Duplicate protection: same file is not printed twice in the same execution.

"Process" Tab – What You See
- "Execute" and "Stop" buttons.
- Status: "Waiting", "Processing…".
- Compact summary:
  • Emails Checked: how many emails were inspected on server.
  • Selected: how many passed the filters.
  • XMLs Saved: how many XMLs were saved and added to daily report.
- List (summary) with each saved XML, showing destination.

"Settings" Tab – How To Use Securely
- Click "Edit" to unlock fields (they become black/white). Click "Lock" to lock (they become gray).
- "Save Configuration" persists changes and creates automatic backup.
- "Restore Defaults" recovers settings loaded in this session (snapshot).
- "Restore Last Saved" recovers from backup (useful if something was changed by mistake).

"Logs" Tab – Where To See Details
- Displays technical system messages (search, filters, attachments, errors, etc.).
- Useful for support. Daily logs are in: {logs_dir}

Where Settings Are Stored
- Main file: {settings_path}
- Automatic backups: {backups_dir}
- Last backup: {last_backup}

Common Problems And How To Resolve
- Nothing was processed:
  • Verify emails are "Unread" and in inbox (INBOX).
  • Confirm sender is in authorized senders list.
  • Check required and ignored keywords in subject (Settings).
- IMAP login error:
  • For Gmail, use app password and enable IMAP in account settings.
  • Verify server, username, and password.
- XML with "not well-formed" error:
  • Attachment may be corrupted. Request resend from supplier.
- Printing doesn't work:
  • Leave "Printer Name" empty to use system default, or specify correct name.
- Network folders don't appear:
  • Confirm the drive is mapped and you have access.

Security Best Practices
- Email password is stored securely in OS keyring/keychain (encrypted).
- Keep access to configuration folder restricted.
- Reports and XMLs may contain sensitive data; follow company internal policies.

Support
- For questions, contact the system administrator or IT team.
"""
