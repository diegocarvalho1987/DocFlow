# DocFlow - Document Processing Automation System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

> **Intelligent document processing automation that transforms email workflows into seamless, error-free operations.**

---

## Overview

DocFlow is an enterprise-grade desktop application that automates the entire lifecycle of business document processing. It connects to email accounts via IMAP, intelligently filters and extracts invoice documents (XML/PDF), parses critical data, routes files by business rules, generates daily Excel reports, and integrates seamlessly with existing ERP systems.

**The Problem:** Companies waste countless hours manually processing invoices and business documents received via email. Manual data entry is error-prone, time-consuming, and doesn't scale. Critical documents get lost, processing delays impact cash flow, and compliance becomes a challenge.

**The Solution:** DocFlow automates the entire workflow from email inbox to ERP integration. It processes hundreds of documents daily with zero manual intervention, ensuring accuracy, speed, and complete audit trails.

---

## Key Features

### 🔍 Intelligent Email Processing
- **IMAP Integration:** Connects to Gmail, Outlook, and any IMAP-compatible email server
- **Smart Filtering:** Multi-layer filtering by sender, subject keywords, and exclusion rules
- **Attachment Extraction:** Automatically extracts XML and PDF attachments
- **Duplicate Prevention:** Never processes the same document twice

### 📄 Document Processing
- **XML Parsing:** Extracts critical data (supplier, invoice number, value, dates, tax IDs)
- **PDF Handling:** Automatic printing with duplicate detection
- **Data Validation:** Validates document structure and required fields
- **Error Handling:** Graceful handling of malformed or corrupted files

### 🗂️ Intelligent Routing
- **Rule-Based Distribution:** Routes documents to different folders based on company tax ID
- **Multi-Company Support:** Handles multiple companies with separate processing rules
- **Automatic Organization:** Creates date-based folder structures automatically

### 📊 Report Generation
- **Daily Excel Reports:** Generates timestamped spreadsheets with extracted data
- **Customizable Fields:** Choose which data fields to include in reports
- **Automatic Updates:** Appends new data to existing daily reports
- **Multiple Formats:** Supports custom Excel templates

### 🔒 Enterprise Security
- **Secure Credential Storage:** Passwords stored in OS keyring/keychain (encrypted)
- **Log Sanitization:** Sensitive data automatically masked in logs
- **File Permissions:** Secure file permissions (600) on configuration and logs
- **Audit Trail:** Complete logging of all operations

### 🖥️ Professional GUI
- **Modern Interface:** Built with CustomTkinter for a native, modern look
- **Real-Time Monitoring:** Live progress counters and status updates
- **Comprehensive Logging:** Detailed logs with searchable history
- **Configuration Management:** Easy setup with backup/restore functionality

### 🌐 Cross-Platform
- **Windows, Linux, macOS:** Runs on all major operating systems
- **Platform-Specific Features:** Automatic printer detection, native file dialogs
- **Consistent Experience:** Same functionality across all platforms

---

## Technical Highlights

### Architecture
- **MVC Pattern:** Clear separation of concerns (Model-View-Controller)
- **Async Processing:** Threading ensures UI never freezes during processing
- **Queue-Based Logging:** Efficient log distribution to GUI
- **Modular Design:** Easy to extend and maintain

### Security
- **OS Keyring Integration:** Passwords encrypted by operating system
- **Input Validation:** Comprehensive validation prevents injection attacks
- **Path Traversal Protection:** Secure file handling
- **Log Sanitization:** Automatic masking of sensitive data

### Performance
- **Efficient Email Processing:** Processes only unread emails
- **Smart Caching:** Avoids duplicate processing
- **Resource Management:** Proper cleanup and memory management
- **Error Recovery:** Continues processing even if individual documents fail

---

## How It Works

```mermaid
flowchart TD
    Start([Application Start]) --> Init[Initialize & Validate]
    Init --> Connect[Connect to IMAP]
    Connect --> Search[Search Unread Emails]
    
    Search -->|No Emails| End([Complete])
    Search -->|Found| Loop{For Each Email}
    
    Loop --> Check1{Sender<br/>Authorized?}
    Check1 -->|No| Skip[Skip Email]
    Check1 -->|Yes| Check2{Subject<br/>Valid?}
    
    Check2 -->|No| Skip
    Check2 -->|Yes| Check3{Not<br/>Ignored?}
    
    Check3 -->|No| Skip
    Check3 -->|Yes| Extract[Extract Attachments]
    
    Extract --> HasXML{Has XML?}
    HasXML -->|No| Skip
    HasXML -->|Yes| Parse[Parse XML]
    
    Parse --> GetData[Extract Data:<br/>Supplier, Invoice, Value, Tax ID]
    GetData --> Route{Identify<br/>Company}
    
    Route -->|Company A| SaveA[Save to Folder A]
    Route -->|Company B| SaveB[Save to Folder B]
    Route -->|Other| SaveOther[Save to Others]
    
    SaveA --> Report[Generate Excel Report]
    SaveB --> Report
    SaveOther --> Report
    
    Report --> HasPDF{Has PDF?}
    HasPDF -->|No| MarkRead[Mark as Read]
    HasPDF -->|Yes| Print[Print PDF]
    Print --> MarkRead
    
    MarkRead --> More{More Emails?}
    More -->|Yes| Loop
    More -->|No| End
    
    Skip --> More
    
    style Start fill:#90EE90
    style End fill:#90EE90
    style Extract fill:#87CEEB
    style Parse fill:#DDA0DD
    style Report fill:#F0E68C
    style Print fill:#FFB6C6
```

