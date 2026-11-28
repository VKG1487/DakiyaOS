"""
Dynamic Programming Knapsack & Box Filling Module
Phase 2: Package Prioritization and Box Filling
Implements 0/1 Knapsack DP with full DP matrix, backtracking reconstruction,
volume validation, and comparison with Greedy Fractional Knapsack.
"""

import math
import time
from typing import List, Dict, Any, Optional
from core.models import Parcel


def _parcel_objective_value(parcel: Parcel, value_mode: str) -> float:
    """Returns the objective metric used for knapsack packing."""
    return parcel.value if value_mode == "monetary" else parcel.composite_score


def _resolve_scale_factor(
    parcels: List[Parcel],
    weight_capacity: float,
    requested_scale: Optional[float]
) -> float:
    """Selects DP weight discretization granularity (0.1 kg when fractional weights exist)."""
    if requested_scale is not None:
        return max(1.0, float(requested_scale))
    has_fractional = (abs(weight_capacity - round(weight_capacity)) > 1e-6) or any(
        abs(p.weight - round(p.weight)) > 1e-6 for p in parcels
    )
    if has_fractional and weight_capacity * 10.0 <= 2500.0:
        return 10.0
    if has_fractional and weight_capacity * 2.0 <= 2500.0:
        return 2.0
    return 1.0


