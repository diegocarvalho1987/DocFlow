"""
Input validation utilities
Validates user inputs to prevent security issues
"""
import re
import os
from pathlib import Path


class InputValidator:
    """Input validation for security and data integrity"""
    
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    CNPJ_REGEX = re.compile(r'^\d{14}$')
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    MAX_PATH_LENGTH = 260  # Windows MAX_PATH limit
    
    @staticmethod
    def validate_email(email: str) -> tuple[bool, str]:
        """
        Validate email format
        
        Args:
            email: Email address to validate
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not email:
            return False, "Email is required"
        
        email = email.strip()
        if len(email) > 254:  # RFC 5321 limit
            return False, "Email address too long"
        
        if not InputValidator.EMAIL_REGEX.match(email):
            return False, "Invalid email format"
        
        return True, ""
    
    @staticmethod
    def validate_cnpj(cnpj: str) -> tuple[bool, str]:
        """
        Validate CNPJ format (14 digits)
        
        Args:
            cnpj: CNPJ to validate (can be empty)
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not cnpj:
            return True, ""  # Optional field
        
        cnpj = cnpj.strip().replace('.', '').replace('/', '').replace('-', '')
        if not InputValidator.CNPJ_REGEX.match(cnpj):
            return False, "CNPJ must be 14 digits"
        
        return True, ""
    
    @staticmethod
    def validate_path(path: str, must_exist: bool = False, allow_network: bool = True) -> tuple[bool, str]:
        """
        Validate and sanitize file path
        
        Args:
            path: Path to validate
            must_exist: If True, path must exist
            allow_network: If True, allow network paths
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not path:
            return False, "Path is required"
        
        path = path.strip()
        
        # Check length
        if len(path) > InputValidator.MAX_PATH_LENGTH:
            return False, f"Path too long (max {InputValidator.MAX_PATH_LENGTH} characters)"
        
        # Prevent path traversal attacks
        if '..' in path or (os.path.sep == '/' and path.startswith('/') and not allow_network):
            # Allow absolute paths on Unix, but check for traversal
            normalized = os.path.normpath(path)
            if '..' in normalized or normalized != os.path.normpath(path):
                return False, "Invalid path (path traversal detected)"
        
        # Check for dangerous characters (Windows)
        if os.name == 'nt':
            dangerous_chars = ['<', '>', ':', '"', '|', '?', '*']
            if any(char in path for char in dangerous_chars):
                return False, "Path contains invalid characters"
        
        # Check if exists if required
        if must_exist and not os.path.exists(path):
            return False, "Path does not exist"
        
        return True, ""
    
    @staticmethod
    def validate_file_size(file_path: str) -> tuple[bool, str]:
        """
        Validate file size is within limits
        
        Args:
            file_path: Path to file
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            if not os.path.exists(file_path):
                return False, "File does not exist"
            
            size = os.path.getsize(file_path)
            if size > InputValidator.MAX_FILE_SIZE:
                max_mb = InputValidator.MAX_FILE_SIZE / 1024 / 1024
                return False, f"File too large (max {max_mb}MB)"
            
            if size == 0:
                return False, "File is empty"
            
            return True, ""
        except Exception as e:
            return False, f"Could not check file size: {str(e)}"
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Sanitize filename to prevent directory traversal
        
        Args:
            filename: Original filename
        
        Returns:
            Sanitized filename
        """
        # Remove path components
        filename = os.path.basename(filename)
        
        # Remove dangerous characters
        dangerous_chars = ['<', '>', ':', '"', '|', '?', '*', '\\', '/']
        for char in dangerous_chars:
            filename = filename.replace(char, '_')
        
        # Limit length
        if len(filename) > 255:
            name, ext = os.path.splitext(filename)
            filename = name[:250] + ext
        
        return filename