> **📊 For detailed diagrams, see [docs/WORKFLOW_DIAGRAM.md](docs/WORKFLOW_DIAGRAM.md)**

### Processing Flow

1. **Email Retrieval:** Connects to IMAP server and searches for unread emails
2. **Multi-Layer Filtering:** 
   - Checks if sender is in authorized list
   - Validates subject contains required keywords
   - Excludes emails with ignore keywords
3. **Attachment Processing:**
   - Extracts XML files and parses invoice data
   - Extracts PDF files (only if XML present)
4. **Data Extraction:**
   - Parses XML to extract: supplier, invoice number, value, dates, tax IDs
   - Validates document structure
5. **Intelligent Routing:**
   - Routes to Company A folder if tax ID matches
   - Routes to Company B folder if tax ID matches
   - Routes to Others folder for all other cases
6. **Report Generation:**
   - Appends data to daily Excel report
   - Creates new report if doesn't exist
7. **PDF Handling:**
   - Saves PDF to date-based folder
   - Prints to configured printer
   - Prevents duplicate printing
8. **Completion:**
   - Marks email as read
   - Logs all operations
   - Continues to next email

---

## Technologies Used

- **Python 3.8+** - Core language
- **CustomTkinter** - Modern GUI framework
- **OpenPyXL** - Excel file generation
- **ElementTree** - XML parsing
- **IMAP Protocol** - Email retrieval
- **Keyring** - Secure credential storage
- **Threading** - Async processing
- **PyInstaller** - Application packaging

### Dependencies

```
customtkinter>=5.2
pillow>=10.0
openpyxl>=3.0
keyring>=24.0.0
pywin32; platform_system=="Windows"
```

---

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- IMAP-enabled email account (Gmail, Outlook, etc.)
- For Gmail: App Password required (not regular password)
- Network access to email server
- Printer configured (optional, for PDF printing)

### Installation Steps

1. **Clone or download the repository:**
   ```bash
   git clone <repository-url>
   cd DocFlow
   ```

