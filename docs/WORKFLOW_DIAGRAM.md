# DocFlow - Workflow Diagram

## Complete Processing Flow

```mermaid
flowchart TD
    Start([Application Start]) --> Init[Initialize Settings]
    Init --> Validate[Validate Prerequisites]
    Validate -->|Errors Found| ErrorLog[Log Errors & Stop]
    Validate -->|OK| Connect[Connect to IMAP Server]
    
    Connect --> Select[Select INBOX]
    Select --> Search[Search Unread Emails]
    Search -->|No Emails| End([Processing Complete])
    Search -->|Emails Found| LoopStart{For Each Email}
    
    LoopStart --> CheckSender{Sender Authorized?}
    CheckSender -->|No| Skip1[Skip Email]
    CheckSender -->|Yes| CheckSubject{Subject Has Keywords?}
    
    CheckSubject -->|No| Skip1
    CheckSubject -->|Yes| CheckIgnore{Subject Ignored?}
    
    CheckIgnore -->|Yes| Skip1
    CheckIgnore -->|No| ProcessEmail[Process Email]
    
    ProcessEmail --> Fetch[Fetch Email Content]
    Fetch --> Extract[Extract Attachments]
    Extract --> CheckXML{Has XML?}
    
    CheckXML -->|No| Skip1
    CheckXML -->|Yes| SaveXML[Save XML to Temp]
    SaveXML --> Parse[Parse XML Data]
    
    Parse --> ExtractData[Extract Fields:<br/>- Supplier<br/>- Invoice Number<br/>- Value<br/>- Date<br/>- Tax ID]
    
    ExtractData --> ValidateXML{XML Valid?}
    ValidateXML -->|No| LogError[Log Error & Continue]
    ValidateXML -->|Yes| IdentifyCompany{Identify Company}
    
    IdentifyCompany -->|Tax ID = Company A| RouteA[Route to Company A Folder]
    IdentifyCompany -->|Tax ID = Company B| RouteB[Route to Company B Folder]
    IdentifyCompany -->|Other| RouteOther[Route to Others Folder]
    
    RouteA --> SaveFinalA[Save XML to Destination]
    RouteB --> SaveFinalB[Save XML to Destination]
    RouteOther --> SaveFinalOther[Save XML to Destination]
    
    SaveFinalA --> GenerateReport[Generate Excel Report]
    SaveFinalB --> GenerateReport
    SaveFinalOther --> GenerateReport
    
    GenerateReport --> CheckPDF{Has PDF?}
    CheckPDF -->|No| MarkRead[Mark Email as Read]
    CheckPDF -->|Yes| CheckDuplicate{PDF Already Printed?}
    
    CheckDuplicate -->|Yes| MarkRead
    CheckDuplicate -->|No| SavePDF[Save PDF to Date Folder]
    SavePDF --> Print[Print PDF]
    Print --> MarkRead
    
    MarkRead --> NextEmail{More Emails?}
    NextEmail -->|Yes| LoopStart
    NextEmail -->|No| MoveInconsistencies[Move Inconsistencies]
    
    MoveInconsistencies --> End
    Skip1 --> NextEmail
    LogError --> NextEmail
    ErrorLog --> End
    
    style Start fill:#90EE90
    style End fill:#FFB6C1
    style ErrorLog fill:#FF6B6B
    style ProcessEmail fill:#87CEEB
    style GenerateReport fill:#DDA0DD
    style Print fill:#F0E68C
```

---

## System Architecture

