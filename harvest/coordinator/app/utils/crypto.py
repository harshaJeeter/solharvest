"""Cryptographic utilities for Solana address validation."""
import hashlib
import re
from typing import Optional

import base58


def validate_solana_address(address: str) -> bool:
    """Validate a Solana address by checking length and base58 decoding.

    A valid Solana address is 32-44 characters of base58-encoded data
    that decodes to exactly 32 bytes.
    """
    if not address or not isinstance(address, str):
        return False

    # Check length (base58-encoded 32 bytes is typically 32-44 chars)
    if len(address) < 32 or len(address) > 44:
        return False

    # Check base58 alphabet
    base58_chars = re.compile(r'^[123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz]+$')
    if not base58_chars.match(address):
        return False

    try:
        decoded = base58.b58decode(address)
        return len(decoded) == 32
    except Exception:
        return False


def generate_escrow_address(seed: str, task_id: str) -> str:
    """Generate a deterministic escrow address from a seed and task ID.

    This is a simplified version - in production, this would use
    Solana's PDA (Program Derived Address) mechanism.
    """
    data = f"{seed}:{task_id}".encode()
    hash_bytes = hashlib.sha256(data).digest()
    return base58.b58encode(hash_bytes).decode()
