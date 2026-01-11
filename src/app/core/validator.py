"""
System prerequisites validation
Runs before starting processing to ensure all requirements are met
"""
import os
import imaplib
import socket
import sys
from typing import Dict, List, Tuple
import xml.etree.ElementTree as ET
from .printer import get_available_printers, get_default_printer


class SystemValidator:
    """Validates all requirements before processing"""
    
    def __init__(self, settings, log_func=None):
        self.settings = settings
        self.log = log_func or print
        self.errors = []
        self.warnings = []
        
    def validate_all(self) -> Tuple[bool, List[str], List[str]]:
        """
        Execute all validations
        
        Returns:
            Tuple of (success, errors, warnings)
        """
        self.errors.clear()
        self.warnings.clear()
        
        # Critical validations
        self._check_folders()
        self._check_imap_connection()
        self._check_printer()
        self._check_remetentes_file()
        self._check_permissions()
        self._check_disk_space()
        self._check_network_drives()
        
        # Configuration validations
        self._check_cnpj_format()
        self._check_keywords_config()
        self._check_excel_template()
        
        return len(self.errors) == 0, self.errors, self.warnings
    
    def _check_folders(self):
        """Verify all folders exist and are accessible"""
        folders = [
            ('folder_tmp', 'TEMP Folder'),
            ('folder_a', 'Company A Folder'),
            ('folder_b', 'Company B Folder'),
            ('folder_outros', 'Others Folder')
        ]
        
        for key, label in folders:
            path = self.settings.get(key)
            if not path:
                self.errors.append(f"❌ {label} not configured")
                continue
                
            if not os.path.exists(path):
                # Try to create
                try:
                    os.makedirs(path, exist_ok=True)
                    self.warnings.append(f"⚠️ {label} created: {path}")
                except Exception as e:
                    self.errors.append(f"❌ {label} does not exist and could not be created: {path}")
            else:
                # Test write permission
                test_file = os.path.join(path, '.test_permission.tmp')
                try:
                    with open(test_file, 'w') as f:
                        f.write('test')
                    os.remove(test_file)
                    self.log(f"✅ {label}: {path} [OK]")
                except Exception:
                    self.errors.append(f"❌ No write permission in {label}: {path}")
    
    def _check_imap_connection(self):
        """Test IMAP connection without login"""
        server = self.settings.get('imap_server')
        if not server:
            self.errors.append("❌ IMAP server not configured")
            return
            
        try:
            # Test connectivity
            socket.create_connection((server, 993), timeout=5)
            self.log(f"✅ IMAP server reachable: {server}")
            
            # Test login if credentials are available
            user = self.settings.get('email_user')
            password = self.settings.get('email_pass')
            
            if user and password:
                imap = imaplib.IMAP4_SSL(server)
                imap.login(user, password)
                imap.logout()
                self.log(f"✅ IMAP login successful: {user}")
            else:
                self.warnings.append("⚠️ Email credentials not configured")
                
        except socket.timeout:
            self.errors.append(f"❌ IMAP server not responding: {server}")
        except imaplib.IMAP4.error as e:
            self.errors.append(f"❌ IMAP login failed: {str(e)}")
        except Exception as e:
            self.errors.append(f"❌ IMAP connection error: {str(e)}")
    
    def _check_printer(self):
        """Verify printer is available (cross-platform)"""
        printer = self.settings.get('printer_name')
        
        try:
            available_printers = get_available_printers()
            
            if printer:
                if printer in available_printers:
                    self.log(f"✅ Configured printer: {printer}")
                else:
                    self.warnings.append(
                        f"⚠️ Printer '{printer}' not found. Available: {', '.join(available_printers[:5])}"
                    )
            else:
                default = get_default_printer()
                if default:
                    self.log(f"✅ Using default printer: {default}")
                else:
                    self.warnings.append("⚠️ No default printer found. PDFs will be saved but not printed.")
        except Exception as e:
            self.warnings.append(f"⚠️ Could not verify printers: {str(e)}")
    
    def _check_remetentes_file(self):
        """Verify remetentes file"""
        path = self.settings.get('remetentes_txt')
        if not path:
            self.warnings.append("⚠️ Remetentes file not configured - will accept emails from any sender")
            return
            
        if not os.path.exists(path):
            # Create empty file
            try:
                os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write("")
                self.warnings.append(f"⚠️ Remetentes file created empty: {path}")
            except Exception:
                self.errors.append(f"❌ Remetentes file does not exist: {path}")
        else:
            with open(path, 'r', encoding='utf-8') as f:
                remetentes = [l.strip() for l in f if l.strip()]
            
            if remetentes:
                self.log(f"✅ {len(remetentes)} authorized sender(s)")
            else:
                self.warnings.append("⚠️ Remetentes list is empty - will accept emails from any sender")
    
    def _check_permissions(self):
        """Verify special permissions needed"""
        # Check if can create subfolders
        test_folders = [
            (self.settings.get('folder_a'), 'RELATORIO'),
            (self.settings.get('folder_b'), 'RELATORIO'),
            (self.settings.get('folder_outros'), 'PDF')
        ]
        
        for base, subfolder in test_folders:
            if not base or not os.path.exists(base):
                continue
            
            full_path = os.path.join(base, subfolder)
            try:
                os.makedirs(full_path, exist_ok=True)
                self.log(f"✅ Subfolder {subfolder} in {os.path.basename(base)} [OK]")
            except Exception:
                self.warnings.append(f"⚠️ Could not create subfolder {subfolder} in {base}")
    
    def _check_disk_space(self):
        """Check available disk space"""
        import shutil
        
        paths = [
            self.settings.get('folder_tmp'),
            self.settings.get('folder_a'),
            self.settings.get('folder_b'),
            self.settings.get('folder_outros')
        ]
        
        checked = set()
        for path in paths:
            if not path or not os.path.exists(path):
                continue
            
            # Get drive root (cross-platform)
            if sys.platform == 'win32':
                drive = os.path.splitdrive(path)[0] or path
            else:
                # Unix-like: use mount point
                drive = path
                while drive != os.path.dirname(drive):
                    if os.path.ismount(drive):
                        break
                    drive = os.path.dirname(drive)
            
            if drive in checked:
                continue
            checked.add(drive)
            
            try:
                total, used, free = shutil.disk_usage(drive if sys.platform == 'win32' else path)
                free_gb = free / (1024**3)
                
                if free_gb < 1:
                    self.errors.append(f"❌ Insufficient space on {drive}: {free_gb:.1f}GB")
                elif free_gb < 5:
                    self.warnings.append(f"⚠️ Low space on {drive}: {free_gb:.1f}GB")
                else:
                    self.log(f"✅ Space on {drive}: {free_gb:.1f}GB free")
            except Exception:
                pass
    
    def _check_network_drives(self):
        """Verify network drives are mounted (cross-platform)"""
        for key in ['folder_tmp', 'folder_a', 'folder_b', 'folder_outros']:
            path = self.settings.get(key)
            if not path:
                continue
            
            # Detect network paths
            is_network = False
            if sys.platform == 'win32':
                # Windows: UNC paths (\\server\share) or mapped drives
                is_network = path.startswith('\\\\') or (len(path) > 1 and path[1] == ':')
            else:
                # Unix-like: check if path is on network mount
                is_network = path.startswith('/mnt/') or path.startswith('/media/') or '/network/' in path
            
            if is_network:
                try:
                    os.listdir(path)
                    self.log(f"✅ Network path accessible: {os.path.basename(path)}")
                except Exception:
                    self.errors.append(f"❌ Network path inaccessible: {path}")
    
    def _check_cnpj_format(self):
        """Validate CNPJ format (14 digits)"""
        import re
        cnpj_pattern = re.compile(r'^\d{14}$')
        
        for key in ['cnpj_a', 'cnpj_b']:
            cnpj = self.settings.get(key)
            if cnpj:
                if not cnpj_pattern.match(cnpj):
                    self.warnings.append(f"⚠️ {key.upper()} has invalid format: {cnpj} (expected: 14 digits)")
                else:
                    self.log(f"✅ {key.upper()}: {cnpj}")
    
    def _check_keywords_config(self):
        """Verify keywords configuration"""
        ignore = self.settings.get('ignore_keywords')
        subject = self.settings.get('subject_keywords')
        
        if not subject:
            self.warnings.append("⚠️ No required subject keywords - may process wrong emails")
        
        if not ignore:
            self.warnings.append("⚠️ No ignore keywords - may process cancellations")
    
    def _check_excel_template(self):
        """Verify Excel template if configured"""
        template = self.settings.get('excel_modelo')
        if template and not os.path.exists(template):
            self.warnings.append(f"⚠️ Excel template not found: {template}")


