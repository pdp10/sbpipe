# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT

import secrets
import string


def get_rand_alphanum_str(length: int) -> str:
    """Return a cryptographically random uppercase alphanumeric string."""
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def get_rand_num_str(length: int) -> str:
    """Return a cryptographically random numeric string."""
    return "".join(secrets.choice(string.digits) for _ in range(length))
