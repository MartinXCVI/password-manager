# Personal Password Manager

## 📄 Introduction

A secure, command-line password manager built with Python. Features strong AES encryption, SHA-256 hashing, and local MySQL database storage. Store, retrieve, and generate passwords with confidence using industry-standard cryptographic practices and a clean, intuitive CLI interface

---

## 🔐 Security Features

- **AES-256-CBC** encryption with HMAC authentication
- **PBKDF2** key derivation (100,000 iterations)
- **Salt-based** protection against rainbow table attacks
- **Device-specific secrets** for additional security layer
- **No cloud storage** - your passwords stay on your device

---

## 📋 Quick Start

### Prerequisites
- Python 3.8+
- MySQL Server

### Installation

1. Clone the repository:

```bash
git clone https://github.com/MartinXCVI/password-manager.git
cd password-manager
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set up your MySQL database and update src/config/db_config.py

4. Run initial setup:

```
python -m src.config.config
```

### Environment Variables

Create an `.env` file in the root directory.
```
DB_HOST=
DB_USER=
DB_PASSWORD=
DB_PORT=
DB_NAME=
DEBUG=
```

### Usage

#### Add a password entry:

```
python -m src.password_manager add -s "Gmail" -u "https://gmail.com" -l "john@example.com"
```

#### Retrieve passwords:

```
python -m src.password_manager extract -s "Gmail"
python -m src.password_manager extract -s "Gmail" --copy  # Copy to clipboard
```

#### Generate secure passwords:

```
python -m src.password_manager generate --length 32
```

---

## 📚 Learn More

- [Python argparse - Command-line interface parsing](https://docs.python.org/3/library/argparse.html)
- [MySQL Connector/Python - Database connectivity](https://dev.mysql.com/doc/connector-python/en/)
- [hashlib - Cryptographic hashing (SHA-256)](https://docs.python.org/3/library/hashlib.html)
- [getpass - Secure password input](https://docs.python.org/3/library/getpass.html)
- [python-dotenv - Handle of environment variables within Python apps](https://pypi.org/project/python-dotenv/)
- [Rich - Terminal formatting and colors](https://rich.readthedocs.io/en/stable/)
- [cryptography - Modern cryptographic library for Python](https://cryptography.io/en/latest/)
- [PBKDF2 - Password-based key derivation](https://en.wikipedia.org/wiki/PBKDF2)
- [Salt (Cryptography)](https://en.wikipedia.org/wiki/Salt_(cryptography))
- [pyperclip - Cross-platform clipboard operations](https://pypi.org/project/pyperclip/)
- [Python random - Secure random generation](https://docs.python.org/3/library/random.html)
- [Python string - String constants for password generation](https://docs.python.org/3/library/string.html)

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).

---

## 🧑‍💻 Developer

- [**MartinXCVI**](https://github.com/MartinXCVI)