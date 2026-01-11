"""
Email and document processing module for DocFlow
Handles IMAP email fetching, XML parsing, Excel generation, and printing
"""
import imaplib
import email
import os
import xml.etree.ElementTree as ET
from openpyxl import Workbook, load_workbook
import datetime
from .printer import print_pdf

# User-friendly labels for report headers
FIELD_LABELS = {
    'emissor': 'Supplier',
    'nf': 'Invoice Number',
    'nat_op': 'Operation Type',
    'valor': 'Total Value',
    'data_emissao': 'Issue Date',
    'cnpj_emit': 'Supplier Tax ID',
    'chave_acesso': 'Access Key',
    'cfop_first': 'CFOP (1st item)',
    'dest': 'Recipient',
    'cnpj_dest': 'Recipient Tax ID',
    'serie': 'Series',
    'modelo': 'Document Model',
    'valor_produtos': 'Products Value',
    'valor_desconto': 'Discount Value',
    'uf_emit': 'Supplier State',
    'municipio_emit': 'Supplier City',
    'uf_dest': 'Recipient State',
    'municipio_dest': 'Recipient City',
}


def imap_login(server, user, password):
    """
    Connect to IMAP server and login
    
    Args:
        server: IMAP server address
        user: Email username
        password: Email password (App Password for Gmail)
    
    Returns:
        IMAP4_SSL connection object
    
    Raises:
        Exception: If login fails
    """
    try:
        imap = imaplib.IMAP4_SSL(server)
        imap.login(user, password)
        return imap
    except Exception as e:
        raise Exception(f"IMAP login failed: {e}")


def search_unseen_with_filters(imap, remetentes, ignore_keywords, log=None, stop_event=None, subject_keywords=None):
    """
    Search for unseen emails with filtering by sender, subject keywords, and ignore keywords
    
    Args:
        imap: IMAP connection object
        remetentes: List of authorized sender emails
        ignore_keywords: List of keywords to ignore in subject
        log: Optional logging function
        stop_event: Optional threading event to stop processing
        subject_keywords: List of required keywords in subject
    
    Returns:
        Tuple of (status, message_ids)
    """
    # Select INBOX and search for unread emails
    imap.select("INBOX")
    try:
        status, data = imap.search(None, 'UNSEEN')
        if status != 'OK':
            if log:
                log("No unread emails found.")
            return status, []

        remetentes_normalizados = [r.strip().lower() for r in remetentes]
        ignore_keywords_normalizados = [k.strip().lower() for k in ignore_keywords]
        subject_keywords_normalizados = [k.strip().lower() for k in (subject_keywords or []) if k.strip()]
        
        if log:
            log(f"DEBUG: Sender filter = {remetentes_normalizados if remetentes_normalizados else '[ALL]'}")
            log(f"DEBUG: Ignore keywords = {ignore_keywords_normalizados}")
            log(f"DEBUG: Required subject keywords = {subject_keywords_normalizados if subject_keywords_normalizados else '[NONE]'}")

        message_ids = []
        for num in data[0].split():
            _, msg_data = imap.fetch(num, '(RFC822.HEADER)')
            message_header = email.message_from_bytes(msg_data[0][1])
            subject = str(email.header.make_header(email.header.decode_header(message_header['Subject'] or '')))
            sender = email.utils.parseaddr(message_header['From'])[1].strip().lower()

            if log:
                log(f"DEBUG: ID {num.decode() if isinstance(num, bytes) else num} | From: {sender} | Subject: {subject}")

            # If no sender list, accept all (only respect ignore_keywords)
            remetente_ok = True if not remetentes_normalizados else sender in remetentes_normalizados
            ignore_ok = not any(kw in (subject or '').lower() for kw in ignore_keywords_normalizados)
            subject_ok = True if not subject_keywords_normalizados else any(sk in (subject or '').lower() for sk in subject_keywords_normalizados)

            if log:
                log(f"DEBUG:   sender_ok={remetente_ok} | ignore_ok={ignore_ok} | subject_ok={subject_ok}")

            if remetente_ok and ignore_ok and subject_ok:
                message_ids.append(num)
            
            if stop_event and stop_event.is_set():
                if log:
                    log("DEBUG: stop_event triggered, stopping header scan.")
                break
        
        if log:
            log(f"DEBUG: Accepted IDs = {[i.decode() if isinstance(i, bytes) else i for i in message_ids]}")
        return 'OK', message_ids
    except imaplib.IMAP4.error as e:
        raise Exception(f"Error searching emails: {e}")


