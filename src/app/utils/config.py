"""
Configuration management for DocFlow
Handles settings persistence, backup, and path resolution
SECURITY: Passwords stored in OS keyring, not in JSON files
"""
import os
import sys
import json
import datetime
import platform
from pathlib import Path
from typing import Dict, Any
from .secure_storage import SecureStorage


def _get_settings_path():
    """Get the path to the settings file in user's home directory"""
    config_dir = os.path.join(os.path.expanduser('~'), '.docflow')
    os.makedirs(config_dir, exist_ok=True)
    return os.path.join(config_dir, 'settings.json')


class Settings:
    """Settings manager with persistence and backup functionality"""
    
    DEFAULTS = {
        "imap_server": "imap.gmail.com",
        "email_user": "",  # User must configure
        "email_pass": "",  # User must configure
        "folder_tmp": os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'Temp'),
        "folder_a": os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'CompanyA'),
        "folder_b": os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'CompanyB'),
        "folder_a_inconsist": os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'CompanyA_Inconsistencies'),
        "folder_b_inconsist": os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'CompanyB_Inconsistencies'),
        "folder_outros": os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'Others'),
        "cnpj_a": "",  # Company A Tax ID - user must configure
        "cnpj_b": "",  # Company B Tax ID - user must configure
        "excel_modelo": "",
        "printer_name": "",  # Empty = use default printer
        "ignore_keywords": "cancel,cancellation,correction",
        "subject_keywords": "invoice,invoices,billing,payment",
        "remetentes_txt": "assets/remetentes.txt",
        "report_fields": "emissor,nf,nat_op,valor,data_emissao"
    }
    
    def __init__(self):
        self.data: Dict[str, Any] = dict(Settings.DEFAULTS)
        self._path = _get_settings_path()
        self.load()

    def load(self):
        """Load settings from file, merging with defaults"""
        try:
            if os.path.exists(self._path):
                with open(self._path, 'r', encoding='utf-8') as f:
                    loaded_data = json.load(f)
                    # Remove password from loaded data (it's in keyring)
                    loaded_data.pop('email_pass', None)
                    self.data.update(loaded_data)
            
            # Load password from secure storage
            email_user = self.data.get('email_user', '')
            if email_user:
                password = SecureStorage.get_password(email_user)
                if password:
                    self.data['email_pass'] = password
            
            # Fallbacks for critical values when empty in existing settings.json
            if not self.data.get('remetentes_txt'):
                self.data['remetentes_txt'] = Settings.DEFAULTS['remetentes_txt']
            if 'subject_keywords' not in self.data or self.data.get('subject_keywords') is None:
                self.data['subject_keywords'] = Settings.DEFAULTS['subject_keywords']
            
            # Resolve relative path of remetentes_txt to absolute based on app/exec directory
            self.data['remetentes_txt'] = self._resolve_path(self.data.get('remetentes_txt'))
        except Exception as e:
            print(f"[ERROR] Failed to load settings: {e}")

    def save(self):
        """Save settings to file with secure permissions and create backup"""
        try:
            # Save password to secure storage before saving file
            email_user = self.data.get('email_user', '')
            email_pass = self.data.get('email_pass', '')
            
            if email_user:
                if email_pass:
                    SecureStorage.save_password(email_user, email_pass)
                else:
                    # Delete password if empty
                    SecureStorage.delete_password(email_user)
            
            # Create directory if needed
            config_dir = os.path.dirname(self._path)
            os.makedirs(config_dir, exist_ok=True)
            
            # Create sanitized copy for JSON (no password)
            data_to_save = dict(self.data)
            data_to_save.pop('email_pass', None)  # Never save password to JSON
            
            # Save file
            with open(self._path, 'w', encoding='utf-8') as f:
                json.dump(data_to_save, f, indent=4, ensure_ascii=False)
            
            # Set secure file permissions (owner read/write only)
            if platform.system() != 'Windows':
                os.chmod(self._path, 0o600)
            
            # Create backup after saving
            self.backup()
        except Exception as e:
            print(f"[ERROR] Failed to save settings: {e}")

    def get(self, key):
        """Get a setting value by key"""
        return self.data.get(key, "")

    def set(self, key, value):
        """Set a setting value"""
        self.data[key] = value

    # Path utilities for assets in bundle --------------------------
    def _app_base_dir(self) -> Path:
        """Get the base directory of the application"""
        # In packaged execution (PyInstaller)
        if getattr(sys, 'frozen', False):
            try:
                # _MEIPASS (onefile) or executable directory (onedir)
                if hasattr(sys, '_MEIPASS') and sys._MEIPASS:
                    return Path(sys._MEIPASS)
            except Exception:
                pass
            return Path(sys.executable).parent
        # In development
        return Path(__file__).resolve().parents[3] if len(Path(__file__).resolve().parents) >= 3 else Path.cwd()

    def _resolve_path(self, p: str | None) -> str:
        """Resolve relative path to absolute based on app base directory"""
        if not p:
            return ''
        # If already absolute, keep it
        if os.path.isabs(p):
            return p
        base = self._app_base_dir()
        return str(base.joinpath(p))

    # Backup/restore utilities --------------------------
    def _config_dir(self) -> str:
        """Get configuration directory path"""
        return os.path.dirname(self._path)

    def _backups_dir(self) -> str:
        """Get backups directory path"""
        d = os.path.join(self._config_dir(), 'backups')
        os.makedirs(d, exist_ok=True)
        return d

    def backup(self):
        """Create backup of current settings (excluding sensitive data)"""
        try:
            # Create sanitized copy (no passwords)
            backup_data = dict(self.data)
            backup_data.pop('email_pass', None)  # Never backup passwords
            
            # Simple backup (latest)
            simple = os.path.join(self._config_dir(), 'settings.backup.json')
            with open(simple, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=4, ensure_ascii=False)
            
            # Set secure permissions
            if platform.system() != 'Windows':
                os.chmod(simple, 0o600)
            
            # Versioned backup by timestamp
            ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            versioned = os.path.join(self._backups_dir(), f'settings_{ts}.json')
            with open(versioned, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=4, ensure_ascii=False)
            
            # Set secure permissions
            if platform.system() != 'Windows':
                os.chmod(versioned, 0o600)
        except Exception as e:
            print(f"[ERROR] Failed to create settings backup: {e}")

    def load_backup(self) -> Dict[str, Any] | None:
        """Load settings from backup file"""
        try:
            simple = os.path.join(self._config_dir(), 'settings.backup.json')
            if os.path.exists(simple):
                with open(simple, 'r', encoding='utf-8') as f:
                    return json.load(f)
            # Fallback: get the most recent from backups
            bdir = self._backups_dir()
            candidates = [os.path.join(bdir, f) for f in os.listdir(bdir) 
                         if f.startswith('settings_') and f.endswith('.json')]
            if candidates:
                latest = max(candidates, key=os.path.getmtime)
                with open(latest, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"[ERROR] Failed to load settings backup: {e}")
        return None