class KnapsackResult:
    """Encapsulates the output of the 0/1 Knapsack DP algorithm."""
    def __init__(
        self,
        selected_parcels: List[Parcel],
        unselected_parcels: List[Parcel],
        total_weight: float,
        total_volume: float,
        total_value: float,
        weight_capacity: float,
        volume_capacity: float,
        dp_table: List[List[float]],
        weight_labels: List[int],
        item_labels: List[str],
        execution_time_ms: float,
        scale_factor: float
    ):
        self.selected_parcels = selected_parcels
        self.unselected_parcels = unselected_parcels
        self.total_weight = round(total_weight, 2)
        self.total_volume = round(total_volume, 2)
        self.total_value = round(total_value, 2)
        self.weight_capacity = weight_capacity
        self.volume_capacity = volume_capacity
        self.dp_table = dp_table
        self.weight_labels = weight_labels
        self.item_labels = item_labels
        self.execution_time_ms = round(execution_time_ms, 4)
        self.scale_factor = scale_factor

    @property
    def weight_utilization_pct(self) -> float:
        if self.weight_capacity <= 0:
            return 0.0
        return round((self.total_weight / self.weight_capacity) * 100.0, 1)

    @property
    def volume_utilization_pct(self) -> float:
        if self.volume_capacity <= 0:
            return 0.0
        return round((self.total_volume / self.volume_capacity) * 100.0, 1)

    def get_dp_dataframe(self, max_cols: int = 25):
        """
        Converts the DP matrix into a clean, human-readable pandas DataFrame.
        Caps columns if weight table is very wide for clear UI rendering.
        """
        import pandas as pd

        cols = [f"{w / self.scale_factor:.1f}kg" for w in self.weight_labels]
        df = pd.DataFrame(self.dp_table, index=self.item_labels, columns=cols)
        if len(cols) > max_cols:
            # Sample columns evenly plus the last column
            step = max(1, len(cols) // max_cols)
            selected_col_indices = list(range(0, len(cols), step))
            if (len(cols) - 1) not in selected_col_indices:
                selected_col_indices.append(len(cols) - 1)
            df = df.iloc[:, selected_col_indices]
        return df


def solve_01_knapsack_dp(
    parcels: List[Parcel],
    weight_capacity: float,
    volume_capacity: Optional[float] = None,
    value_mode: str = "composite",
    scale_factor: Optional[float] = None
) -> KnapsackResult:
    """
    Solves the 0/1 Knapsack problem using Dynamic Programming.

    Parameters:
    - parcels: List of candidate parcels (already prioritized)
    - weight_capacity: Maximum truck payload in kg
    - volume_capacity: Maximum truck volume in liters (optional secondary constraint)
    - value_mode: "composite" (uses composite priority score) or "monetary" (uses raw parcel value)
    - scale_factor: Discretization multiplier; auto-selects 10.0 (0.1 kg precision) when None
    """
    t0 = time.perf_counter()
    effective_scale = _resolve_scale_factor(parcels, weight_capacity, scale_factor)

    if (
        not parcels
        or weight_capacity <= 0
        or (volume_capacity is not None and volume_capacity <= 0)
    ):
        elapsed_ms = (time.perf_counter() - t0) * 1000
        return KnapsackResult(
            selected_parcels=[],
            unselected_parcels=list(parcels),
            total_weight=0.0,
            total_volume=0.0,
            total_value=0.0,
            weight_capacity=max(0.0, weight_capacity),
            volume_capacity=max(0.0, volume_capacity or 0.0),
            dp_table=[[0.0]],
            weight_labels=[0],
            item_labels=["Base (0 items)"],
            execution_time_ms=elapsed_ms,
            scale_factor=effective_scale,
        )

    scaled_capacity = int(math.floor(round(weight_capacity * effective_scale, 4)))
    if scaled_capacity <= 0:
        elapsed_ms = (time.perf_counter() - t0) * 1000
        return KnapsackResult(
            selected_parcels=[],
            unselected_parcels=list(parcels),
            total_weight=0.0,
            total_volume=0.0,
            total_value=0.0,
            weight_capacity=weight_capacity,
            volume_capacity=volume_capacity or 0.0,
            dp_table=[[0.0]],
            weight_labels=[0],
            item_labels=["Base (0 items)"],
            execution_time_ms=elapsed_ms,
            scale_factor=effective_scale,
        )

    n = len(parcels)
    weights = [max(1, int(math.ceil(round(p.weight * effective_scale, 4)))) for p in parcels]
    values = [round(_parcel_objective_value(p, value_mode), 2) for p in parcels]

    # Initialize DP table: (n + 1) rows x (scaled_capacity + 1) columns
    dp = [[0.0 for _ in range(scaled_capacity + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        w_i = weights[i - 1]
        v_i = values[i - 1]
        prev_row = dp[i - 1]
        curr_row = dp[i]
        for w in range(scaled_capacity + 1):
            if w < w_i:
                curr_row[w] = prev_row[w]
            else:
                without_item = prev_row[w]
                with_item = prev_row[w - w_i] + v_i
                curr_row[w] = round(max(without_item, with_item), 2)

    # Backtracking to reconstruct optimal subset (tolerant to float rounding)
    selected_indices = []
    curr_w = scaled_capacity
    for i in range(n, 0, -1):
        w_i = weights[i - 1]
        if curr_w >= w_i and abs(dp[i][curr_w] - dp[i - 1][curr_w]) > 1e-6:
            selected_indices.append(i - 1)
            curr_w -= w_i

    selected_indices.reverse()
    selected_set = set(selected_indices)

    selected_parcels = [parcels[idx] for idx in selected_indices]
    unselected_parcels = [parcels[idx] for idx in range(n) if idx not in selected_set]

    # Strictly enforce continuous weight constraint (with 1e-9 float epsilon)
    tot_weight = sum(p.weight for p in selected_parcels)
    if tot_weight > weight_capacity + 1e-9:
        selected_parcels.sort(key=lambda p: _parcel_objective_value(p, value_mode) / max(p.weight, 0.1))
        while tot_weight > weight_capacity + 1e-9 and selected_parcels:
            dropped = selected_parcels.pop(0)
            unselected_parcels.append(dropped)
            tot_weight -= dropped.weight

    # Strictly enforce volume constraint while respecting active value_mode
    if volume_capacity is not None and volume_capacity > 0:
        vol_total = sum(p.volume for p in selected_parcels)
        if vol_total > volume_capacity + 1e-9:
            selected_parcels.sort(key=lambda p: _parcel_objective_value(p, value_mode) / max(p.volume, 0.1))
            while vol_total > volume_capacity + 1e-9 and selected_parcels:
                dropped = selected_parcels.pop(0)
                unselected_parcels.append(dropped)
                vol_total -= dropped.volume

    tot_weight = sum(p.weight for p in selected_parcels)
    tot_vol = sum(p.volume for p in selected_parcels)
    tot_val = sum(_parcel_objective_value(p, value_mode) for p in selected_parcels)

    elapsed_ms = (time.perf_counter() - t0) * 1000

    item_labels = ["Base (0 items)"] + [f"{p.id} ({p.weight}kg)" for p in parcels]
    weight_labels = list(range(scaled_capacity + 1))

    return KnapsackResult(
        selected_parcels=selected_parcels,
        unselected_parcels=unselected_parcels,
        total_weight=tot_weight,
        total_volume=tot_vol,
        total_value=tot_val,
        weight_capacity=weight_capacity,
        volume_capacity=volume_capacity or 0.0,
        dp_table=dp,
        weight_labels=weight_labels,
        item_labels=item_labels,
        execution_time_ms=elapsed_ms,
        scale_factor=effective_scale
    )


def solve_fractional_knapsack_greedy(
    parcels: List[Parcel],
    weight_capacity: float,
    value_mode: str = "composite"
) -> Dict[str, Any]:
    """
    Greedy Fractional Knapsack baseline algorithm for theoretical comparison.
    Sorts parcels by value/weight density and takes full or fractional parcels.
    Provides upper bound proof for DP comparison.
    """
    t0 = time.perf_counter()
    if weight_capacity <= 0 or not parcels:
        elapsed_ms = (time.perf_counter() - t0) * 1000
        return {
            "fractions": {p.id: 0.0 for p in parcels},
            "upper_bound_value": 0.0,
            "execution_time_ms": round(elapsed_ms, 4)
        }

    sorted_items = sorted(
        parcels,
        key=lambda p: _parcel_objective_value(p, value_mode) / max(p.weight, 0.1),
        reverse=True
    )

    remaining_cap = weight_capacity
    total_val = 0.0
    fractions = {}

    for p in sorted_items:
        p_val = _parcel_objective_value(p, value_mode)
        if remaining_cap <= 1e-9:
            fractions[p.id] = 0.0
        elif p.weight <= remaining_cap + 1e-9:
            fractions[p.id] = 1.0
            total_val += p_val
            remaining_cap = max(0.0, remaining_cap - p.weight)
        else:
            frac = remaining_cap / max(p.weight, 1e-6)
            fractions[p.id] = round(frac, 3)
            total_val += p_val * frac
            remaining_cap = 0.0

    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {
        "fractions": fractions,
        "upper_bound_value": round(total_val, 2),
        "execution_time_ms": round(elapsed_ms, 4)
    }