def walk_message_for_attachments(message):
    """
    Extract all attachments from an email message
    
    Args:
        message: Email message object
    
    Returns:
        List of tuples (filename, content_bytes)
    """
    if message.get_content_maintype() != 'multipart':
        return []
    attachments = []
    for part in message.walk():
        if part.get_content_maintype() == 'multipart' or part.get('Content-Disposition') is None:
            continue
        filename = part.get_filename()
        if filename:
            attachments.append((filename, part.get_payload(decode=True)))
    return attachments


def save_file(path, filename, content, overwrite=False):
    """
    Save file to disk with automatic duplicate handling
    
    Args:
        path: Directory path
        filename: Filename
        content: File content (bytes)
        overwrite: If True, overwrite existing files
    
    Returns:
        Full path to saved file
    """
    os.makedirs(path, exist_ok=True)
    full = os.path.join(path, filename)
    if not overwrite and os.path.exists(full):
        base, ext = os.path.splitext(filename)
        n = 1
        while os.path.exists(os.path.join(path, f"{base}_({n}){ext}")):
            n += 1
        full = os.path.join(path, f"{base}_({n}){ext}")
    with open(full, 'wb') as f:
        f.write(content)
    return full


def parse_xml_fields(xml_path, log):
    """
    Parse XML invoice file and extract basic fields
    
    Args:
        xml_path: Path to XML file
        log: Logging function
    
    Returns:
        Tuple of (cnpj, supplier, invoice_number, operation_type, value, issue_date)
    """
    try:
        tree = ET.parse(xml_path)
        ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}
        root = tree.find('.//nfe:NFe/nfe:infNFe', ns)
        if root is None:
            log(f"[ERROR] infNFe not found: {xml_path}")
            return ("", "", "", "", "", "")
        
        cnpj = get_elem(root, './/nfe:emit/nfe:CNPJ', ns)
        emissor = get_elem(root, './/nfe:emit/nfe:xNome', ns)
        nf = get_elem(root, './/nfe:ide/nfe:nNF', ns)
        nat_op = get_elem(root, './/nfe:ide/nfe:natOp', ns)
        valor = get_elem(root, './/nfe:total/nfe:ICMSTot/nfe:vNF', ns)
        data_emissao_raw = get_elem(root, './/nfe:ide/nfe:dhEmi', ns)
        
        try:
            data_emissao = datetime.datetime.strptime(data_emissao_raw, "%Y-%m-%dT%H:%M:%S%z").strftime("%Y-%m-%d")
        except Exception:
            data_emissao = data_emissao_raw[:10] if data_emissao_raw else ""
        
        return cnpj, emissor, nf, nat_op, valor, data_emissao
    except Exception as e:
        log(f"[ERROR] XML parsing failed {xml_path}: {e}")
        return ("", "", "", "", "", "")


def get_elem(root, xpath, ns):
    """Helper function to safely get element text"""
    elem = root.find(xpath, ns)
    return elem.text.strip() if elem is not None and elem.text else ""


