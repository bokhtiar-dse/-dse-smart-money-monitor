"""Backward-compatible import path for Custom SMC Engine V2.

The Head-to-Head Lab imports custom_smc_engine_v2 directly. Older callers that
still import run_custom_engine are routed to V2 rather than the superseded
pre-V2 custom implementation.
"""
from custom_smc_engine_v2 import (
    run_custom_smc_engine_v2,
    score_zone_core,
    calculate_position_size,
)

run_custom_engine = run_custom_smc_engine_v2

__all__ = [
    "run_custom_engine",
    "run_custom_smc_engine_v2",
    "score_zone_core",
    "calculate_position_size",
]
