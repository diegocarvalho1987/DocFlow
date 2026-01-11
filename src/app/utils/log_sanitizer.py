"""
Sanitize sensitive data from log messages
Prevents sensitive information from appearing in log files
"""
import re
from typing import Any


class LogSanitizer:
    """Sanitize sensitive data in log messages"""
    
    # Patterns for sensitive data
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    CNPJ_PATTERN = re.compile(r'\b\d{14}\b')  # 14 digits (CNPJ/Tax ID)
    PASSWORD_PATTERN = re.compile(
        r'(password|senha|pass|pwd)\s*[:=]\s*["\']?([^"\'\s]+)["\']?', 
        re.IGNORECASE
    )
    # Pattern for email addresses in various formats
    EMAIL_IN_TEXT = re.compile(r'([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})')
    
    @staticmethod
    def sanitize(message: str) -> str:
        """
        Remove or mask sensitive data from log message
        
        Args:
            message: Original log message
        
        Returns:
            Sanitized message with sensitive data masked
        """
        if not message:
            return message
        
        # Mask email addresses (keep domain visible for debugging)
        def mask_email(match):
            email = match.group(0)
            parts = email.split('@')
            if len(parts) == 2:
                username = parts[0]
                domain = parts[1]
                # Show first 2 chars, mask the rest
                masked_user = username[:2] + '***' if len(username) > 2 else '***'
                return f"{masked_user}@{domain}"
            return "***@***"
        
        message = LogSanitizer.EMAIL_PATTERN.sub(mask_email, message)
        message = LogSanitizer.EMAIL_IN_TEXT.sub(
            lambda m: f"{m.group(1)[:2]}***@{m.group(2)}" if len(m.group(1)) > 2 else f"***@{m.group(2)}",
            message
        )
        
        # Mask CNPJs (keep first 3 and last 2 digits for identification)
        def mask_cnpj(match):
            cnpj = match.group(0)
            if len(cnpj) == 14:
                return f"{cnpj[:3]}***{cnpj[-2:]}"
            return "***"
        
        message = LogSanitizer.CNPJ_PATTERN.sub(mask_cnpj, message)
        
        # Mask passwords in key=value patterns
        message = LogSanitizer.PASSWORD_PATTERN.sub(r'\1: ***', message)
        
        return message
    
    @staticmethod
    def sanitize_dict(data: dict) -> dict:
        """
        Sanitize sensitive keys in dictionary
        
        Args:
            data: Dictionary to sanitize
        
        Returns:
            Dictionary with sensitive values masked
        """
        sensitive_keys = ['password', 'senha', 'pass', 'pwd', 'email_pass', 'api_key', 'token']
        sanitized = {}
        
        for key, value in data.items():
            key_lower = key.lower()
            if any(sk in key_lower for sk in sensitive_keys):
                sanitized[key] = '***'
            elif isinstance(value, str):
                sanitized[key] = LogSanitizer.sanitize(value)
            elif isinstance(value, dict):
                sanitized[key] = LogSanitizer.sanitize_dict(value)
            else:
                sanitized[key] = value
        
        return sanitized