2. **Create virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python src/main.py
   ```

### First-Time Configuration

1. **Open the application** and navigate to the **Settings** tab
2. **Click "Edit"** to unlock configuration fields
3. **Configure email settings:**
   - IMAP Server: `imap.gmail.com` (or your provider)
   - Email User: Your email address
   - Email Password: App Password (for Gmail, create in Google Account settings)
4. **Configure folders:**
   - TEMP: Temporary folder for initial file storage
   - Company A: Destination for Company A documents
   - Company B: Destination for Company B documents
   - Others: Destination for other companies
5. **Configure company tax IDs:**
   - Company A Tax ID: 14-digit tax ID
   - Company B Tax ID: 14-digit tax ID
6. **Configure filters:**
   - Required Subject Keywords: `invoice,invoices,billing`
   - Ignore Keywords: `cancel,cancellation,correction`
7. **Click "Save Configuration"** and then **"Lock"**

### Gmail Setup

For Gmail, you need to create an App Password:

1. Go to your Google Account settings
2. Navigate to Security → 2-Step Verification
3. At the bottom, select "App passwords"
4. Generate a new app password for "Mail"
5. Use this 16-character password in DocFlow (not your regular password)

---

## Usage

### Basic Workflow

1. **Configure** all settings in the Settings tab
2. **Add authorized senders** in the Remetentes tab (one email per line)
3. **Go to Process tab** and click **"Execute"**
4. **Monitor progress** in real-time:
   - Emails checked counter
   - Selected emails counter
   - XMLs saved counter
   - Detailed log in Logs tab
5. **Review results:**
   - Check destination folders for processed files
   - Review Excel reports in `RELATORIO` subfolders
   - Check logs for any errors or warnings

### Advanced Features

- **Custom Report Fields:** Configure which data fields to include in Excel reports
- **Multiple Printers:** Configure specific printer or use system default
- **Backup/Restore:** Automatic backups of configuration with restore capability
- **Log Management:** Daily rotating logs with secure permissions

---

## Security & Compliance

### Security Features

- ✅ **Encrypted Password Storage:** Uses OS keyring/keychain
- ✅ **Secure File Permissions:** Configuration files protected (600 permissions)
- ✅ **Log Sanitization:** Sensitive data automatically masked
- ✅ **Input Validation:** Prevents injection attacks and path traversal
- ✅ **Secure Backups:** Backups exclude sensitive credentials

### Data Protection

- Passwords never stored in plaintext
- Email addresses masked in logs
- Tax IDs masked in logs
- Secure file handling with validation

### Compliance

- **LGPD Ready:** Secure handling of personal data
- **Audit Trail:** Complete logging of all operations
- **Data Retention:** Configurable log retention policies

---

## Results & Metrics

- ✅ **100% Automation:** Eliminated all manual data entry and processing
- ✅ **200+ Documents Daily:** Processes hundreds of invoices automatically
- ✅ **Zero Manual Intervention:** Fully automated workflow from email to ERP
- ✅ **Complete Audit Trail:** Every operation logged and traceable
- ✅ **Error-Free Routing:** Intelligent routing ensures 100% accuracy
- ✅ **Time Savings:** Reduced processing time from hours to minutes daily

### Performance

- Processes **200+ emails/day** automatically
- Handles **multiple companies** simultaneously
- **Real-time processing** with async operations
- **Minimal resource usage**
- **Cross-platform compatibility** (Windows, Linux, macOS)

---

## Screenshots

### Main Processing Interface
![Process Tab](screenshots/01_process_tab.png)
*Main processing interface with real-time stage tracking, progress indicators, and live counters showing emails checked, selected, and XMLs saved.*

### Settings Configuration
![Settings Tab](screenshots/02_settings_tab.png)
*Comprehensive configuration panel for email settings, folder paths, company tax IDs, and filtering keywords. All settings are easily accessible and can be locked for security.*

### Authorized Senders Management
![Senders Tab](screenshots/03_senders_tab.png)
*Manage authorized email senders with an intuitive interface. Add, remove, import, and export sender lists with file-based persistence.*

### Detailed Processing Logs
![Logs Tab](screenshots/04_logs_tab.png)
*Complete audit trail showing all processing stages, folder validation, system checks, and detailed operation logs. Sensitive data is automatically sanitized.*

### Integrated Help Documentation
![Help Tab](screenshots/05_help_tab.png)
*Built-in help system with comprehensive documentation covering system functionality, configuration steps, and usage instructions. Includes quick access to logs folder.*

---

## Project Structure

```
DocFlow/
├── src/
│   ├── main.py                 # Application entry point
│   └── app/
│       ├── gui.py              # GUI initialization
│       ├── theme.json          # UI theme configuration
│       ├── core/               # Core processing modules
│       │   ├── service.py      # Main processing service
│       │   ├── gmail_processor.py  # Email & document processing
│       │   ├── printer.py      # Cross-platform printing
│       │   ├── validator.py    # System validation
│       │   └── mover_inconsistencias.py  # File management
│       ├── controllers/        # MVC controllers
│       │   └── main_controller.py
│       ├── utils/              # Utilities
│       │   ├── config.py       # Configuration management
│       │   ├── logger.py       # Logging system
│       │   ├── secure_storage.py  # Secure credential storage
│       │   ├── log_sanitizer.py   # Log sanitization
│       │   └── validators.py   # Input validation
│       └── views/              # GUI views
│           ├── main_view.py
│           ├── config_view.py
│           ├── help_view.py
│           ├── remetentes_view.py
│           └── components/     # Reusable components
├── assets/
│   └── icons/
│       └── app.ico
├── requirements.txt
├── README.md
├── SECURITY_AUDIT.md
├── SECURITY_FIXES.md
└── SECURITY_IMPLEMENTATION.md
```

---

## Troubleshooting

### Common Issues

**Email connection fails:**
- Verify IMAP server address
- Check if App Password is used (for Gmail)
- Ensure IMAP is enabled in email account settings
- Check firewall/network settings

**No emails processed:**
- Verify emails are unread
- Check sender is in authorized list
- Verify subject keywords match
- Check ignore keywords aren't blocking emails

**PDFs not printing:**
- Verify printer is configured
- Check printer is online
- Try using default printer (leave printer name empty)
- Check printer permissions

**Files not saving:**
- Verify folder paths exist
- Check write permissions on folders
- Ensure sufficient disk space
- Check network drive connectivity (if applicable)

---

## Development

### Building from Source

```bash
# Clone repository
git clone <repository-url>
cd DocFlow

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Run application
python src/main.py
```

### Packaging

To create a standalone executable:

```bash
pip install pyinstaller
pyinstaller app.spec
```

The executable will be in the `dist/` directory.

---

## Contributing

This is a proprietary project. For questions or customizations, please contact the project maintainer.

---

## License

Proprietary - All rights reserved

See [LICENSE](LICENSE) file for details.

---

## About the Developer

**Diego Carvalho** - AI-Powered Automation Consultant

- 🔗 [LinkedIn](https://linkedin.com/in/diegocarvalho)
- 💻 [GitHub](https://github.com/diegocarvalho)
- 🌐 [Upwork](https://upwork.com/freelancers/diegocarvalho)

**Specializing in:**
- Business process automation
- Document processing systems
- Email workflow automation
- Python desktop applications
- Cross-platform solutions

---

## Acknowledgments

- Built with [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) for modern GUI
- Uses [Keyring](https://github.com/jaraco/keyring) for secure credential storage
- Inspired by real-world business automation needs

---

## Changelog

### Version 1.0.0 (2025-01-08)
- Initial release
- Core document processing functionality
- Cross-platform support
- Enterprise security features
- Professional GUI

---

**⭐ If you find this project useful, please consider giving it a star!**

---

*Last updated: January 2025*

