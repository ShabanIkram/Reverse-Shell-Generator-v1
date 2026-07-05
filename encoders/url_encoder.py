"""
URL encoder for reverse shell payloads.
Percent-encodes characters for web injection scenarios.
Author: Muhammad Shaban
"""
from urllib.parse import quote


def encode(payload: str) -> str:
    """URL-encode all special characters in a payload.

    Uses urllib.parse.quote() with safe='' to encode every character
    that isn't alphanumeric. This produces the most compact URL-safe
    representation for injecting through web parameters, form fields,
    and WAF bypass scenarios.

    Args:
        payload: The raw payload string

    Returns:
        Fully URL-encoded payload string
    """
    return quote(payload, safe='')


def encode_partial(payload: str) -> str:
    """Partially URL-encode — only encode high-risk characters.

    Encodes: space, &, |, >, <, $, `, ;, ", '
    Leaves alphanumeric characters and common symbols readable.

    This is useful when you need to evade character filters without
    making the payload completely unreadable for debugging.

    Args:
        payload: The raw payload string

    Returns:
        Partially URL-encoded payload string
    """
    dangerous = {' ', '&', '|', '>', '<', '$', '`', ';', '"', "'",
                 '(', ')', '{', '}', '[', ']'}
    result = []
    for ch in payload:
        if ch in dangerous:
            result.append(quote(ch, safe=''))
        else:
            result.append(ch)
    return ''.join(result)