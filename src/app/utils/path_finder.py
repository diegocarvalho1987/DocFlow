"""
Module to find and validate Nextcloud/synced folder paths
Includes fallback logic to general folder in case of error
"""
import os
from pathlib import Path
from typing import Tuple, Optional

# Fallback folder when configured folders are not available
FALLBACK_FOLDER = os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'Fallback')

# Known default paths to search (generic examples)
KNOWN_BASE_PATHS = [
    os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow'),
    os.path.join(os.path.expanduser('~'), 'Nextcloud'),
    os.path.join(os.path.expanduser('~'), 'Documents', 'Nextcloud'),
]

# Generic folder names to search for (user-configurable)
FOLDER_A_NAME = "CompanyA"
FOLDER_B_NAME = "CompanyB"


def find_synced_folder(folder_name: str, base_paths: list = None) -> Optional[str]:
    """
    Search for a synced folder (CompanyA or CompanyB) within known base paths.
    
    Args:
        folder_name: Name of folder to search for (e.g., "CompanyA" or "CompanyB")
        base_paths: List of base paths to search. If None, uses KNOWN_BASE_PATHS.
    
    Returns:
        Full path of found folder, or None if not found.
    """
    if base_paths is None:
        base_paths = KNOWN_BASE_PATHS
    
    # Search in base paths
    for base in base_paths:
        if not os.path.exists(base):
            continue
        
        # Try direct path: base/folder_name
        candidate = os.path.join(base, folder_name)
        if os.path.exists(candidate) and os.path.isdir(candidate):
            return candidate
        
        # Search recursively for folder_name within base (limited depth)
        try:
            for root, dirs, files in os.walk(base):
                if folder_name in dirs:
                    candidate = os.path.join(root, folder_name)
                    if os.path.isdir(candidate):
                        return candidate
                # Limit depth to avoid slow searches
                if root != base and os.path.relpath(root, base).count(os.sep) > 2:
                    break
        except Exception:
            continue
    
    return None


def find_synced_paths() -> Tuple[Optional[str], Optional[str]]:
    """
    Search for synced folder paths (CompanyA and CompanyB).
    
    Returns:
        Tuple (folder_a_path, folder_b_path). Can be (None, None) if not found.
    """
    folder_a_path = find_synced_folder(FOLDER_A_NAME)
    folder_b_path = find_synced_folder(FOLDER_B_NAME)
    return (folder_a_path, folder_b_path)


def validate_path(path: str) -> bool:
    """
    Validate if a path exists and is an accessible directory.
    
    Args:
        path: Path to validate
    
    Returns:
        True if path is valid, False otherwise
    """
    if not path:
        return False
    try:
        return os.path.exists(path) and os.path.isdir(path) and os.access(path, os.W_OK)
    except Exception:
        return False


def validate_and_fix_paths(folder_a: str, folder_b: str, log=None, settings=None) -> Tuple[str, str, bool, bool]:
    """
    Validate CompanyA and CompanyB paths, and try to fix automatically if necessary.
    
    Args:
        folder_a: Configured path for CompanyA
        folder_b: Configured path for CompanyB
        log: Optional log function
        settings: Optional Settings object to save updated paths
    
    Returns:
        Tuple (new_folder_a, new_folder_b, folder_a_updated, folder_b_updated)
        where booleans indicate if paths were automatically updated.
    """
    if log is None:
        log = lambda x: None
    folder_a_updated = False
    folder_b_updated = False
    new_folder_a = folder_a
    new_folder_b = folder_b
    
    # Validate CompanyA
    if not validate_path(folder_a):
        log(f"[WARNING] CompanyA path invalid: {folder_a}. Searching automatically...")
        folder_a_found = find_synced_folder(FOLDER_A_NAME)
        if folder_a_found:
            new_folder_a = folder_a_found
            folder_a_updated = True
            log(f"[INFO] CompanyA folder found: {new_folder_a}")
            if settings:
                settings.set('folder_a', new_folder_a)
                settings.save()
    else:
        log(f"[INFO] CompanyA path valid: {folder_a}")
    
    # Validate CompanyB
    if not validate_path(folder_b):
        log(f"[WARNING] CompanyB path invalid: {folder_b}. Searching automatically...")
        folder_b_found = find_synced_folder(FOLDER_B_NAME)
        if folder_b_found:
            new_folder_b = folder_b_found
            folder_b_updated = True
            log(f"[INFO] CompanyB folder found: {new_folder_b}")
            if settings:
                settings.set('folder_b', new_folder_b)
                settings.save()
    else:
        log(f"[INFO] CompanyB path valid: {folder_b}")
    
    return (new_folder_a, new_folder_b, folder_a_updated, folder_b_updated)


def get_safe_destination(configured_path: str, folder_type: str = "Company") -> str:
    """
    Returns a safe path to save files.
    If configured path is not valid, returns fallback folder.
    
    Args:
        configured_path: Configured path (CompanyA or CompanyB)
        folder_type: Folder type ("CompanyA" or "CompanyB") for log messages
    
    Returns:
        Valid path to save files (configured or fallback)
    """
    if validate_path(configured_path):
        return configured_path
    
    # Try to find automatically
    folder_name = FOLDER_A_NAME if "CompanyA" in folder_type or folder_type == "CompanyA" else FOLDER_B_NAME
    found = find_synced_folder(folder_name)
    
    if found:
        return found
    
    # Use fallback
    return FALLBACK_FOLDER


def ensure_fallback_folder(log=None) -> bool:
    """
    Ensure fallback folder exists and is accessible.
    
    Args:
        log: Optional log function
    
    Returns:
        True if folder is available, False otherwise
    """
    if log is None:
        log = lambda x: None
    try:
        if not os.path.exists(FALLBACK_FOLDER):
            os.makedirs(FALLBACK_FOLDER, exist_ok=True)
        return os.path.isdir(FALLBACK_FOLDER) and os.access(FALLBACK_FOLDER, os.W_OK)
    except Exception:
        return False
