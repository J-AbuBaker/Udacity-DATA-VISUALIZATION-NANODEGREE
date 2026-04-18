from __future__ import annotations

import numpy as np
import pandas as pd


def _indexed_series(series: pd.Series) -> pd.Series:
    valid = series.dropna()
    if valid.empty:
        return pd.Series(np.nan, index=series.index)
    base = float(valid.iloc[0])
    if base == 0:
        return pd.Series(np.nan, index=series.index)
    return series / base * 100


def run_trend_analysis(movies_filtered: pd.DataFrame) -> dict[str, pd.DataFrame]:
    yearly = (
        movies_filtered.dropna(subset=["release_year"])
        .groupby("release_year", as_index=False)
        .agg(
            movie_count=("movie_id", "nunique"),
            total_revenue=("revenue_clean", "sum"),
            avg_revenue=("revenue_clean", "mean"),
            median_roi=("roi", "median"),
            avg_weighted_rating=("weighted_rating", "mean"),
        )
        .sort_values("release_year")
        .reset_index(drop=True)
    )

    if not yearly.empty:
        yearly["movie_count_yoy_pct"] = yearly["movie_count"].pct_change() * 100
        yearly["revenue_yoy_pct"] = yearly["total_revenue"].pct_change() * 100
        yearly["rolling_3y_revenue"] = yearly["total_revenue"].rolling(window=3, min_periods=1).mean()
        yearly["rolling_3y_movies"] = yearly["movie_count"].rolling(window=3, min_periods=1).mean()
        yearly["rolling_5y_revenue_volatility_pct"] = yearly["revenue_yoy_pct"].rolling(window=5, min_periods=2).std()

    decade = (
        movies_filtered.dropna(subset=["release_decade"])
        .groupby("release_decade", as_index=False)
        .agg(
            movie_count=("movie_id", "nunique"),
            avg_revenue=("revenue_clean", "mean"),
            median_roi=("roi", "median"),
            median_weighted_rating=("weighted_rating", "median"),
        )
        .sort_values("release_decade")
        .reset_index(drop=True)
    )

    indexed_trend = pd.DataFrame()
    structural_breaks = pd.DataFrame(
        columns=[
            "release_year",
            "revenue_yoy_pct",
            "movie_count_yoy_pct",
            "break_signal",
        ]
    )
    volatility_regime = pd.DataFrame(
        columns=[
            "period",
            "revenue_growth_volatility_pct",
            "output_growth_volatility_pct",
            "revenue_vol_ci_low",
            "revenue_vol_ci_high",
            "output_vol_ci_low",
            "output_vol_ci_high",
            "period_years_n",
            "revenue_obs_n",
            "output_obs_n",
            "low_sample_flag",
            "stability_band",
        ]
    )

    if not yearly.empty:
        indexed_trend = yearly[["release_year", "movie_count", "total_revenue", "avg_weighted_rating"]].copy()
        indexed_trend["movie_count_index"] = _indexed_series(indexed_trend["movie_count"])
        indexed_trend["revenue_index"] = _indexed_series(indexed_trend["total_revenue"])
        indexed_trend["rating_index"] = _indexed_series(indexed_trend["avg_weighted_rating"])

        yoy = yearly.dropna(subset=["revenue_yoy_pct", "movie_count_yoy_pct"]).copy()
        if not yoy.empty:
            revenue_cutoff = float(yoy["revenue_yoy_pct"].abs().quantile(0.90))
            output_cutoff = float(yoy["movie_count_yoy_pct"].abs().quantile(0.90))
            structural_breaks = yoy[
                (yoy["revenue_yoy_pct"].abs() >= revenue_cutoff)
                | (yoy["movie_count_yoy_pct"].abs() >= output_cutoff)
            ][["release_year", "revenue_yoy_pct", "movie_count_yoy_pct"]].copy()
            structural_breaks["break_signal"] = structural_breaks.apply(
                lambda r: "Revenue shock"
                if abs(r["revenue_yoy_pct"]) >= abs(r["movie_count_yoy_pct"])
                else "Output shock",
                axis=1,
            )
            structural_breaks = structural_breaks.sort_values("release_year").reset_index(drop=True)

            period_order = ["Pre-1960", "1960-1979", "1980-1999", "2000-2009", "2010+"]
            yearly["period"] = pd.cut(
                yearly["release_year"],
                bins=[-np.inf, 1959, 1979, 1999, 2009, np.inf],
                labels=period_order,
            )
            yearly["period"] = pd.Categorical(yearly["period"], categories=period_order, ordered=True)

            volatility_regime = (
                yearly.dropna(subset=["period"])
                .groupby("period", as_index=False, observed=True)
                .agg(
                    revenue_growth_volatility_pct=("revenue_yoy_pct", "std"),
                    output_growth_volatility_pct=("movie_count_yoy_pct", "std"),
                    period_years_n=("release_year", "nunique"),
                    revenue_obs_n=("revenue_yoy_pct", lambda s: int(s.notna().sum())),
                    output_obs_n=("movie_count_yoy_pct", lambda s: int(s.notna().sum())),
                )
                .sort_values("period")
                .reset_index(drop=True)
            )

            def _std_ci_bounds(std_val: float, n_obs: int) -> tuple[float, float]:
                if pd.isna(std_val) or n_obs < 3:
                    return (np.nan, np.nan)
                se = float(std_val) / float(np.sqrt(2.0 * (n_obs - 1)))
                margin = 1.96 * se
                return (max(0.0, float(std_val) - margin), float(std_val) + margin)

            rev_ci = volatility_regime.apply(
                lambda r: _std_ci_bounds(r["revenue_growth_volatility_pct"], int(r["revenue_obs_n"])),
                axis=1,
            )
            out_ci = volatility_regime.apply(
                lambda r: _std_ci_bounds(r["output_growth_volatility_pct"], int(r["output_obs_n"])),
                axis=1,
            )
            volatility_regime["revenue_vol_ci_low"] = [c[0] for c in rev_ci]
            volatility_regime["revenue_vol_ci_high"] = [c[1] for c in rev_ci]
            volatility_regime["output_vol_ci_low"] = [c[0] for c in out_ci]
            volatility_regime["output_vol_ci_high"] = [c[1] for c in out_ci]

            volatility_anchor = volatility_regime["revenue_growth_volatility_pct"].where(
                volatility_regime["revenue_growth_volatility_pct"].notna(),
                volatility_regime["output_growth_volatility_pct"],
            )
            volatility_regime["stability_band"] = volatility_anchor.map(
                lambda x: "Stable" if pd.notna(x) and x < 20 else "Moderate" if pd.notna(x) and x < 40 else "Volatile"
            )
            volatility_regime["low_sample_flag"] = (
                (volatility_regime["revenue_obs_n"] < 10) | (volatility_regime["output_obs_n"] < 10)
            )

    return {
        "yearly_trend": yearly,
        "decade_trend": decade,
        "indexed_trend": indexed_trend,
        "structural_breaks": structural_breaks,
        "volatility_regime": volatility_regime,
    }
