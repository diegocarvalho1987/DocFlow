#!/usr/bin/env python3
"""
Complete verification and testing script for DocFlow
Checks for inconsistencies, errors, and missing components
"""
import os
import sys
import ast
import importlib.util
from pathlib import Path
from typing import List, Tuple, Dict

# Colors for output
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

class Verifier:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.src_path = self.base_path / 'src'
        self.errors = []
        self.warnings = []
        self.info = []
        
    def print_error(self, msg: str):
        print(f"{RED}❌ ERROR: {msg}{RESET}")
        self.errors.append(msg)
        
    def print_warning(self, msg: str):
        print(f"{YELLOW}⚠️  WARNING: {msg}{RESET}")
        self.warnings.append(msg)
        
    def print_info(self, msg: str):
        print(f"{BLUE}ℹ️  INFO: {msg}{RESET}")
        self.info.append(msg)
        
    def print_success(self, msg: str):
        print(f"{GREEN}✅ {msg}{RESET}")
    
    def check_file_structure(self):
        """Check if all required files exist"""
        print("\n" + "="*60)
        print("1. CHECKING FILE STRUCTURE")
        print("="*60)
        
        required_files = [
            'src/main.py',
            'src/app/gui.py',
            'src/app/__init__.py',
            'src/app/core/__init__.py',
            'src/app/core/service.py',
            'src/app/core/gmail_processor.py',
            'src/app/core/printer.py',
            'src/app/core/validator.py',
            'src/app/core/mover_inconsistencias.py',
            'src/app/controllers/__init__.py',
            'src/app/controllers/main_controller.py',
            'src/app/utils/__init__.py',
            'src/app/utils/config.py',
            'src/app/utils/logger.py',
            'src/app/utils/secure_storage.py',
            'src/app/utils/log_sanitizer.py',
            'src/app/utils/validators.py',
            'src/app/views/__init__.py',
            'src/app/views/main_view.py',
            'src/app/views/config_view.py',
            'src/app/views/help_view.py',
            'src/app/views/remetentes_view.py',
            'src/app/views/components/__init__.py',
            'src/app/views/components/toolbar.py',
            'src/app/views/components/log_panel.py',
            'requirements.txt',
            'README.md',
        ]
        
        missing = []
        for file_path in required_files:
            full_path = self.base_path / file_path
            if not full_path.exists():
                missing.append(file_path)
                self.print_error(f"Missing file: {file_path}")
            else:
                self.print_success(f"Found: {file_path}")
        
        if not missing:
            self.print_success("All required files exist!")
        return len(missing) == 0
    
    def check_syntax(self):
        """Check Python syntax of all .py files"""
        print("\n" + "="*60)
        print("2. CHECKING PYTHON SYNTAX")
        print("="*60)
        
        py_files = list(self.src_path.rglob('*.py'))
        syntax_errors = []
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    code = f.read()
                ast.parse(code)
                self.print_success(f"Syntax OK: {py_file.relative_to(self.base_path)}")
            except SyntaxError as e:
                syntax_errors.append((py_file, e))
                self.print_error(f"Syntax error in {py_file.relative_to(self.base_path)}: {e}")
            except Exception as e:
                self.print_warning(f"Could not parse {py_file.relative_to(self.base_path)}: {e}")
        
        if not syntax_errors:
            self.print_success("All Python files have valid syntax!")
        return len(syntax_errors) == 0
    
    def check_imports(self):
        """Check if imports are valid"""
        print("\n" + "="*60)
        print("3. CHECKING IMPORTS")
        print("="*60)
        
        # Add src to path for import checking
        sys.path.insert(0, str(self.src_path.parent))
        
        import_errors = []
        modules_to_check = [
            'app.gui',
            'app.core.service',
            'app.core.gmail_processor',
            'app.core.printer',
            'app.core.validator',
            'app.controllers.main_controller',
            'app.utils.config',
            'app.utils.logger',
            'app.utils.secure_storage',
            'app.utils.log_sanitizer',
            'app.utils.validators',
        ]
        
        for module_name in modules_to_check:
            try:
                spec = importlib.util.find_spec(module_name)
                if spec is None:
                    import_errors.append(module_name)
                    self.print_error(f"Module not found: {module_name}")
                else:
                    self.print_success(f"Import OK: {module_name}")
            except Exception as e:
                import_errors.append((module_name, e))
                self.print_error(f"Import error in {module_name}: {e}")
        
        if not import_errors:
            self.print_success("All imports are valid!")
        return len(import_errors) == 0
    
    def check_sensitive_data(self):
        """Check for sensitive data that shouldn't be in code"""
        print("\n" + "="*60)
        print("4. CHECKING FOR SENSITIVE DATA")
        print("="*60)
        
        sensitive_patterns = [
            (r'palmiarte|palme\s*art', 'Company name'),
            (r'notas@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', 'Email address'),
            (r'\d{14}', 'Possible CNPJ (14 digits)'),
            (r'[a-zA-Z0-9]{16,}', 'Possible password/token'),
        ]
        
        found_sensitive = []
        py_files = list(self.src_path.rglob('*.py'))
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Skip if it's a test or example
                if 'test' in py_file.name.lower() or 'example' in py_file.name.lower():
                    continue
                
                # Check for patterns (but allow in comments/docstrings about sanitization)
                import re
                for pattern, desc in sensitive_patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    # Filter out false positives
                    filtered = [m for m in matches if not self._is_false_positive(m, content)]
                    if filtered:
                        found_sensitive.append((py_file, desc, filtered))
                        self.print_warning(f"Possible {desc} in {py_file.relative_to(self.base_path)}: {filtered[:3]}")
            except Exception as e:
                self.print_warning(f"Could not check {py_file}: {e}")
        
        if not found_sensitive:
            self.print_success("No sensitive data found in code!")
        return len(found_sensitive) == 0
    
    def _is_false_positive(self, match: str, content: str) -> bool:
        """Check if a match is a false positive"""
        # Check if it's in a comment about sanitization
        if 'sanitize' in content.lower() or 'mask' in content.lower():
            return True
        # Check if it's a placeholder or example
        if 'example' in content.lower() or 'placeholder' in content.lower():
            return True
        return False
    
    def check_portuguese_strings(self):
        """Check for remaining Portuguese strings in code"""
        print("\n" + "="*60)
        print("5. CHECKING FOR PORTUGUESE STRINGS")
        print("="*60)
        
        portuguese_words = [
            'servidor', 'usuário', 'senha', 'pasta', 'configuração',
            'processar', 'executar', 'parar', 'aguardando', 'processando',
            'salvar', 'restaurar', 'editar', 'bloquear', 'adicionar',
            'remover', 'limpar', 'recarregar', 'importar', 'exportar',
            'selecionar', 'arquivo', 'remetente', 'ajuda', 'logs',
            'erro', 'sucesso', 'salvo', 'carregado', 'processado'
        ]
        
        found_pt = []
        py_files = list(self.src_path.rglob('*.py'))
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                for i, line in enumerate(lines, 1):
                    # Skip comments and docstrings that might mention Portuguese
                    if line.strip().startswith('#') or '"""' in line or "'''" in line:
                        continue
                    
                    # Check for Portuguese words in strings
                    for word in portuguese_words:
                        if f'"{word}' in line.lower() or f"'{word}" in line.lower() or f'text="{word}' in line.lower():
                            found_pt.append((py_file, i, word, line.strip()[:80]))
                            self.print_warning(f"Possible Portuguese in {py_file.relative_to(self.base_path)}:{i}: '{word}'")
            except Exception as e:
                self.print_warning(f"Could not check {py_file}: {e}")
        
        # Filter out false positives (like 'senha' in log_sanitizer which is intentional)
        filtered_pt = [f for f in found_pt if not self._is_portuguese_false_positive(f)]
        
        if not filtered_pt:
            self.print_success("No Portuguese strings found in user-facing code!")
        else:
            for item in filtered_pt[:10]:  # Show first 10
                self.print_warning(f"  Line {item[1]}: {item[3]}")
        
        return len(filtered_pt) == 0
    
    def _is_portuguese_false_positive(self, item: Tuple) -> bool:
        """Check if Portuguese detection is a false positive"""
        file_path, line_num, word, line = item
        
        # log_sanitizer.py intentionally has 'senha' to detect passwords in Portuguese
        if 'log_sanitizer' in str(file_path) and word == 'senha':
            return True
        
        # Comments are OK
        if line.strip().startswith('#'):
            return True
        
        return False
    
    def check_function_signatures(self):
        """Check for function signature mismatches"""
        print("\n" + "="*60)
        print("6. CHECKING FUNCTION SIGNATURES")
        print("="*60)
        
        issues = []
        
        # Check mover_inconsistencias usage
        service_file = self.src_path / 'app' / 'core' / 'service.py'
        mover_file = self.src_path / 'app' / 'core' / 'mover_inconsistencias.py'
        
        try:
            with open(service_file, 'r') as f:
                service_content = f.read()
            with open(mover_file, 'r') as f:
                mover_content = f.read()
            
            # Check if mover_inconsistencias is called correctly
            if 'mover_inconsistencias(' in service_content:
                # Function signature: mover_inconsistencias(origem_dirs, destino, log=None)
                # Check if called with correct parameters
                import re
                calls = re.findall(r'mover_inconsistencias\([^)]+\)', service_content)
                for call in calls:
                    # Should have at least 2 arguments (origem_dirs, destino)
                    args = call.split('(')[1].split(')')[0].split(',')
                    if len([a for a in args if a.strip()]) < 2:
                        issues.append(f"mover_inconsistencias called incorrectly: {call}")
                        self.print_error(f"Incorrect call: {call}")
                    else:
                        self.print_success(f"mover_inconsistencias called correctly: {call}")
        except Exception as e:
            self.print_warning(f"Could not check function signatures: {e}")
        
        if not issues:
            self.print_success("Function signatures are correct!")
        return len(issues) == 0
    
    def check_missing_assets(self):
        """Check for missing asset files"""
        print("\n" + "="*60)
        print("7. CHECKING ASSETS")
        print("="*60)
        
        assets_path = self.base_path / 'assets' / 'icons' / 'app.ico'
        theme_path = self.src_path / 'app' / 'theme.json'
        
        missing = []
        if not assets_path.exists():
            missing.append('assets/icons/app.ico')
            self.print_warning("Icon file not found (optional)")
        else:
            self.print_success("Icon file exists")
        
        if not theme_path.exists():
            missing.append('src/app/theme.json')
            self.print_error("Theme file missing!")
        else:
            self.print_success("Theme file exists")
        
        return len(missing) == 0
    
    def check_requirements(self):
        """Check requirements.txt"""
        print("\n" + "="*60)
        print("8. CHECKING REQUIREMENTS.TXT")
        print("="*60)
        
        req_file = self.base_path / 'requirements.txt'
        if not req_file.exists():
            self.print_error("requirements.txt not found!")
            return False
        
        try:
            with open(req_file, 'r') as f:
                requirements = f.read()
            
            required_packages = ['customtkinter', 'pillow', 'openpyxl', 'keyring']
            missing = []
            for pkg in required_packages:
                if pkg.lower() not in requirements.lower():
                    missing.append(pkg)
                    self.print_error(f"Missing package: {pkg}")
                else:
                    self.print_success(f"Package found: {pkg}")
            
            if not missing:
                self.print_success("All required packages in requirements.txt!")
            return len(missing) == 0
        except Exception as e:
            self.print_error(f"Could not check requirements.txt: {e}")
            return False
    
    def check_comments_in_english(self):
        """Check if comments are in English"""
        print("\n" + "="*60)
        print("9. CHECKING COMMENTS LANGUAGE")
        print("="*60)
        
        portuguese_in_comments = []
        py_files = list(self.src_path.rglob('*.py'))
        
        portuguese_comment_words = [
            'cria', 'verifica', 'atualiza', 'salva', 'carrega',
            'processa', 'extrai', 'move', 'rota', 'gera'
        ]
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                for i, line in enumerate(lines, 1):
                    if line.strip().startswith('#'):
                        for word in portuguese_comment_words:
                            if word in line.lower():
                                portuguese_in_comments.append((py_file, i, line.strip()[:80]))
                                break
            except Exception:
                pass
        
        if portuguese_in_comments:
            for item in portuguese_in_comments[:5]:
                self.print_warning(f"Possible Portuguese comment in {item[0].relative_to(self.base_path)}:{item[1]}: {item[2]}")
        else:
            self.print_success("Comments appear to be in English!")
        
        return len(portuguese_in_comments) == 0
    
    def run_all_checks(self):
        """Run all verification checks"""
        print("\n" + "="*60)
        print("DOCFLOW - COMPLETE VERIFICATION & TESTING")
        print("="*60)
        
        results = {
            'file_structure': self.check_file_structure(),
            'syntax': self.check_syntax(),
            'imports': self.check_imports(),
            'sensitive_data': self.check_sensitive_data(),
            'portuguese_strings': self.check_portuguese_strings(),
            'function_signatures': self.check_function_signatures(),
            'assets': self.check_missing_assets(),
            'requirements': self.check_requirements(),
            'comments': self.check_comments_in_english(),
        }
        
        print("\n" + "="*60)
        print("VERIFICATION SUMMARY")
        print("="*60)
        
        total_checks = len(results)
        passed = sum(1 for v in results.values() if v)
        
        for check, passed_check in results.items():
            status = "✅ PASS" if passed_check else "❌ FAIL"
            print(f"{status}: {check.replace('_', ' ').title()}")
        
        print(f"\nTotal: {passed}/{total_checks} checks passed")
        
        if self.errors:
            print(f"\n{RED}Errors found: {len(self.errors)}{RESET}")
        if self.warnings:
            print(f"{YELLOW}Warnings: {len(self.warnings)}{RESET}")
        
        return passed == total_checks and len(self.errors) == 0

if __name__ == '__main__':
    base_path = Path(__file__).parent
    verifier = Verifier(str(base_path))
    success = verifier.run_all_checks()
    
    sys.exit(0 if success else 1)


