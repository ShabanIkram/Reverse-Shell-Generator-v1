#!/usr/bin/env python3
"""
GhostForge — Reverse Shell Generator
Author: Muhammad Shaban
Version: 1.0

A pure-Python command-line tool that generates ready-to-use reverse shell
one-liners across 10 different shell types for authorized penetration testing.

Usage:
    python ghostforge.py --ip 192.168.1.10 --port 4444
    python ghostforge.py --ip 10.0.0.1 --port 9001 --type bash --encode base64
    python ghostforge.py --ip 10.0.0.1 --port 9001 --format json --output shells.json
    python ghostforge.py --ip 10.0.0.1 --port 9001 --type powershell --copy --listener
"""

import argparse
import sys
import os
import textwrap
import importlib

# ── Import generators ──────────────────────────────────────────────────────────
from generators import (
    bash, python_shell, powershell, netcat,
    php, perl, ruby, socat, awk,
)
from encoders import base64_encoder, url_encoder
from output import formatter

# ── Banner ─────────────────────────────────────────────────────────────────────
BANNER = r"""
   ____ _               ____  __ _
  / ___| |__   ___  ___/ ___|/ _| | ___ _ __
 | |  _| '_ \ / _ \/ _ \___ \ |_| |/ _ \ '__|
 | |_| | | | |  __/ (_) |__) |  _| |  __/ |
  \____|_| |_|\___|\___/____/|_| |_|\___|_|

  ╔══════════════════════════════════════════╗
  ║     Reverse Shell Generator v1.0        ║
  ║     Author: Muhammad Shaban             ║
  ╚══════════════════════════════════════════╝
"""

DISCLAIMER = (
    "[!] For authorized penetration testing only. Use responsibly.\n"
    "[!] Ensure you have explicit written permission before using.\n"
)

# ── Shell type registry ────────────────────────────────────────────────────────
SHELL_TYPES = {
    "bash": {
        "module": bash,
        "description": "Bash /dev/tcp reverse shells",
    },
    "python2": {
        "module": python_shell,
        "description": "Python 2 reverse shells",
    },
    "python3": {
        "module": python_shell,
        "description": "Python 3 reverse shells",
    },
    "powershell": {
        "module": powershell,
        "description": "PowerShell reverse shells (Windows)",
    },
    "netcat": {
        "module": netcat,
        "description": "Netcat and Ncat reverse shells",
    },
    "php": {
        "module": php,
        "description": "PHP reverse shells",
    },
    "perl": {
        "module": perl,
        "description": "Perl reverse shells",
    },
    "ruby": {
        "module": ruby,
        "description": "Ruby reverse shells",
    },
    "socat": {
        "module": socat,
        "description": "Socat reverse shells",
    },
    "awk": {
        "module": awk,
        "description": "AWK reverse shells",
    },
}