```mermaid
graph TB
    subgraph GUI["GUI Layer (CustomTkinter)"]
        MainView[Main View]
        ConfigView[Config View]
        RemetentesView[Remetentes View]
        HelpView[Help View]
        LogPanel[Log Panel]
    end
    
    subgraph Controller["Controller Layer"]
        MainController[Main Controller]
    end
    
    subgraph Core["Core Processing"]
        CoreService[Core Service]
        GmailProcessor[Gmail Processor]
        Validator[System Validator]
        Printer[Printer Module]
    end
    
    subgraph Utils["Utilities"]
        Settings[Settings Manager]
        Logger[Logger]
        SecureStorage[Secure Storage]
        LogSanitizer[Log Sanitizer]
        Validators[Input Validators]
    end
    
    subgraph External["External Systems"]
        IMAP[IMAP Server]
        FileSystem[File System]
        PrinterHW[Printer Hardware]
        Keyring[OS Keyring]
    end
    
    MainView --> MainController
    ConfigView --> MainController
    RemetentesView --> MainController
    
    MainController --> CoreService
    MainController --> Settings
    
    CoreService --> GmailProcessor
    CoreService --> Validator
    CoreService --> Printer
    CoreService --> Logger
    
    GmailProcessor --> IMAP
    GmailProcessor --> FileSystem
    
    Printer --> PrinterHW
    
    Settings --> SecureStorage
    SecureStorage --> Keyring
    
    Logger --> LogSanitizer
    Logger --> FileSystem
    
    Validator --> Validators
    Validator --> IMAP
    Validator --> PrinterHW
    
    style GUI fill:#E6F3FF
    style Controller fill:#FFE6CC
    style Core fill:#E6FFE6
    style Utils fill:#FFF0E6
    style External fill:#F0F0F0
```

---

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant Controller
    participant Service
    participant IMAP
    participant Processor
    participant FileSystem
    participant Excel
    
    User->>GUI: Click "Execute"
    GUI->>Controller: start_job()
    Controller->>Service: run()
    
    Service->>Service: Validate Prerequisites
    Service->>IMAP: Connect & Login
    IMAP-->>Service: Connection OK
    
    Service->>IMAP: Search Unread Emails
    IMAP-->>Service: Email IDs
    
    loop For Each Email
        Service->>IMAP: Fetch Email
        IMAP-->>Service: Email Content
        
        Service->>Processor: Extract Attachments
        Processor-->>Service: XML & PDF Files
        
        Service->>Processor: Parse XML
        Processor-->>Service: Extracted Data
        
        Service->>Service: Route by Tax ID
        
        Service->>FileSystem: Save XML
        Service->>Excel: Generate Report
        Service->>FileSystem: Save PDF
        Service->>Service: Print PDF
        
        Service->>IMAP: Mark as Read
    end
    
    Service->>Controller: Log Messages
    Controller->>GUI: Update UI
    GUI->>User: Show Results
```

---

## Security Flow

```mermaid
flowchart LR
    subgraph Input["User Input"]
        EmailInput[Email Address]
        PasswordInput[Password]
        ConfigInput[Configuration]
    end
    
    subgraph Validation["Validation Layer"]
        EmailVal[Email Validator]
        PathVal[Path Validator]
        CNPJVal[CNPJ Validator]
    end
    
    subgraph Storage["Secure Storage"]
        Keyring[OS Keyring]
        ConfigFile[Config File<br/>600 Permissions]
    end
    
    subgraph Processing["Processing"]
        Sanitizer[Log Sanitizer]
        Logger[Logger]
    end
    
    EmailInput --> EmailVal
    PasswordInput --> Keyring
    ConfigInput --> PathVal
    ConfigInput --> CNPJVal
    
    EmailVal -->|Valid| ConfigFile
    PathVal -->|Valid| ConfigFile
    CNPJVal -->|Valid| ConfigFile
    
    Keyring -->|Encrypted| Processing
    ConfigFile -->|No Passwords| Processing
    
    Processing --> Sanitizer
    Sanitizer --> Logger
    Logger -->|Sanitized| LogFile[Log File<br/>600 Permissions]
    
    style Keyring fill:#90EE90
    style Sanitizer fill:#FFE4B5
    style LogFile fill:#87CEEB
