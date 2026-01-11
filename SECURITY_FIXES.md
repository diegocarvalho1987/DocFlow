# Security Fixes Implementation Plan

## Overview
This document outlines the implementation of security fixes for DocFlow to address vulnerabilities identified in the security audit.

---

## Fix 1: Encrypted Password Storage

### Implementation: Use OS Keyring

**File:** `src/app/utils/secure_storage.py` (NEW)

```python
"""
Secure storage for sensitive credentials using OS keyring
"""
import keyring
import getpass
import platform

class SecureStorage:
    SERVICE_NAME = "DocFlow"
    
    @staticmethod
    def save_password(account: str, password: str):
        """Save password to OS keyring"""
        keyring.set_password(SecureStorage.SERVICE_NAME, account, password)
    
    @staticmethod
    def get_password(account: str) -> str:
        """Retrieve password from OS keyring"""
        return keyring.get_password(SecureStorage.SERVICE_NAME, account) or ""
    
    @staticmethod
    def delete_password(account: str):
        """Delete password from keyring"""
        try:
            keyring.delete_password(SecureStorage.SERVICE_NAME, account)
        except keyring.errors.PasswordDeleteError:
            pass
```

**Update:** `src/app/utils/config.py`
- Remove `email_pass` from JSON storage
- Use SecureStorage for password operations
- Never save password to file

**Dependencies:**
```txt
keyring>=24.0.0
```

---

## Fix 2: File Permissions

### Implementation: Secure File Creation

**Update:** `src/app/utils/config.py`

```python
def save(self):
    """Save settings to file with secure permissions"""
    try:
        # Create directory if needed
        os.makedirs(os.path.dirname(self._path), exist_ok=True)
        
        # Save file
        with open(self._path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)
        
        # Set secure permissions (owner read/write only)
        if platform.system() != 'Windows':
            os.chmod(self._path, 0o600)
        
        # Create backup (excluding sensitive data)
        self.backup()
    except Exception as e:
        print(f"[ERROR] Failed to save settings: {e}")
```

---

## Fix 3: Mask Sensitive Data in Logs

### Implementation: Log Sanitization

**File:** `src/app/utils/log_sanitizer.py` (NEW)

```python
"""
Sanitize sensitive data from log messages
"""
import re
from typing import Any

class LogSanitizer:
    # Patterns for sensitive data
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    CNPJ_PATTERN = re.compile(r'\b\d{14}\b')  # 14 digits
    PASSWORD_PATTERN = re.compile(r'(password|senha|pass)\s*[:=]\s*["\']?([^"\'\s]+)["\']?', re.IGNORECASE)
    
    @staticmethod
    def sanitize(message: str) -> str:
        """Remove or mask sensitive data from log message"""
        # Mask emails
        message = LogSanitizer.EMAIL_PATTERN.sub(lambda m: f"{m.group(0)[:3]}***@{m.group(0).split('@')[1]}", message)
        
        # Mask CNPJs (keep first 3 and last 2 digits)
        message = LogSanitizer.CNPJ_PATTERN.sub(
            lambda m: f"{m.group(0)[:3]}***{m.group(0)[-2:]}", 
            message
        )
        
        # Mask passwords
        message = LogSanitizer.PASSWORD_PATTERN.sub(r'\1: ***', message)
        
        return message
```

**Update:** `src/app/utils/logger.py`
- Apply sanitization before logging

---

## Fix 4: Input Validation

### Implementation: Validators Module

**File:** `src/app/utils/validators.py` (NEW)

```python
"""
Input validation utilities
"""
import re
import os
from pathlib import Path

class InputValidator:
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    CNPJ_REGEX = re.compile(r'^\d{14}$')
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    
    @staticmethod
    def validate_email(email: str) -> tuple[bool, str]:
        """Validate email format"""
        if not email:
            return False, "Email is required"
        if not InputValidator.EMAIL_REGEX.match(email):
            return False, "Invalid email format"
        return True, ""
    
    @staticmethod
    def validate_cnpj(cnpj: str) -> tuple[bool, str]:
        """Validate CNPJ format (14 digits)"""
        if not cnpj:
            return True, ""  # Optional
        if not InputValidator.CNPJ_REGEX.match(cnpj):
            return False, "CNPJ must be 14 digits"
        return True, ""
    
    @staticmethod
    def validate_path(path: str, must_exist: bool = False) -> tuple[bool, str]:
        """Validate and sanitize file path"""
        if not path:
            return False, "Path is required"
        
        # Prevent path traversal
        if '..' in path or path.startswith('/'):
            return False, "Invalid path"
        
        # Check if exists if required
        if must_exist and not os.path.exists(path):
            return False, "Path does not exist"
        
        return True, ""
    
    @staticmethod
    def validate_file_size(file_path: str) -> tuple[bool, str]:
        """Validate file size is within limits"""
        try:
            size = os.path.getsize(file_path)
            if size > InputValidator.MAX_FILE_SIZE:
                return False, f"File too large (max {InputValidator.MAX_FILE_SIZE / 1024 / 1024}MB)"
            return True, ""
        except Exception:
            return False, "Could not check file size"
```

