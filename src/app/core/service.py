"""
Core processing service for DocFlow
Handles the main document processing workflow
"""
import threading
import time
import datetime
import os
from .gmail_processor import (
    imap_login, search_unseen_with_filters, walk_message_for_attachments, 
    save_file, parse_xml_fields, append_excel, send_to_printer, read_remetentes
)
from .mover_inconsistencias import mover_inconsistencias
from ..utils.logger import get_logger


def log_emit(queue, msg):
    """Emit log message to queue"""
    if queue:
        queue.put(msg)


class CoreService:
    """Main service class that orchestrates document processing"""
    
    def __init__(self, settings, stop_event: threading.Event, log_queue):
        self.settings = settings
        self.stop_event = stop_event
        self.log_queue = log_queue
        self.logger = get_logger(__name__)
        # Control PDFs already printed in this execution
        self.printed_pdfs = set()

    def _log(self, msg):
        """Log message to both logger and queue"""
        self.logger.info(msg)
        log_emit(self.log_queue, msg)

    def run(self, param=None):
        """
        Main processing workflow
        
        Args:
            param: Optional parameter (not currently used)
        """
        self._log('==== PROCESSING START ====')
        dados = self.settings.data
        
        # STAGE 0: Validate and find CompanyA/CompanyB folders BEFORE everything
        self._log("==== STAGE 0: VALIDATING AND FINDING FOLDERS ====")
        from ..utils.path_finder import validate_and_fix_paths, ensure_fallback_folder, validate_path
        new_folder_a, new_folder_b, folder_a_updated, folder_b_updated = validate_and_fix_paths(
            dados.get('folder_a', ''), 
            dados.get('folder_b', ''),
            self._log,
            self.settings
        )
        
        # Also validate inconsistency folders
        folder_a_inconsist = dados.get('folder_a_inconsist', '')
        folder_b_inconsist = dados.get('folder_b_inconsist', '')
        
        folder_a_ok = validate_path(new_folder_a)
        folder_b_ok = validate_path(new_folder_b)
        folder_a_inconsist_ok = validate_path(folder_a_inconsist) if folder_a_inconsist else False
        folder_b_inconsist_ok = validate_path(folder_b_inconsist) if folder_b_inconsist else False
        
        if folder_a_updated:
            self._log(f"[WARNING] CompanyA path updated automatically: {new_folder_a}")
            dados['folder_a'] = new_folder_a
            self.settings.set('folder_a', new_folder_a)
        
        if folder_b_updated:
            self._log(f"[WARNING] CompanyB path updated automatically: {new_folder_b}")
            dados['folder_b'] = new_folder_b
            self.settings.set('folder_b', new_folder_b)
        
        # Log folder status
        if folder_a_ok:
            self._log(f"✅ CompanyA folder found and valid: {new_folder_a}")
        else:
            self._log(f"⚠️ CompanyA folder not found or invalid: {new_folder_a}")
        
        if folder_b_ok:
            self._log(f"✅ CompanyB folder found and valid: {new_folder_b}")
        else:
            self._log(f"⚠️ CompanyB folder not found or invalid: {new_folder_b}")
        
        if folder_a_inconsist_ok:
            self._log(f"✅ CompanyA inconsistencies folder found: {folder_a_inconsist}")
        else:
            self._log(f"⚠️ CompanyA inconsistencies folder not found: {folder_a_inconsist}")
        
        if folder_b_inconsist_ok:
            self._log(f"✅ CompanyB inconsistencies folder found: {folder_b_inconsist}")
        else:
            self._log(f"⚠️ CompanyB inconsistencies folder not found: {folder_b_inconsist}")
        
        # Ensure fallback folder exists
        if ensure_fallback_folder(self._log):
            self._log("[INFO] Fallback folder available")
        else:
            self._log("[WARNING] Fallback folder is not accessible")
        
        # Mark stage 0 as completed
        self._log("==== STAGE 0 COMPLETED: FOLDERS VALIDATED ====")
        
        # Validation of prerequisites (after validating folders)
        from .validator import SystemValidator
        validator = SystemValidator(self.settings, self._log)
        valid, errors, warnings = validator.validate_all()
        
        for warning in warnings:
            self._log(f"[WARNING] {warning}")
        
        if not valid:
            self._log("==== ERRORS FOUND ====")
            for error in errors:
                self._log(f"[ERROR] {error}")
            self._log("==== PROCESSING CANCELLED ====")
            return
        
        self._log("==== VALIDATION OK, STARTING ====")
        try:
            # Sanitize sensitive data when logging config
            from ..utils.log_sanitizer import LogSanitizer
            dados_log = LogSanitizer.sanitize_dict(dados)
            self._log(f"DEBUG: settings.data = {dados_log}")

            # STAGE 1: Connecting to email
            self._log("==== STAGE 1: CONNECTING TO EMAIL ====")
            imap = imap_login(dados['imap_server'], dados['email_user'], dados['email_pass'])
            self._log("[INFO] IMAP connection established successfully")
            
            # STAGE 2: Searching emails
            self._log("==== STAGE 2: SEARCHING EMAILS ====")
            remetentes = read_remetentes(dados['remetentes_txt']) if dados['remetentes_txt'] else []
            ignore_kwds = dados.get('ignore_keywords', '').split(',') if dados.get('ignore_keywords') else []
            subject_kwds = dados.get('subject_keywords', '').split(',') if dados.get('subject_keywords') else []
            # Log sanitized (emails will be masked by logger)
            self._log(f"DEBUG: Loaded remetentes: {len(remetentes)} sender(s)")
            self._log(f"DEBUG: Keywords to ignore: {ignore_kwds}")
            self._log(f"DEBUG: Required subject keywords: {subject_kwds}")

            status, mensagens = search_unseen_with_filters(
                imap, remetentes, ignore_kwds, self._log, self.stop_event, subject_kwds
            )
            self._log(f"DEBUG: Email search status: {status}")
            self._log(f"DEBUG: Messages returned for processing: {mensagens}")
            
            # STAGE 3: Filtering emails
            self._log("==== STAGE 3: FILTERING EMAILS ====")
            if mensagens:
                self._log(f"[INFO] {len(mensagens)} email(s) found and accepted by filters")
            else:
                self._log("[INFO] No emails found or accepted by filters")

            if self.stop_event.is_set():
                self._log('Processing cancelled by user.')
                imap.logout()
                return

            if status == 'OK' and mensagens:
                # STAGE 4: Processing attachments
                self._log("==== STAGE 4: PROCESSING ATTACHMENTS ====")
                for i, msg_id in enumerate(mensagens):
                    self._log(f"STAGE 4: Processing email {i+1}/{len(mensagens)}...")
                    if self.stop_event.is_set():
                        self._log('Process interrupted by user.')
                        break
                    try:
                        status, msg_data = imap.fetch(msg_id, '(RFC822)')
                        if status != 'OK':
                            self._log(f'Failed to get email id {msg_id}')
                            continue
                        
                        import email
                        mail = email.message_from_bytes(msg_data[0][1])
                        subject = str(email.header.make_header(email.header.decode_header(mail['Subject'] or '')))
                        sender = email.utils.parseaddr(mail['From'])[1].strip().lower()
                        self._log(f"DEBUG: Email ID: {msg_id} | From: {sender} | Subject: {subject}")

                        attachments = list(walk_message_for_attachments(mail))
                        self._log(f"DEBUG: Total attachments in this email: {len(attachments)}")
                        xml_present = any(fn.lower().endswith('.xml') for fn, _ in attachments)
                        self._log(f"DEBUG: xml_present={xml_present}")

                        for filename, content in attachments:
                            self._log(f"DEBUG: Attachment found: {filename}")
                            if filename.lower().endswith('.xml'):
                                xml_path = save_file(dados['folder_tmp'], filename, content)
                                self._log(f"DEBUG: XML saved to: {xml_path}")
                                
                                # Dynamic fields for report
                                selected_fields = [s.strip() for s in (dados.get('report_fields') or '').split(',') if s.strip()]
                                if not selected_fields:
                                    selected_fields = ['emissor', 'nf', 'nat_op', 'valor', 'data_emissao']

                                # Still collect some fixed fields for rules/destination
                                cnpj, emissor, nf, nat_op, valor, data_emissao = parse_xml_fields(xml_path, self._log)
                                self._log(f"DEBUG: parse_xml_fields -> cnpj: {cnpj}, emissor: {emissor}, nf: {nf}, nat_op: {nat_op}, valor: {valor}, data_emissao: {data_emissao}")
                                
                                if not nf or not emissor:
                                    self._log(f'[ERROR] Invalid XML: {filename}')
                                    continue
                                
                                # Route by CNPJ
                                if cnpj == dados['cnpj_a']:
                                    destino = dados['folder_a']
                                elif cnpj == dados['cnpj_b']:
                                    destino = dados['folder_b']
                                else:
                                    destino = dados['folder_outros']
                                
                                os.makedirs(destino, exist_ok=True)
                                save_file(destino, filename, content, overwrite=True)
                                self._log(f"XML '{nf} - {emissor}' processed and moved to {destino}")

                                # Build row based on selected fields
                                from .gmail_processor import parse_xml_values
                                values = parse_xml_values(xml_path, selected_fields, self._log)
                                row_data = [values.get(field, '') for field in selected_fields]
                                append_excel(row_data, destino, selected_fields, dados['excel_modelo'])
                            
                            elif filename.lower().endswith('.pdf'):
                                if not xml_present:
                                    self._log(f"[INFO] Ignoring PDF without XML in same email: {filename}")
                                    continue
                                
                                # Avoid duplicate printing of same file in same execution
                                if filename in self.printed_pdfs:
                                    self._log(f"[WARNING] PDF already printed earlier in this execution: {filename}")
                                    continue
                                self.printed_pdfs.add(filename)

                                # Save in date folder: <base>/PDF/YYYY-MM-DD
                                pdf_date_dir = os.path.join(dados['folder_outros'], 'PDF', datetime.datetime.now().strftime('%Y-%m-%d'))
                                os.makedirs(pdf_date_dir, exist_ok=True)
                                pdf_path = save_file(pdf_date_dir, filename, content, overwrite=True)
                                self._log(f"DEBUG: PDF saved to: {pdf_path}")
                                send_to_printer(pdf_path, dados['printer_name'], self._log)
                        
                        # Mark as read in finally block
                    except Exception as e:
                        self._log(f'[ERROR] Failed to process email {msg_id}: {e}')

                    try:
                        imap.store(msg_id, '+FLAGS', '\\Seen')
                        self._log(f'Email {msg_id} marked as read')
                    except Exception as e:
                        self._log(f'[ERROR] Failed to mark email {msg_id} as read: {e}')

                self._log('Processing completed!')
            else:
                self._log('No valid emails found.')

            imap.logout()

            # STAGE 5: Moving inconsistencies
            self._log("==== STAGE 5: MOVING INCONSISTENCIES ====")
            try:
                origem_inconsistencias = [
                    dados.get('folder_a_inconsist', ''),
                    dados.get('folder_b_inconsist', '')
                ]
                # Filter out empty paths
                origem_inconsistencias = [p for p in origem_inconsistencias if p]
                destino_inconsistencias = dados.get('folder_outros', os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'General'))
                resultado = mover_inconsistencias(origem_inconsistencias, destino_inconsistencias, self._log)
                if resultado["total_movidos"] > 0:
                    self._log(f"[INFO] {resultado['total_movidos']} inconsistency file(s) moved successfully")
                if resultado["total_erros"] > 0:
                    self._log(f"[WARNING] {resultado['total_erros']} error(s) moving inconsistencies")
            except Exception as e:
                self._log(f"[ERROR] mover_inconsistencias: {e}")

        except Exception as e:
            self._log(f'[ERROR] Execution: {e}')
        self._log('==== PROCESSING END ====')
        time.sleep(1)