```

---

## Component Interaction

```mermaid
graph LR
    subgraph Views["Views"]
        MV[Main View]
        CV[Config View]
        RV[Remetentes View]
    end
    
    subgraph Controller["Controller"]
        MC[Main Controller]
    end
    
    subgraph Core["Core"]
        CS[Core Service]
        GP[Gmail Processor]
        V[Validator]
        P[Printer]
    end
    
    subgraph Utils["Utils"]
        S[Settings]
        L[Logger]
        SS[Secure Storage]
        LS[Log Sanitizer]
    end
    
    MV --> MC
    CV --> MC
    RV --> MC
    
    MC --> CS
    MC --> S
    
    CS --> GP
    CS --> V
    CS --> P
    CS --> L
    
    S --> SS
    L --> LS
    
    style Views fill:#E6F3FF
    style Controller fill:#FFE6CC
    style Core fill:#E6FFE6
    style Utils fill:#FFF0E6
```

---

## Email Filtering Logic

```mermaid
flowchart TD
    Email[Unread Email] --> GetHeaders[Get Email Headers]
    GetHeaders --> Sender[Extract Sender]
    GetHeaders --> Subject[Extract Subject]
    
    Sender --> CheckSenderList{Sender in<br/>Authorized List?}
    CheckSenderList -->|No| Reject1[Reject Email]
    CheckSenderList -->|Yes| CheckSubject
    
    Subject --> CheckSubject{Subject Contains<br/>Required Keywords?}
    CheckSubject -->|No| Reject2[Reject Email]
    CheckSubject -->|Yes| CheckIgnore
    
    CheckSubject --> CheckIgnore{Subject Contains<br/>Ignore Keywords?}
    CheckIgnore -->|Yes| Reject3[Reject Email]
    CheckIgnore -->|No| Accept[Accept Email<br/>Process Attachments]
    
    Reject1 --> End([End])
    Reject2 --> End
    Reject3 --> End
    Accept --> End
    
    style Accept fill:#90EE90
    style Reject1 fill:#FF6B6B
    style Reject2 fill:#FF6B6B
    style Reject3 fill:#FF6B6B
```

---

## Document Routing Logic

```mermaid
flowchart TD
    XML[XML File] --> Parse[Parse XML]
    Parse --> ExtractCNPJ[Extract Tax ID]
    ExtractCNPJ --> GetCNPJA[Get Company A Tax ID]
    ExtractCNPJ --> GetCNPJB[Get Company B Tax ID]
    
    GetCNPJA --> CompareA{Tax ID =<br/>Company A?}
    GetCNPJB --> CompareB{Tax ID =<br/>Company B?}
    
    CompareA -->|Yes| RouteA[Route to<br/>Company A Folder]
    CompareB -->|Yes| RouteB[Route to<br/>Company B Folder]
    CompareA -->|No| CheckB{Check Company B}
    CompareB -->|No| RouteOther[Route to<br/>Others Folder]
    
    CheckB --> CompareB
    
    RouteA --> SaveA[Save to Folder A]
    RouteB --> SaveB[Save to Folder B]
    RouteOther --> SaveOther[Save to Others Folder]
    
    SaveA --> ReportA[Generate Report<br/>in Folder A]
    SaveB --> ReportB[Generate Report<br/>in Folder B]
    SaveOther --> ReportOther[Generate Report<br/>in Others Folder]
    
    ReportA --> Done([Complete])
    ReportB --> Done
    ReportOther --> Done
    
    style RouteA fill:#87CEEB
    style RouteB fill:#DDA0DD
    style RouteOther fill:#F0E68C
```

---

## Notes

- All diagrams use Mermaid syntax and can be rendered in:
  - GitHub README files
  - Markdown viewers (VS Code, Typora, etc.)
  - Documentation sites (GitBook, MkDocs, etc.)
  - Online Mermaid editors

- Colors are used to distinguish different types of operations:
  - Green: Start/Success states
  - Red: Error/Reject states
  - Blue: Processing operations
  - Yellow: Warning/Other states
  - Purple: Special operations


