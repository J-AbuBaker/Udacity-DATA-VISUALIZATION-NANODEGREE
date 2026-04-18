from __future__ import annotations

import numpy as np
import pandas as pd


def _concentration_table(df: pd.DataFrame, group_col: str, value_col: str, label: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    grouped = (
        df.groupby(group_col, as_index=False)
        .agg(total_value=(value_col, "sum"), movie_count=("movie_id", "nunique"))
        .sort_values("total_value", ascending=False)
        .reset_index(drop=True)
    )
    if grouped.empty:
        summary = pd.DataFrame(
            [
                {
                    "dimension": label,
                    "groups": 0,
                    "hhi": np.nan,
                    "top_1_share_pct": np.nan,
                    "top_5_share_pct": np.nan,
                }
            ]
        )
        detail = pd.DataFrame(columns=["dimension", "group_name", "total_value", "movie_count", "share_pct", "share_fraction"])
        return summary, detail

    total = grouped["total_value"].sum()
    grouped["share_pct"] = grouped["total_value"] / total * 100
    grouped["share_fraction"] = grouped["total_value"] / total
    hhi = float((grouped["share_fraction"] ** 2).sum() * 10000)
    top_1 = float(grouped["share_pct"].head(1).sum())
    top_5 = float(grouped["share_pct"].head(5).sum())

    summary = pd.DataFrame(
        [
            {
                "dimension": label,
                "groups": int(grouped[group_col].nunique()),
                "hhi": round(hhi, 2),
                "top_1_share_pct": round(top_1, 2),
                "top_5_share_pct": round(top_5, 2),
            }
        ]
    )
    detailed = grouped.rename(columns={group_col: "group_name"})
    detailed.insert(0, "dimension", label)
    return summary, detailed


def run_advanced_insights(
    genre_expanded: pd.DataFrame,
    company_expanded: pd.DataFrame,
    country_expanded: pd.DataFrame,
    movies_filtered: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    genre_summary, genre_concentration = _concentration_table(genre_expanded, "genre", "revenue_clean", "genre")
    company_summary, company_concentration = _concentration_table(company_expanded, "name", "revenue_clean", "company")
    country_summary, country_concentration = _concentration_table(country_expanded, "name", "revenue_clean", "country")

    concentration_summary = pd.concat([genre_summary, company_summary, country_summary], ignore_index=True)
    if not concentration_summary.empty:
        concentration_summary["concentration_band"] = concentration_summary["hhi"].map(
            lambda x: "Highly Concentrated" if pd.notna(x) and x >= 2500 else "Moderately Concentrated" if pd.notna(x) and x >= 1500 else "Diversified"
        )

    decile_df = movies_filtered[["movie_id", "budget_clean", "revenue_clean", "roi", "weighted_rating", "audience_confidence"]].dropna(
        subset=["budget_clean", "revenue_clean", "roi"]
    )
    if decile_df.empty:
        budget_decile_efficiency = pd.DataFrame()
    else:
        decile_df = decile_df.copy()
        decile_df["budget_decile"] = pd.qcut(
            decile_df["budget_clean"],
            q=10,
            labels=[f"D{i}" for i in range(1, 11)],
            duplicates="drop",
        )
        budget_decile_efficiency = (
            decile_df.groupby("budget_decile", observed=True, as_index=False)
            .agg(
                movie_count=("movie_id", "nunique"),
                median_budget=("budget_clean", "median"),
                median_revenue=("revenue_clean", "median"),
                median_roi=("roi", "median"),
                profitable_share_pct=("roi", lambda s: float((s > 0).mean() * 100)),
                avg_weighted_rating=("weighted_rating", "mean"),
                avg_audience_confidence=("audience_confidence", "mean"),
            )
            .reset_index(drop=True)
        )
        budget_decile_efficiency["decile_rank"] = range(1, len(budget_decile_efficiency) + 1)

    hidden_segment = movies_filtered[
        (movies_filtered["budget_band"].isin(["Low", "Mid"]))
        & (movies_filtered["audience_confidence"] >= movies_filtered["audience_confidence"].quantile(0.75))
    ].copy()

    hidden_insight = pd.DataFrame(
        [
            {
                "segment": "Low/Mid budget with top-quartile audience confidence",
                "movie_count": int(hidden_segment["movie_id"].nunique()),
                "median_roi": float(hidden_segment["roi"].median(skipna=True)) if not hidden_segment.empty else np.nan,
                "median_revenue": float(hidden_segment["revenue_clean"].median(skipna=True)) if not hidden_segment.empty else np.nan,
                "median_weighted_rating": float(hidden_segment["weighted_rating"].median(skipna=True)) if not hidden_segment.empty else np.nan,
            }
        ]
    )

    anomaly_table = pd.DataFrame(
        columns=[
            "anomaly_type",
            "anomaly_short",
            "orientation",
            "movie_count",
            "share_pct",
            "total_revenue",
            "total_profit",
            "total_budget",
            "profitable_share_pct",
            "impact_pct",
            "exposure_pct",
            "expected_value_score",
            "low_sample_flag",
            "interpretation",
        ]
    )
    if not movies_filtered.empty:
        anomalies = []
        high_budget_low_return = movies_filtered[
            (movies_filtered["budget_clean"] >= movies_filtered["budget_clean"].quantile(0.90))
            & (movies_filtered["roi"] <= movies_filtered["roi"].quantile(0.10))
        ]
        low_budget_high_return = movies_filtered[
            (movies_filtered["budget_clean"] <= movies_filtered["budget_clean"].quantile(0.25))
            & (movies_filtered["roi"] >= movies_filtered["roi"].quantile(0.90))
        ]
        low_confidence_high_revenue = movies_filtered[
            (movies_filtered["audience_confidence"] <= movies_filtered["audience_confidence"].quantile(0.25))
            & (movies_filtered["revenue_clean"] >= movies_filtered["revenue_clean"].quantile(0.90))
        ]
        total_movies = float(movies_filtered["movie_id"].nunique())
        revenue_base = float(pd.to_numeric(movies_filtered["revenue_clean"], errors="coerce").clip(lower=0).sum())
        budget_base = float(pd.to_numeric(movies_filtered["budget_clean"], errors="coerce").clip(lower=0).sum())
        profit_series = pd.to_numeric(movies_filtered["profit"], errors="coerce")
        pos_profit_base = float(profit_series.clip(lower=0).sum())

        def _segment_metrics(seg_df: pd.DataFrame) -> dict[str, float]:
            revenue = float(pd.to_numeric(seg_df["revenue_clean"], errors="coerce").clip(lower=0).sum())
            budget = float(pd.to_numeric(seg_df["budget_clean"], errors="coerce").clip(lower=0).sum())
            profit = float(pd.to_numeric(seg_df["profit"], errors="coerce").sum())
            profitable_share = float((pd.to_numeric(seg_df["roi"], errors="coerce") > 0).mean() * 100) if len(seg_df) else 0.0
            return {
                "revenue": revenue,
                "budget": budget,
                "profit": profit,
                "profitable_share": profitable_share,
            }

        hb_metrics = _segment_metrics(high_budget_low_return)
        lb_metrics = _segment_metrics(low_budget_high_return)
        lc_metrics = _segment_metrics(low_confidence_high_revenue)

        # Signed impact for prioritization map:
        # positive = opportunity contribution, negative = risk exposure.
        hb_impact_pct = -(hb_metrics["budget"] / budget_base * 100.0) if budget_base > 0 else 0.0
        hb_exposure_pct = (hb_metrics["budget"] / budget_base * 100.0) if budget_base > 0 else 0.0
        lb_impact_pct = (max(lb_metrics["profit"], 0.0) / pos_profit_base * 100.0) if pos_profit_base > 0 else 0.0
        lb_exposure_pct = (lb_metrics["revenue"] / revenue_base * 100.0) if revenue_base > 0 else 0.0
        lc_impact_pct = -(lc_metrics["revenue"] / revenue_base * 100.0) if revenue_base > 0 else 0.0
        lc_exposure_pct = (lc_metrics["revenue"] / revenue_base * 100.0) if revenue_base > 0 else 0.0

        anomalies.append(
            {
                "anomaly_type": "High budget, low return tail",
                "anomaly_short": "High Budget / Low Return",
                "orientation": "Risk",
                "movie_count": int(high_budget_low_return["movie_id"].nunique()),
                "share_pct": 0.0 if total_movies == 0 else float(high_budget_low_return["movie_id"].nunique() / total_movies * 100),
                "total_revenue": hb_metrics["revenue"],
                "total_profit": hb_metrics["profit"],
                "total_budget": hb_metrics["budget"],
                "profitable_share_pct": hb_metrics["profitable_share"],
                "impact_pct": hb_impact_pct,
                "exposure_pct": hb_exposure_pct,
                "expected_value_score": hb_impact_pct * (0.0 if total_movies == 0 else float(high_budget_low_return["movie_id"].nunique() / total_movies)),
                "low_sample_flag": int(high_budget_low_return["movie_id"].nunique()) < 30,
                "interpretation": "Large-capital projects can still underperform materially.",
            }
        )
        anomalies.append(
            {
                "anomaly_type": "Low budget, high return outliers",
                "anomaly_short": "Low Budget / High Return",
                "orientation": "Opportunity",
                "movie_count": int(low_budget_high_return["movie_id"].nunique()),
                "share_pct": 0.0 if total_movies == 0 else float(low_budget_high_return["movie_id"].nunique() / total_movies * 100),
                "total_revenue": lb_metrics["revenue"],
                "total_profit": lb_metrics["profit"],
                "total_budget": lb_metrics["budget"],
                "profitable_share_pct": lb_metrics["profitable_share"],
                "impact_pct": lb_impact_pct,
                "exposure_pct": lb_exposure_pct,
                "expected_value_score": lb_impact_pct * (0.0 if total_movies == 0 else float(low_budget_high_return["movie_id"].nunique() / total_movies)),
                "low_sample_flag": int(low_budget_high_return["movie_id"].nunique()) < 30,
                "interpretation": "Small-budget bets can create outsized return pockets.",
            }
        )
        anomalies.append(
            {
                "anomaly_type": "Low confidence, high revenue cases",
                "anomaly_short": "Low Confidence / High Revenue",
                "orientation": "Investigate",
                "movie_count": int(low_confidence_high_revenue["movie_id"].nunique()),
                "share_pct": 0.0 if total_movies == 0 else float(low_confidence_high_revenue["movie_id"].nunique() / total_movies * 100),
                "total_revenue": lc_metrics["revenue"],
                "total_profit": lc_metrics["profit"],
                "total_budget": lc_metrics["budget"],
                "profitable_share_pct": lc_metrics["profitable_share"],
                "impact_pct": lc_impact_pct,
                "exposure_pct": lc_exposure_pct,
                "expected_value_score": lc_impact_pct * (0.0 if total_movies == 0 else float(low_confidence_high_revenue["movie_id"].nunique() / total_movies)),
                "low_sample_flag": int(low_confidence_high_revenue["movie_id"].nunique()) < 30,
                "interpretation": "Revenue spikes can occur despite weak audience certainty signals.",
            }
        )
        anomaly_table = pd.DataFrame(anomalies).sort_values("expected_value_score", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)

    return {
        "concentration_summary": concentration_summary,
        "genre_concentration_detail": genre_concentration,
        "company_concentration_detail": company_concentration,
        "country_concentration_detail": country_concentration,
        "budget_decile_efficiency": budget_decile_efficiency,
        "hidden_segment_insight": hidden_insight,
        "structural_anomaly_profile": anomaly_table,
    }
