"""
Cross-platform printer module for DocFlow
Supports Windows, Linux, and macOS printing
"""
import os
import sys
import subprocess
from typing import Optional, List


def get_available_printers() -> List[str]:
    """
    Get list of available printers for the current platform
    
    Returns:
        List of printer names
    """
    printers = []
    
    try:
        if sys.platform == 'win32':
            # Windows: use win32print if available
            try:
                import win32print
                printer_info = win32print.EnumPrinters(2)  # PRINTER_ENUM_LOCAL
                printers = [p[2] for p in printer_info]
            except ImportError:
                # Fallback: use wmic command
                try:
                    result = subprocess.run(
                        ['wmic', 'printer', 'get', 'name'],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    printers = [line.strip() for line in result.stdout.split('\n') 
                              if line.strip() and line.strip() != 'Name']
                except Exception:
                    pass
        
        elif sys.platform in ('linux', 'darwin'):
            # Linux/macOS: use lpstat command (CUPS)
            try:
                result = subprocess.run(
                    ['lpstat', '-p'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    # Parse lpstat output: "printer name is idle..."
                    printers = [line.split()[1] for line in result.stdout.split('\n')
                              if line.startswith('printer') and 'is' in line]
            except FileNotFoundError:
                # Try alternative: lpstat -a (available printers)
                try:
                    result = subprocess.run(
                        ['lpstat', '-a'],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        printers = [line.split()[0] for line in result.stdout.split('\n')
                                  if line.strip()]
                except Exception:
                    pass
            except Exception:
                pass
    
    except Exception:
        pass
    
    return printers


def get_default_printer() -> Optional[str]:
    """
    Get the default printer name for the current platform
    
    Returns:
        Default printer name or None if not found
    """
    try:
        if sys.platform == 'win32':
            try:
                import win32print
                return win32print.GetDefaultPrinter()
            except ImportError:
                # Fallback: use PowerShell
                try:
                    result = subprocess.run(
                        ['powershell', '-Command', 
                         '(Get-CimInstance Win32_Printer | Where-Object {$_.Default -eq $true}).Name'],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        return result.stdout.strip()
                except Exception:
                    pass
        
        elif sys.platform in ('linux', 'darwin'):
            # Linux/macOS: use lpstat -d
            try:
                result = subprocess.run(
                    ['lpstat', '-d'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    # Parse: "system default destination: printer_name"
                    for line in result.stdout.split('\n'):
                        if 'default destination' in line.lower():
                            parts = line.split(':')
                            if len(parts) > 1:
                                return parts[1].strip()
            except Exception:
                pass
    
    except Exception:
        pass
    
    return None


def print_pdf(pdf_path: str, printer_name: Optional[str] = None, log_func=None) -> bool:
    """
    Print a PDF file using the specified printer or default printer
    
    Args:
        pdf_path: Path to the PDF file
        printer_name: Name of the printer (None for default)
        log_func: Optional logging function
    
    Returns:
        True if print command was sent successfully, False otherwise
    """
    if not os.path.exists(pdf_path):
        if log_func:
            log_func(f"[ERROR] PDF file not found: {pdf_path}")
        return False
    
    try:
        if sys.platform == 'win32':
            # Windows: use win32api if available, otherwise use command line
            try:
                import win32api
                import win32print
                
                if not printer_name:
                    printer_name = win32print.GetDefaultPrinter()
                
                win32api.ShellExecute(
                    0,
                    'print',
                    pdf_path,
                    f'/d:"{printer_name}"',
                    '.',
                    0
                )
                
                if log_func:
                    log_func(f"PDF sent to printer: {os.path.basename(pdf_path)}")
                return True
                
            except ImportError:
                # Fallback: use command line
                if not printer_name:
                    printer_name = get_default_printer()
                
                if printer_name:
                    # Use PowerShell to print
                    try:
                        subprocess.run(
                            ['powershell', '-Command',
                             f'Start-Process -FilePath "{pdf_path}" -Verb Print'],
                            timeout=10
                        )
                        if log_func:
                            log_func(f"PDF sent to default printer: {os.path.basename(pdf_path)}")
                        return True
                    except Exception as e:
                        if log_func:
                            log_func(f"[ERROR] Failed to print PDF: {e}")
                        return False
        
        elif sys.platform in ('linux', 'darwin'):
            # Linux/macOS: use lp command (CUPS)
            cmd = ['lp']
            
            if printer_name:
                cmd.extend(['-d', printer_name])
            
            cmd.append(pdf_path)
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    if log_func:
                        log_func(f"PDF sent to printer: {os.path.basename(pdf_path)}")
                    return True
                else:
                    if log_func:
                        log_func(f"[ERROR] Print command failed: {result.stderr}")
                    return False
                    
            except FileNotFoundError:
                if log_func:
                    log_func("[WARNING] lp command not found. CUPS may not be installed.")
                return False
            except Exception as e:
                if log_func:
                    log_func(f"[ERROR] Failed to print PDF: {e}")
                return False
    
    except Exception as e:
        if log_func:
            log_func(f"[ERROR] Unexpected error printing PDF: {e}")
        return False
    
    return False


def is_printer_available(printer_name: str) -> bool:
    """
    Check if a specific printer is available
    
    Args:
        printer_name: Name of the printer to check
    
    Returns:
        True if printer is available, False otherwise
    """
    available_printers = get_available_printers()
    return printer_name in available_printers


