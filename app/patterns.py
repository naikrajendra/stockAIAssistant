from __future__ import annotations

import numpy as np
import pandas as pd


def detect_chart_pattern(data: pd.DataFrame):
    if data is None or data.empty or len(data) < 20:
        return "None", 0.0

    close = data["close"].astype(float).tail(60).to_numpy()

    # Head and Shoulders heuristic
    if len(close) >= 20:
        left = close[-40:-25]
        head = close[-25:-15]
        right = close[-15:-5]

        if len(left) > 0 and len(head) > 0 and len(right) > 0:
            left_peak = float(np.max(left))
            head_peak = float(np.max(head))
            right_peak = float(np.max(right))
            left_trough = float(np.min(left))
            right_trough = float(np.min(right))
            neckline = float(np.mean([left_trough, right_trough]))

            if head_peak > left_peak and head_peak > right_peak and neckline < head_peak:
                return "Head and Shoulders", 0.72

    # Wedge detection using contraction and slope
    recent = data["close"].astype(float).tail(20)
    if len(recent) >= 10:
        start = recent.iloc[0]
        end = recent.iloc[-1]
        slope = (end - start) / max(1, len(recent) - 1)
        highs = data["high"].tail(20).astype(float)
        lows = data["low"].tail(20).astype(float)

        high_slope = (highs.iloc[-1] - highs.iloc[0]) / max(1, len(highs) - 1)
        low_slope = (lows.iloc[-1] - lows.iloc[0]) / max(1, len(lows) - 1)

        if slope > 0 and high_slope > 0 and low_slope > 0 and abs(high_slope) > abs(low_slope):
            return "Rising Wedge", 0.68
        if slope < 0 and high_slope < 0 and low_slope < 0 and abs(high_slope) > abs(low_slope):
            return "Falling Wedge", 0.68

    return "None", 0.0