---

## Fix 5: Secure Backups

### Implementation: Exclude Sensitive Data

**Update:** `src/app/utils/config.py` - `backup()` method

```python
def backup(self):
    """Create backup excluding sensitive data"""
    try:
        # Create sanitized copy (no passwords)
        backup_data = dict(self.data)
        backup_data.pop('email_pass', None)  # Never backup passwords
        
        # Simple backup
        simple = os.path.join(self._config_dir(), 'settings.backup.json')
        with open(simple, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, indent=4, ensure_ascii=False)
        
        # Set permissions
        if platform.system() != 'Windows':
            os.chmod(simple, 0o600)
        
        # Versioned backup
        ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        versioned = os.path.join(self._backups_dir(), f'settings_{ts}.json')
        with open(versioned, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, indent=4, ensure_ascii=False)
        
        if platform.system() != 'Windows':
            os.chmod(versioned, 0o600)
    except Exception as e:
        print(f"[ERROR] Failed to create settings backup: {e}")
```

---

## Fix 6: Audit Logging

### Implementation: Audit Trail

**File:** `src/app/utils/audit_logger.py` (NEW)

```python
"""
Audit logging for compliance and security
"""
import os
import json
import datetime
from pathlib import Path

class AuditLogger:
    AUDIT_DIR = os.path.join(os.path.expanduser('~'), '.docflow', 'audit')
    
    @staticmethod
    def _ensure_dir():
        os.makedirs(AuditLogger.AUDIT_DIR, exist_ok=True)
        if platform.system() != 'Windows':
            os.chmod(AuditLogger.AUDIT_DIR, 0o700)
    
    @staticmethod
    def log_event(event_type: str, details: dict, user: str = "system"):
        """Log security/audit event"""
        AuditLogger._ensure_dir()
        
        event = {
            'timestamp': datetime.datetime.now().isoformat(),
            'event_type': event_type,
            'user': user,
            'details': details
        }
        
        # Sanitize details (no passwords)
        sanitized = {k: v for k, v in details.items() if 'pass' not in k.lower()}
        event['details'] = sanitized
        
        # Append to daily audit log
        date = datetime.datetime.now().strftime('%Y-%m-%d')
        log_file = os.path.join(AuditLogger.AUDIT_DIR, f'audit_{date}.jsonl')
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event) + '\n')
        
        # Set permissions
        if platform.system() != 'Windows':
            os.chmod(log_file, 0o600)
```

**Events to log:**
- Configuration changes
- Processing start/stop
- File access
- Error events
- Login attempts

---

## Fix 7: LGPD Compliance Features

### Implementation: Data Management

**File:** `src/app/utils/lgpd_compliance.py` (NEW)

```python
"""
LGPD compliance utilities
"""
import os
import shutil
from datetime import datetime, timedelta

class LGPDCompliance:
    @staticmethod
    def delete_user_data(user_id: str = "default"):
        """Delete all user data (LGPD Article 18 - Right to deletion)"""
        config_dir = os.path.join(os.path.expanduser('~'), '.docflow')
        
        # Delete settings (except will need to keep structure)
        settings_file = os.path.join(config_dir, 'settings.json')
        if os.path.exists(settings_file):
            # Clear sensitive data only
            # Keep structure but remove personal data
            pass
        
        # Delete logs older than retention period
        LGPDCompliance._cleanup_old_logs()
    
    @staticmethod
    def _cleanup_old_logs(retention_days: int = 90):
        """Delete logs older than retention period"""
        logs_dir = os.path.join(os.path.expanduser('~'), '.docflow', 'logs')
        if not os.path.exists(logs_dir):
            return
        
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        for file in os.listdir(logs_dir):
            file_path = os.path.join(logs_dir, file)
            if os.path.isfile(file_path):
                file_date = datetime.fromtimestamp(os.path.getmtime(file_path))
                if file_date < cutoff_date:
                    os.remove(file_path)
    
    @staticmethod
    def export_user_data(user_id: str = "default") -> dict:
        """Export user data (LGPD Article 18 - Right to portability)"""
        # Return sanitized data export
        return {
            'export_date': datetime.now().isoformat(),
            'settings': {},  # Non-sensitive settings only
            'processing_history': []  # If implemented
        }
```

---

## Implementation Order

1. **Week 1: Critical Fixes**
   - Fix 1: Encrypted password storage
   - Fix 2: File permissions
   - Fix 3: Log sanitization

2. **Week 2: High Priority**
   - Fix 4: Input validation
   - Fix 5: Secure backups

3. **Week 3: Compliance**
   - Fix 6: Audit logging
   - Fix 7: LGPD features

---

## Testing Checklist

- [ ] Passwords not in JSON files
- [ ] File permissions set correctly
- [ ] Logs don't contain sensitive data
- [ ] Input validation works
- [ ] Backups exclude passwords
- [ ] Audit logs created
- [ ] LGPD features functional

---

## Dependencies to Add

```txt
keyring>=24.0.0
cryptography>=41.0.0  # For future encryption needs
```


