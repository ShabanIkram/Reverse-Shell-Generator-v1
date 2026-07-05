# GhostForge 👻 — Reverse Shell Generator

**Author: Muhammad Shaban**  
**Version: 1.0**  
**License: For authorized penetration testing only**

---

## ⚠️ Legal Disclaimer
GhostForge is designed for **authorized security professionals** conducting
legitimate penetration tests, red team exercises, and security assessments.
**Unauthorized use** against systems you do not own or lack written permission
to test is illegal and unethical.

---

## What is GhostForge?

GhostForge is a **pure-Python command-line tool** that generates ready-to-use
reverse shell one-liners for penetration testing. Instead of memorizing or
copy-pasting from cheat sheets, you run one command and get all the payloads
you need — formatted, encoded, and ready to paste into a terminal.

**10 shell types · 3 encoding methods · 3 output formats · Zero dependencies**

---

## How It Works
Each generator module uses Python f-strings to inject your IP and port into
the correct syntax for that shell type. No templates, no config files —
just your two inputs turned into a dozen payload variants.

---

## Installation

```bash
# Requirements: Python 3.8+
# No pip install needed.

cd shellforge
python ghostforge.py --ip 127.0.0.1 --port 4444 --type bash

# Optional: for --copy clipboard support
pip install pyperclip