def parse_args() -> argparse.Namespace:
    """Parse and validate command-line arguments.

    Defines all CLI arguments with argparse, then validates IP format
    and port range before returning. Invalid inputs print an error and
    exit with status code 1.

    Returns:
        argparse.Namespace with validated .ip, .port, .type, .encode,
        .output, .format, .copy, .listener, and .obfuscate attributes.
    """
    parser = argparse.ArgumentParser(
        prog="ghostforge",
        description=(
            "GhostForge - Reverse Shell Generator for "
            "authorized penetration testing"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python ghostforge.py --ip 192.168.1.10 --port 4444
              python ghostforge.py --ip 10.0.0.1 --port 9001 --type bash --encode base64
              python ghostforge.py --ip 10.0.0.1 --port 9001 --format json --output shells.json
              python ghostforge.py --ip 10.0.0.1 --port 9001 --type powershell --copy --listener
        """),
    )

    # Required arguments
    parser.add_argument(
        "--ip", "-i",
        required=True,
        help="Attacker's IP address (IPv4 or IPv6)",
    )

    parser.add_argument(
        "--port", "-p",
        required=True,
        type=int,
        help="Listener port (1-65535)",
    )

    # Shell type selection
    type_choices = list(SHELL_TYPES.keys()) + ["all"]
    parser.add_argument(
        "--type", "-t",
        choices=type_choices,
        default="all",
        help=(
            f"Shell type to generate (default: all). "
            f"Choices: {', '.join(type_choices)}"
        ),
    )

    # Encoding method
    parser.add_argument(
        "--encode", "-e",
        choices=["base64", "url", "none"],
        default="none",
        help="Encoding method for payloads (default: none)",
    )

    # Output file path
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Save output to file (optional)",
    )

    # Output format
    parser.add_argument(
        "--format", "-f",
        choices=["plain", "json", "markdown"],
        default="plain",
        help="Output format (default: plain)",
    )

    # Bonus: copy to clipboard
    parser.add_argument(
        "--copy", "-c",
        action="store_true",
        default=False,
        help="Copy the first payload to clipboard (requires pyperclip)",
    )

    # Bonus: show listener command
    parser.add_argument(
        "--listener", "-l",
        action="store_true",
        default=False,
        help="Print the matching netcat listener command",
    )

    # Bonus: obfuscate payloads
    parser.add_argument(
        "--obfuscate",
        action="store_true",
        default=False,
        help=(
            "Add random variable names to Python/Bash payloads "
            "to evade basic signature detection"
        ),
    )

    args = parser.parse_args()

    # ── Validate IP address ───────────────────────────────────────────────
    try:
        import ipaddress
        ipaddress.ip_address(args.ip)
    except ValueError:
        print(f"[!] Error: Invalid IP address format: {args.ip}")
        sys.exit(1)

    # ── Validate port range ───────────────────────────────────────────────
    if not (1 <= args.port <= 65535):
        print(
            f"[!] Error: Port must be between 1 and 65535, "
            f"got {args.port}"
        )
        sys.exit(1)

    return args


def collect_payloads(ip: str, port: int, shell_type: str,
                     obfuscate: bool = False) -> list:
    """Collect raw payloads from all requested generators.

    Iterates through the SHELL_TYPES registry and calls each generator's
    generate() function. Each generator returns a dict of variants, which
    are flattened into a list of dicts with type, payload, and encoding keys.

    Args:
        ip: Attacker IP address
        port: Listener port
        shell_type: Type key from SHELL_TYPES or "all"
        obfuscate: If True, pass obfuscation flag to supported generators

    Returns:
        List of dicts: [{"type": "bash_tcp", "payload": "...", "encoding": "none"}, ...]
    """
    payloads = []

    def _add_from_module(module, type_key, module_name=""):
        """Helper to extract payloads from a generator module."""
        try:
            kwargs = {"ip": ip, "port": port}
            if module_name == "python_shell" and obfuscate:
                kwargs["obfuscate"] = True

            generated = module.generate(**kwargs)
            for variant, payload in generated.items():
                payloads.append({
                    "type": variant,
                    "payload": str(payload),
                    "encoding": "none",
                })
        except Exception as e:
            print(f"[!] Warning: Failed to generate {type_key}: {e}")

    if shell_type == "all":
        for stype, info in SHELL_TYPES.items():
            mod_name = info["module"].__name__.split(".")[-1]
            _add_from_module(info["module"], stype, mod_name)
    elif shell_type in SHELL_TYPES:
        info = SHELL_TYPES[shell_type]
        mod_name = info["module"].__name__.split(".")[-1]
        _add_from_module(info["module"], shell_type, mod_name)
    else:
        print(f"[!] Error: Unknown shell type '{shell_type}'")
        sys.exit(1)

    return payloads


def apply_encoding(payloads: list, encoding: str) -> list:
    """Apply encoding/obfuscation to payloads.

    For each payload in the list, applies the requested encoding:
      - base64: Wraps in a shell-appropriate decoder command
      - url: Percent-encodes all special characters
      - none: Returns payloads unchanged

    PowerShell's native -EncodedCommand is already generated by the
    generator module and is not double-encoded.

    Args:
        payloads: List of dicts with type, payload, and encoding keys
        encoding: One of "base64", "url", or "none"

    Returns:
        List of dicts with updated payload and encoding fields
    """
    if encoding == "none":
        return payloads

    encoded_payloads = []

    for shell in payloads:
        stype = shell["type"]
        raw = shell["payload"]

        if encoding == "base64":
            # PowerShell's -EncodedCommand is already native Base64
            if stype == "powershell_encoded_command":
                encoded_payloads.append(shell)
                continue

            encoded = base64_encoder.encode(raw, stype)
            encoded_payloads.append({
                "type": stype,
                "payload": encoded,
                "encoding": "base64",
            })

        elif encoding == "url":
            encoded = url_encoder.encode(raw)
            encoded_payloads.append({
                "type": stype,
                "payload": encoded,
                "encoding": "url",
            })

    return encoded_payloads


def handle_copy(payloads: list) -> None:
    """Copy the first payload to clipboard if --copy is set.

    Uses pyperclip if available. Prints a helpful install message if
    pyperclip is not installed, then continues without error.

    Args:
        payloads: List of payload dicts; copies payloads[0]["payload"]
    """
    if not payloads:
        return

    try:
        import pyperclip
        first_payload = payloads[0]["payload"]
        pyperclip.copy(first_payload)
        print(
            f"[+] Copied first payload to clipboard "
            f"({len(first_payload)} chars)"
        )
    except ImportError:
        print("[!] pyperclip not installed. Install with: pip install pyperclip")
    except Exception as e:
        print(f"[!] Failed to copy to clipboard: {e}")


def get_listener_command(payloads: list, port: int) -> str:
    """Determine the appropriate listener command based on payload types.

    Checks the first payload's type to select a matching listener:
      - socat  → socat TCP-LISTEN:PORT,fork STDOUT
      - ncat   → ncat --ssl -lvnp PORT (if SSL variant)
      - default → nc -lvnp PORT

    Args:
        payloads: List of payload dicts (uses first entry for type detection)
        port: The listener port

    Returns:
        Listener command string with {port} placeholder filled
    """
    if not payloads:
        return f"nc -lvnp {port}"

    stype = payloads[0]["type"]

    if "socat" in stype:
        return f"socat TCP-LISTEN:{port},fork STDOUT"
    elif "ncat" in stype and "ssl" in stype:
        return f"ncat --ssl -lvnp {port}"
    else:
        return f"nc -lvnp {port}"


def write_output(content: str, output_file: str = None) -> None:
    """Write content to stdout and optionally to a file.

    Always prints to terminal. If output_file is provided, attempts to
    write the content to that file, creating intermediate directories as
    needed.

    Args:
        content: The formatted output string
        output_file: Optional file path to save output to
    """
    print(content)

    if output_file:
        try:
            out_dir = os.path.dirname(output_file)
            if out_dir and not os.path.exists(out_dir):
                os.makedirs(out_dir, exist_ok=True)

            with open(output_file, "w") as f:
                f.write(content)
            print(f"\n[+] Output saved to: {output_file}")
        except IOError as e:
            print(f"[!] Error writing to file '{output_file}': {e}")


def main():
    """Main entry point for GhostForge.

    Orchestrates the full pipeline:
      1. Display banner and disclaimer
      2. Parse and validate CLI arguments
      3. Collect raw payloads from generators
      4. Apply encoding if requested
      5. Format output (plain / JSON / Markdown)
      6. Print to terminal and optionally save to file
      7. Copy to clipboard if --copy is set
    """
    # ── Display banner and disclaimer ──────────────────────────────────────
    print(BANNER)
    print(DISCLAIMER)

    # ── Parse arguments ────────────────────────────────────────────────────
    args = parse_args()

    print(f"[*] Target IP : {args.ip}")
    print(f"[*] Port      : {args.port}")
    print(f"[*] Shell Type: {args.type}")
    print(f"[*] Encoding  : {args.encode}")
    print(f"[*] Format    : {args.format}")
    if args.obfuscate:
        print(f"[*] Obfuscate : Enabled")
    print("")

    # ── Collect raw payloads ───────────────────────────────────────────────
    print("[*] Generating payloads...")
    raw_payloads = collect_payloads(
        args.ip, args.port, args.type, args.obfuscate
    )

    # For PowerShell with base64 encoding, ensure the native encoded version
    # is properly included
    if args.encode == "base64":
        has_powershell = any(
            "powershell" in p["type"] for p in raw_payloads
        )
        if has_powershell:
            ps_encoded = powershell._encode_powershell_command(
                args.ip, args.port
            )
            raw_payloads = [
                p for p in raw_payloads
                if p["type"] != "powershell_encoded_command"
            ]
            raw_payloads.append({
                "type": "powershell_encoded_command",
                "payload": ps_encoded,
                "encoding": "base64",
            })

    # ── Apply encoding ─────────────────────────────────────────────────────
    if args.encode != "none":
        payloads = apply_encoding(raw_payloads, args.encode)
    else:
        payloads = raw_payloads

    if not payloads:
        print("[!] No payloads generated. Check your inputs.")
        sys.exit(1)

    # ── Determine listener command ─────────────────────────────────────────
    listener_cmd = ""
    if args.listener:
        listener_cmd = get_listener_command(payloads, args.port)
        listener_cmd = listener_cmd.format(port=args.port)

    # ── Format output ──────────────────────────────────────────────────────
    if args.format == "json":
        output = formatter.format_json(
            payloads, args.listener, listener_cmd
        )
    elif args.format == "markdown":
        output = formatter.format_markdown(
            payloads, args.listener, listener_cmd
        )
    else:
        output = formatter.format_plain(
            payloads, args.listener, listener_cmd
        )

    # ── Output ─────────────────────────────────────────────────────────────
    print(f"[*] Done! Generated {len(payloads)} payload(s).\n")
    write_output(output, args.output)

    # ── Copy to clipboard ──────────────────────────────────────────────────
    if args.copy:
        handle_copy(payloads)

    print("")


if __name__ == "__main__":
    main()