class XMLValidator:
    """Specific validator for NFe XML files"""
    
    @staticmethod
    def validate_nfe(xml_path: str) -> Tuple[bool, str]:
        """
        Validate basic NFe structure
        
        Args:
            xml_path: Path to XML file
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            tree = ET.parse(xml_path)
            ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}
            
            # Check required elements
            root = tree.find('.//nfe:NFe/nfe:infNFe', ns)
            if root is None:
                return False, "XML is not a valid NFe (missing infNFe)"
            
            # Required fields
            required = [
                ('.//nfe:emit/nfe:CNPJ', 'Supplier CNPJ'),
                ('.//nfe:emit/nfe:xNome', 'Supplier name'),
                ('.//nfe:ide/nfe:nNF', 'Invoice number'),
                ('.//nfe:total/nfe:ICMSTot/nfe:vNF', 'Total value')
            ]
            
            for xpath, field in required:
                elem = root.find(xpath, ns)
                if elem is None or not elem.text:
                    return False, f"Required field missing: {field}"
            
            # Check access key
            chave = root.attrib.get('Id', '')
            if not chave or len(chave) != 47:  # NFe + 44 digits
                return False, "Invalid access key"
            
            return True, "NFe valid"
            
        except ET.ParseError as e:
            return False, f"Malformed XML: {str(e)}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"


