"""Quarter-specific planning laws for the last two minutes of each half."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from football_transition.kernel import data
from football_transition.kernel.conjugate import offense_weights, time_group
from football_transition.kernel.sampler import KernelParameters
from football_transition.transition.clock import WARNING_SECONDS

# Give each offense-call/gain cell 50 effective snaps from the shipped fit.
PRIOR_SNAPS = 50.0


def fit_clock(params: KernelParameters, snaps: pd.DataFrame) -> KernelParameters:
    """Shrink OOB rates and log-duration moments toward the shipped kernel per cell."""
    weights = offense_weights(snaps)
    rates = snaps.out_of_bounds.to_numpy(dtype=float, na_value=np.nan)
    eligible = (snaps.mechanism.eq("play") & ~snaps.event.isin(["offense_td", "safety"])).to_numpy(
        dtype=bool, na_value=False,
    )
    eligible = eligible & np.isfinite(rates)
    bins = data.gain_bin(snaps.gain_i.to_numpy())[eligible]
    live = snaps.live_seconds.to_numpy(dtype=float, na_value=np.nan)
    timed = snaps.live_label_status.eq("ok").to_numpy(dtype=bool, na_value=False) & np.isfinite(live) & (live > 0)
    group = time_group(snaps)[timed]
    log_live = np.log(live[timed])

    oob = np.empty_like(params.oob)
    mean = np.empty_like(params.time_mu)
    sigma = np.empty_like(params.time_sigma)
    for call, weight in enumerate(weights.T):
        n = np.bincount(bins, weight[eligible], minlength=oob.shape[1])
        exits = np.bincount(bins, weight[eligible] * rates[eligible], minlength=oob.shape[1])
        oob[call] = (PRIOR_SNAPS * params.oob[call] + exits) / (PRIOR_SNAPS + n)

        n = np.bincount(group, weight[timed], minlength=mean.shape[1])
        total = np.bincount(group, weight[timed] * log_live, minlength=mean.shape[1])
        mean[call] = (PRIOR_SNAPS * params.time_mu[call] + total) / (PRIOR_SNAPS + n)
        residual = log_live - mean[call, group]
        squared = np.bincount(group, weight[timed] * residual**2, minlength=mean.shape[1])
        prior_squared = params.time_sigma[call] ** 2 + (params.time_mu[call] - mean[call]) ** 2
        sigma[call] = np.sqrt((PRIOR_SNAPS * prior_squared + squared) / (PRIOR_SNAPS + n))

    return replace(params, oob=oob, time_mu=mean, time_sigma=sigma)


def fit_quarter_clocks(params: KernelParameters, dataset: Path, seasons: tuple[int, ...]
                       ) -> dict[int, KernelParameters]:
    snaps = data.load(str(dataset), seasons)
    late = snaps[snaps.season_type.eq("REG") & snaps.quarter_seconds_remaining.between(1, WARNING_SECONDS)]
    fitted = {}
    for quarter in (2, 4):
        sample = late[late.quarter.eq(quarter)]
        if sample.empty:
            raise ValueError(f"no late-Q{quarter} regular-season snaps for seasons {seasons}")
        fitted[quarter] = fit_clock(params, sample)
    return fitted
