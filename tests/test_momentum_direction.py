"""
tests/test_momentum_direction.py
================================
ПРОЦЕСМ4: стрелката (direction) при момент-скоринга се смята на същия базис,
на който е нормата (med, scale), тоест на момента (изгладената промяна), не на
нивото. Образец: us-macro-dashboard/core/scorer.py
(`_health_direction(score_basis, val, med, scale, polarity)`).

Сценарий: нивото още расте през последните 3 месеца (стрелката по ниво = up),
но ръстът се забавя рязко, тоест моментът пада (стрелката по момент = down).
Тестът проверява посоката, не оценката.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.scorer import score_series
from core.primitives import momentum_signal


def _monthly(values, end="2026-04-01"):
    idx = pd.date_range(end=end, periods=len(values), freq="MS")
    return pd.Series(values, index=idx)


def _decelerating_rise():
    rng = np.random.RandomState(7)
    base = np.cumsum(rng.randn(150) * 0.4) + rng.randn(150) * 0.4
    # рязко ускорение, после ръстът затихва, но нивото продължава нагоре
    steps = np.concatenate([np.full(6, 3.0), np.full(4, 0.2)])
    tail = base[-1] + np.cumsum(steps)
    return _monthly(100.0 + np.concatenate([base, tail]))


def test_momentum_direction_follows_momentum_not_level():
    s = _decelerating_rise()
    # предпоставката: нивото расте за 3 мес., моментът пада за 3 мес.
    assert s.iloc[-1] > s.iloc[-4]
    mom = momentum_signal(s)
    assert mom.iloc[-1] < mom.iloc[-4]

    sd = score_series(s, transform="level", polarity=+1, scoring_mode="momentum")
    assert sd["scoring_mode"] == "momentum"
    assert sd["direction"] == "down", sd["direction"]


def test_level_mode_direction_unchanged():
    """В ниво-режима базисът е самото ниво: същата серия дава up."""
    s = _decelerating_rise()
    sd = score_series(s, transform="level", polarity=+1, scoring_mode="level")
    assert sd["direction"] == "up", sd["direction"]
