# TG COLLECTOR

**Advanced Telegram Terminal Edition** — A professional terminal application for analyzing publicly accessible Telegram group information and exporting authorized username data.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![Platform](https://img.shields.io/badge/platform-Termux%20%7C%20Linux%20%7C%20macOS%20%7C%20Windows-orange)
![License](https://img.shields.io/badge/license-MIT-purple)

---

## 📋 Overview

TG COLLECTOR is a premium terminal application designed to run directly in **Android Termux** (and standard terminals) for analyzing publicly accessible Telegram groups. It provides a beautiful, modern interface for:

- **Multi-user Telegram authentication** — Each user connects their own account independently
- **Public group analysis** — Retrieve group metadata and accessibility information
- **Authorized data export** — Export publicly visible usernames to TXT/CSV formats
- **Local export history** — Track all exports with full metadata
- **Security-first design** — Local-only sessions, no central data collection

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 **Independent Authentication** | Each installation manages its own Telegram session |
| 🎨 **Premium Terminal UI** | Rich-based interface with themes, animations, progress bars |
| 🔍 **Group Analyzer** | Validate links, check accessibility, retrieve metadata |
| 📤 **Multi-format Export** | TXT (one per line), CSV (structured), JSON (bonus) |
| 📋 **Export History** | Local SQLite database with full audit trail |
| 🔒 **Security Hardened** | Encrypted credentials, secure session permissions, git exclusions |
| 📱 **Termux Optimized** | Responsive design for mobile terminal widths |

---

## 🚀 Quick Start (Termux)

```bash
# 1. Update packages
pkg update && pkg upgrade -y

# 2. Install dependencies
pkg install python git -y

# 3. Clone repository
git clone https://github.com/YOUR_USERNAME/TG-COLLECTOR.git
cd TG-COLLECTOR

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Configure credentials
cp .env.example .env
# Edit .env with your API credentials (see below)

# 6. Run
python main.py
```

---

## 🔑 Getting Telegram API Credentials

**Required for every user** — Each person must use their own credentials:

1. Go to [my.telegram.org](https://my.telegram.org)
2. Log in with your Telegram account
3. Navigate to **API Development Tools**
4. Create a new application:
   - **App title**: TG Collector (or your choice)
   - **Short name**: tgcollector
   - **Platform**: Other
5. Copy your **API ID** and **API Hash**
6. Add to `.env` file:

```env
API_ID=1234567
API_HASH=abcdef1234567890abcdef1234567890
```

---

## 📖 Usage Guide

### Main Menu Options

```
1. 🔐 Connect Telegram Account    — Authenticate with your Telegram account
2. 👤 Account Information         — View connected account details
3. 🔍 Public Group Analyzer       — Analyze a public group's metadata
4. 📤 Authorized Data Export      — Export usernames from a public group
5. 📋 Export History              — View past exports with metadata
6. ⚙️ Account Settings            — Manage session, disconnect, clear data
7. 🔒 Security Settings           — View permissions, cleanup exports
8. ℹ️ About Project               — Application information
9. 🚪 Exit                        — Quit application
```

### Connecting Your Account

1. Select **Option 1** from main menu
2. Enter your **API ID** and **API Hash** (from .env or manual entry)
3. Enter your **phone number** with country code (e.g., `+1234567890`)
4. Enter the **verification code** sent by Telegram
5. If **Two-Step Verification** is enabled, enter your password
6. Done! Your session is saved locally

### Analyzing a Public Group

1. Select **Option 3** (Public Group Analyzer)
2. Enter group link:
   - `https://t.me/example_group`
   - `@example_group`
   - Numeric ID: `-1001234567890`
3. View group information:
   - Title, username, type, member count
   - Verification status, restrictions
   - Accessibility assessment

### Exporting Usernames

1. Select **Option 4** (Authorized Data Export)
2. Enter public group link
3. Choose format: **TXT** or **CSV**
4. Review preview of collected usernames
5. Export saved to `exports/` folder
6. Record added to export history

---

## 📁 Project Structure

```
TG-COLLECTOR/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── config.py              # Configuration management
├── database.py            # SQLite database layer
├── .env.example           # Environment template
├── .gitignore             # Git exclusions
│
├── auth/                  # Authentication module
│   ├── login.py           # Telegram auth workflow
│   ├── session.py         # Session management
│   └── security.py        # Credential encryption
│
├── dashboard/             # Terminal UI
│   ├── banner.py          # ASCII logo & banner
│   ├── menu.py            # Interactive menus
│   └── interface.py       # Display components
│
├── modules/               # Core functionality
│   ├── group_analyzer.py  # Group analysis & collection
│   ├── data_processor.py  # Username validation & deduplication
│   └── exporter.py        # TXT/CSV/JSON export
│
├── utils/                 # Utilities
│   ├── validators.py      # Input validation
│   ├── logger.py          # Structured logging
│   └── helpers.py         # Common helpers
│
├── assets/
│   └── logo.txt           # ASCII logo
│
├── exports/               # Export output (gitignored)
│
└── tests/                 # Unit tests
    ├── test_auth.py
    ├── test_export.py
    └── test_validators.py
```

---

## 🔒 Security

### Data Protection

- **No central servers** — All data stays on your device
- **Local sessions** — Telegram session files never leave your machine
- **Encrypted credentials** — API credentials encrypted at rest (Fernet)
- **Secure permissions** — Session files set to `600` (owner only)
- **Git exclusions** — `.env`, `*.session`, `exports/` in `.gitignore`

### Privacy Compliance

- Only **publicly visible** usernames collected via official Telegram API
- **No phone numbers**, hidden usernames, or private data accessed
- Respects **Telegram privacy settings** — hidden usernames not collected
- **No automated messages**, invites, or group actions performed
- Collection scope clearly documented in every export

### Best Practices

```bash
# Secure your session file
chmod 600 tg_collector_session.session

# Regular cleanup
# Use Menu Option 7 → Export Data Cleanup

# Review export history
# Use Menu Option 5 → Export History
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `API_ID` | Telegram API ID | Required |
| `API_HASH` | Telegram API Hash | Required |
| `SESSION_NAME` | Session file name | `tg_collector_session` |
| `EXPORT_DIR` | Export directory | `exports/` |
| `THEME` | UI theme | `dark` |

### Themes

- **dark** — Black/navy with cyan accents (default)
- **navy** — Deep navy with blue accents
- **cyberpunk** — High contrast magenta/cyan/yellow

---

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test module
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_export.py -v
python -m pytest tests/test_validators.py -v
```

---

## 📦 Requirements

| Package | Version | Purpose |
|---------|---------|---------|
| `telethon` | ≥1.34.0 | Telegram API client |
| `rich` | ≥13.7.0 | Terminal UI |
| `questionary` | ≥2.0.1 | Interactive menus |
| `python-dotenv` | ≥1.0.0 | Environment config |
| `cryptography` | ≥42.0.0 | Credential encryption |
| `pytest` | ≥7.4.0 | Testing |

---

## 🐛 Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `API_ID not set` | Copy `.env.example` to `.env` and add credentials |
| `Invalid API Hash` | Must be 32-character hex string from my.telegram.org |
| `Phone number invalid` | Use full international format: `+1234567890` |
| `Verification code expired` | Request new code (codes expire in ~1 minute) |
| `Rate limited (FloodWait)` | Wait the specified seconds before retrying |
| `Session file permission` | Run: `chmod 600 tg_collector_session.session` |
| `Module not found` | Run: `pip install -r requirements.txt` |

### Termux-Specific

```bash
# If pip fails, try:
pip install --break-system-packages -r requirements.txt

# If telethon fails to install:
pkg install libffi openssl
pip install --break-system-packages -r requirements.txt

# For storage access:
termux-setup-storage
```

---

## 📝 Export Formats

### TXT Format
```
# TG COLLECTOR Export
# Group: Example Group
# Username: @examplegroup
# Date: 2026-12-07 14:30:00
# Records: 150
# Source: Public Telegram API
#
@user1
@user2
@user3
...
```

### CSV Format
```csv
username,group_title,group_username,group_id,group_type,export_date,export_source,collection_method
@user1,Example Group,@examplegroup,-1001234567890,channel,2026-12-07T14:30:00,Telegram Public API,authorized_public_collection
@user2,Example Group,@examplegroup,-1001234567890,channel,2026-12-07T14:30:00,Telegram Public API,authorized_public_collection
...
```

### JSON Format (Bonus)
```json
{
  "meta": {
    "application": "TG COLLECTOR",
    "version": "1.0.0",
    "export_date": "2026-12-07T14:30:00",
    "group": { "title": "Example Group", ... },
    "record_count": 150,
    "privacy_notice": "Only publicly visible usernames collected..."
  },
  "usernames": ["@user1", "@user2", "..."]
}
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — See [LICENSE](LICENSE) for details.

---

## ⚠️ Disclaimer

**TG COLLECTOR is for authorized, legitimate use only.**

- Only analyze **publicly accessible** groups you have permission to access
- Respect **Telegram's Terms of Service** and **API Terms**
- Do not use for spam, harassment, or unauthorized data collection
- Users are responsible for compliance with applicable laws
- The authors accept no liability for misuse

---

## 🙏 Acknowledgments

- [Telethon](https://github.com/LonamiWebs/Telethon) — Telegram API library
- [Rich](https://github.com/Textualize/rich) — Terminal formatting
- [Questionary](https://github.com/tmbo/questionary) — Interactive prompts
- [Cryptography](https://github.com/pyca/cryptography) — Encryption

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/TG-COLLECTOR/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/TG-COLLECTOR/discussions)

---

<div align="center">

**TG COLLECTOR** — Advanced Telegram Terminal Edition

Made with ❤️ for the Termux community

</div>