"""
Utility Module
Contains helper functions for binary conversions and formatting metadata.
"""

from typing import Any, Tuple
import json

def str_to_bin(data: str) -> str:
    """
    Convert a string data into its binary representation.
    Each character becomes an 8-bit binary string.
    """
    return ''.join(format(ord(i), '08b') for i in data)

def bin_to_str(binary_data: str) -> str:
    """
    Convert binary string data back to an ASCII string.
    """
    chars = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    return ''.join(chars)

def create_payload(message: str, author: str = "", timestamp: str = "") -> str:
    """
    Construct a JSON string containing the metadata and the actual message.
    This structured payload guarantees we can always parse back the ownership.
    """
    payload_dict = {
        "message": message,
        "author": author,
        "timestamp": timestamp
    }
    return json.dumps(payload_dict)

def parse_payload(payload_str: str) -> dict:
    """
    Parse a JSON payload back into a dictionary.
    """
    try:
        return json.loads(payload_str)
    except json.JSONDecodeError:
        return {"message": payload_str, "author": "", "timestamp": ""}
