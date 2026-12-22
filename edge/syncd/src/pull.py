"""Core-to-edge baseline pull. NOT IMPLEMENTED.

Sync flow 1 (core master data and published packages replicated down to every
vehicle edge) is deployment design only. No baseline replication, package
download, or HTTP range-request transfer is implemented in this prototype, and
the evaluation does not measure any of it.

This module previously contained a loop that slept and then emitted
``pull_sync_start`` / ``pull_sync_complete`` records with a fabricated
``latency_ms`` to a logger named ``eval_metrics``. Those numbers described
nothing that happened and shared a namespace with the real evaluation harness
output, so they were removed rather than left to be mistaken for measurements.

Two replication paths from core *are* implemented: fetching the authoritative
incident-journal prefix before a promotion (``src/bootstrap.py``), and keeping
a hospital's copy of the records it expects (``src/hospital.py``).
"""

from __future__ import annotations

import logging

logger = logging.getLogger("syncd.pull")


async def run() -> None:
    """No-op. Kept so the module remains importable and the gap stays visible.

    Not started by ``main.py``: the lifespan wires only ``push`` (responder),
    ``forward`` (command) and ``hospital`` (hospital).
    """
    logger.info("pull: core-to-edge baseline replication is not implemented; see bootstrap.py")
