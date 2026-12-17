# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


from sbpipe.simul.pl_simul import PLSimul


class Python(PLSimul):
    """Python model simulator helper."""

    def __init__(self) -> None:
        super().__init__(
            "python3",
            "Python not found! Please check that Python 3.14+ is installed.",
            "",
        )
