"""
Secure storage for sensitive credentials using OS keyring
Provides encrypted storage for passwords and sensitive data
"""
import keyring
import platform
import sys

class SecureStorage:
    """Secure storage using OS keyring/keychain"""
    
    SERVICE_NAME = "DocFlow"
    
    @staticmethod
    def is_available() -> bool:
        """Check if keyring backend is available"""
        try:
            # Test if keyring works
            test_key = SecureStorage.SERVICE_NAME + "_test"
            keyring.set_password(SecureStorage.SERVICE_NAME, test_key, "test")
            keyring.delete_password(SecureStorage.SERVICE_NAME, test_key)
            return True
        except Exception:
            return False
    
    @staticmethod
    def save_password(account: str, password: str) -> bool:
        """
        Save password to OS keyring
        
        Args:
            account: Account identifier (e.g., email address)
            password: Password to store
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not password:
                # Delete if password is empty
                SecureStorage.delete_password(account)
                return True
            
            keyring.set_password(SecureStorage.SERVICE_NAME, account, password)
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save password to keyring: {e}")
            return False
    
    @staticmethod
    def get_password(account: str) -> str:
        """
        Retrieve password from OS keyring
        
        Args:
            account: Account identifier
        
        Returns:
            Password string or empty string if not found
        """
        try:
            password = keyring.get_password(SecureStorage.SERVICE_NAME, account)
            return password or ""
        except Exception as e:
            print(f"[ERROR] Failed to get password from keyring: {e}")
            return ""
    
    @staticmethod
    def delete_password(account: str) -> bool:
        """
        Delete password from keyring
        
        Args:
            account: Account identifier
        
        Returns:
            True if successful or password didn't exist
        """
        try:
            keyring.delete_password(SecureStorage.SERVICE_NAME, account)
            return True
        except keyring.errors.PasswordDeleteError:
            # Password doesn't exist, that's okay
            return True
        except Exception as e:
            print(f"[ERROR] Failed to delete password from keyring: {e}")
            return False
    
    @staticmethod
    def get_keyring_backend_info() -> str:
        """Get information about the keyring backend being used"""
        try:
            backend = keyring.get_keyring()
            return f"{backend.__class__.__module__}.{backend.__class__.__name__}"
        except Exception:
            return "Unknown"