def parse_xml_values(xml_path, selected_fields, log):
    """
    Parse XML and extract values for selected fields
    
    Args:
        xml_path: Path to XML file
        selected_fields: List of field names to extract
        log: Logging function
    
    Returns:
        Dictionary of field_name: value
    """
    values = {}
    try:
        tree = ET.parse(xml_path)
        ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}
        root = tree.find('.//nfe:NFe/nfe:infNFe', ns)
        if root is None:
            log(f"[ERROR] infNFe not found: {xml_path}")
            return values

        def get_date_formatted():
            raw = get_elem(root, './/nfe:ide/nfe:dhEmi', ns)
            if not raw:
                return ''
            try:
                return datetime.datetime.strptime(raw, "%Y-%m-%dT%H:%M:%S%z").strftime("%Y-%m-%d")
            except Exception:
                return raw[:10] if raw else ''

        def get_chave_acesso():
            chave = root.attrib.get('Id', '')
            if chave.startswith('NFe'):
                chave = chave[3:]
            return chave

        for field in selected_fields:
            if field == 'emissor':
                values[field] = get_elem(root, './/nfe:emit/nfe:xNome', ns)
            elif field == 'nf':
                values[field] = get_elem(root, './/nfe:ide/nfe:nNF', ns)
            elif field == 'nat_op':
                values[field] = get_elem(root, './/nfe:ide/nfe:natOp', ns)
            elif field == 'valor':
                values[field] = get_elem(root, './/nfe:total/nfe:ICMSTot/nfe:vNF', ns)
            elif field == 'data_emissao':
                values[field] = get_date_formatted()
            elif field == 'cnpj_emit':
                values[field] = get_elem(root, './/nfe:emit/nfe:CNPJ', ns)
            elif field == 'chave_acesso':
                values[field] = get_chave_acesso()
            elif field == 'cfop_first':
                values[field] = get_elem(root, './/nfe:det/nfe:prod/nfe:CFOP', ns)
            elif field == 'dest':
                values[field] = get_elem(root, './/nfe:dest/nfe:xNome', ns)
            elif field == 'cnpj_dest':
                values[field] = get_elem(root, './/nfe:dest/nfe:CNPJ', ns)
            elif field == 'serie':
                values[field] = get_elem(root, './/nfe:ide/nfe:serie', ns)
            elif field == 'modelo':
                values[field] = get_elem(root, './/nfe:ide/nfe:mod', ns)
            elif field == 'valor_produtos':
                values[field] = get_elem(root, './/nfe:total/nfe:ICMSTot/nfe:vProd', ns)
            elif field == 'valor_desconto':
                values[field] = get_elem(root, './/nfe:total/nfe:ICMSTot/nfe:vDesc', ns)
            elif field == 'uf_emit':
                values[field] = get_elem(root, './/nfe:emit/nfe:enderEmit/nfe:UF', ns)
            elif field == 'municipio_emit':
                values[field] = get_elem(root, './/nfe:emit/nfe:enderEmit/nfe:xMun', ns)
            elif field == 'uf_dest':
                values[field] = get_elem(root, './/nfe:dest/nfe:enderDest/nfe:UF', ns)
            elif field == 'municipio_dest':
                values[field] = get_elem(root, './/nfe:dest/nfe:enderDest/nfe:xMun', ns)
            else:
                values[field] = ''
        return values
    except Exception as e:
        log(f"[ERROR] parse_xml_values {xml_path}: {e}")
        return values


def append_excel(row_data, destino_dir, selected_fields, modelo_excel):
    """
    Append row to daily Excel report
    
    Args:
        row_data: List of values for the row
        destino_dir: Destination directory
        selected_fields: List of field names
        modelo_excel: Optional Excel template path (not used currently)
    """
    # Determine file date from data_emissao field if it exists
    d_emissao = None
    try:
        idx = selected_fields.index('data_emissao')
        if idx < len(row_data):
            d_emissao = row_data[idx]
    except ValueError:
        pass
    
    if not d_emissao:
        d_emissao = datetime.datetime.now().strftime('%Y-%m-%d')

    relatorio_dir = os.path.join(destino_dir, 'RELATORIO')
    os.makedirs(relatorio_dir, exist_ok=True)
    planilha = os.path.join(relatorio_dir, f"{d_emissao}.xlsx")

    header_labels = [FIELD_LABELS.get(f, f) for f in selected_fields]

    if not os.path.exists(planilha):
        wb = Workbook()
        ws = wb.active
        ws.append(header_labels)
    else:
        wb = load_workbook(planilha)
        ws = wb.active
    ws.append(row_data)
    wb.save(planilha)


def send_to_printer(pdf_path, printer_name, log):
    """
    Send PDF to printer using cross-platform printing module
    
    Args:
        pdf_path: Path to PDF file
        printer_name: Printer name (None for default)
        log: Logging function
    """
    success = print_pdf(pdf_path, printer_name, log)
    if not success:
        log(f"[ERROR] Failed to print PDF: {os.path.basename(pdf_path)}")


def read_remetentes(path):
    """
    Read authorized senders list from file
    
    Args:
        path: Path to text file (one email per line)
    
    Returns:
        List of email addresses
    """
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


