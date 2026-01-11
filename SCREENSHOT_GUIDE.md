# DocFlow - Screenshot Guide

## How to Run the Application

```bash
cd DocFlow/src
python3 main.py
```

Or from the project root:
```bash
cd DocFlow
python3 -m src.main
```

---

## Screenshots to Capture

### 1. Tela Inicial - GUI Aberta, Vazia ✅

**What to capture:**
- Main window with all tabs visible
- "Process" tab selected by default
- Empty state (no processing done yet)
- Toolbar with "Execute" and "Stop" buttons
- Status showing "Waiting..."

**Steps:**
1. Launch the application
2. The "Process" tab should be open by default
3. Take screenshot showing:
   - Window title: "DocFlow - Document Processing Automation"
   - Tabs: Process | Settings | Senders | Logs | Help
   - Empty summary box
   - Counters showing "0" for all metrics

---

### 2. Configuração - Onde Configura Remetentes/Pastas ✅

**What to capture:**
- Settings tab with all configuration fields
- Fields visible (Edit mode unlocked)
- Key fields visible:
  - IMAP Server
  - Email (username)
  - Email Password
  - Folder paths (TEMP, Company A, Company B, Others)
  - Tax IDs (Company A, Company B)
  - Keywords configuration
  - Printer settings

**Steps:**
1. Click on "Settings" tab
2. Click "Edit" button to unlock fields
3. Scroll to show all configuration options
4. Take screenshot showing the full configuration panel

**Alternative: Also capture "Senders" tab:**
1. Click on "Senders" tab
2. Show the sender list management interface
3. Take screenshot

---

### 3. Processando - Barra de Progresso ou Log ✅

**What to capture:**
- Process tab during execution
- Status showing "Processing..."
- Logs appearing in real-time
- Counters updating
- Summary box showing processed items

**Steps:**
1. Configure at least basic settings (IMAP server, email, folders)
2. Go to "Process" tab
3. Click "Execute" button
4. Wait for processing to start
5. Take screenshot showing:
   - Status: "Processing..."
   - Logs appearing in summary box
   - Counters showing numbers > 0
   - Real-time activity

**Alternative: Capture "Logs" tab during processing:**
1. While processing, click "Logs" tab
2. Show detailed technical logs
3. Take screenshot

---

### 4. Resultado - Planilha Gerada ou Arquivos Organizados ✅

**What to capture:**
- Summary box showing processed invoices
- Counters with final numbers
- List of saved XMLs with destinations
- Status showing "Processing completed!"

**Steps:**
1. After processing completes
2. Show the summary box with results
3. Take screenshot showing:
   - Final counters (Emails Checked, Selected, XMLs Saved)
   - List of processed invoices
   - Status: "Processing completed!" or "Waiting..."

**Alternative: Show file system:**
1. Open file manager
2. Navigate to configured folders
3. Show organized files (XMLs in Company A/B/Others folders)
4. Show generated Excel reports in REPORT folders
5. Take screenshot

---

### 5. Menu Ajuda - Mostra Documentação Integrada ✅

**What to capture:**
- Help tab with full documentation
- Scrollable help text
- Action buttons (Copy Help, Open Logs Folder)
- Complete documentation visible

**Steps:**
1. Click on "Help" tab
2. Scroll to show different sections of documentation
3. Take screenshot showing:
   - Help title
   - Action buttons
   - Full documentation text
   - Multiple sections visible

**Multiple screenshots recommended:**
- Screenshot 1: Top of help (What This System Does, Requirements)
- Screenshot 2: Middle section (Configuration, How It Works)
- Screenshot 3: Bottom section (Common Problems, Security)

---

## Tips for Best Screenshots

### Window Size
- Use window size: 1080x720 (default) or larger
- Ensure all UI elements are visible
- Don't crop important elements

### Content
- Use realistic but sanitized data (no real emails, CNPJs)
- Show the interface in a clean state
- Highlight key features

### Quality
- Use high resolution
- Ensure text is readable
- Good contrast and lighting
- Remove any personal/sensitive information

### Annotations (Optional)
- Add arrows or labels pointing to key features
- Highlight important sections
- Add brief captions

---

## Example Screenshot Checklist

- [ ] Screenshot 1: Initial empty state (Process tab)
- [ ] Screenshot 2: Settings tab (Edit mode, all fields visible)
- [ ] Screenshot 3: Senders tab (sender list management)
- [ ] Screenshot 4: Processing in progress (Process tab with logs)
- [ ] Screenshot 5: Logs tab (detailed technical logs)
- [ ] Screenshot 6: Results (summary with processed items)
- [ ] Screenshot 7: Help tab (top section)
- [ ] Screenshot 8: Help tab (middle/bottom sections)
- [ ] Screenshot 9: File system (organized folders and Excel reports)

---

## Notes

- The application should be running now
- All tabs are functional
- Use the application to navigate and capture screenshots
- Remember to sanitize any real data before sharing screenshots


