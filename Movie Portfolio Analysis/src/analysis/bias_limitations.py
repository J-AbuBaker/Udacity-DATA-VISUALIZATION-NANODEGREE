from __future__ import annotations

import pandas as pd


def run_bias_and_limitations(
    movies_all: pd.DataFrame,
    movies_filtered: pd.DataFrame,
    population_gap_df: pd.DataFrame,
    processing_shift_df: pd.DataFrame,
    representation_imbalance_df: pd.DataFrame | None = None,
    credibility_risk_df: pd.DataFrame | None = None,
) -> dict[str, pd.DataFrame | str]:
    population_profile = pd.DataFrame(
        [
            {
                "profile": "Expected population",
                "description": "Global feature-film catalog with broad release states, complete financial and audience coverage.",
                "size": "Unknown (population)",
            },
            {
                "profile": "Observed raw sample",
                "description": "Rows present in source metadata tables before governance filters.",
                "size": int(len(movies_all)),
            },
            {
                "profile": "Filtered analytical sample",
                "description": "Released movies meeting completeness and minimum-vote thresholds.",
                "size": int(len(movies_filtered)),
            },
        ]
    )

    collection_bias = population_gap_df.copy()
    collection_bias.insert(0, "bias_stage", "collection")
    collection_bias["risk_if_unaddressed"] = collection_bias["gap_pct_points"].map(
        lambda x: "High" if x <= -20 else "Medium" if x < -10 else "Low"
    )
    collection_bias["why_it_matters"] = collection_bias["metric"].map(
        lambda m: (
            "Released-state skew can overstate realized revenue potential."
            if "Released" in m
            else "Incomplete financial fields can bias ROI conclusions toward better-documented titles."
            if "Financial" in m
            else "Sparse audience fields reduce confidence in sentiment-based prioritization."
            if "Audience" in m
            else "Missing runtime weakens comparability across production types."
        )
    )

    processing_bias = processing_shift_df.copy()
    processing_bias.insert(0, "bias_stage", "processing")
    processing_bias["risk_if_unaddressed"] = processing_bias["shift_pct"].abs().map(
        lambda x: "High" if x >= 25 else "Medium" if x >= 10 else "Low"
    )
    processing_bias["why_it_matters"] = processing_bias["metric"].map(
        lambda m: "Filter rules materially alter representativeness of the analytic subset."
        if m == "Portfolio Size"
        else "Shift in this metric changes baseline comparability between raw and modeled data."
    )

    representation_bias = pd.DataFrame(
        columns=["dimension", "category", "raw_pct", "filtered_pct", "gap_pct_points", "representation_flag", "risk_if_unaddressed"]
    )
    if representation_imbalance_df is not None and not representation_imbalance_df.empty:
        representation_bias = representation_imbalance_df.copy()
        representation_bias["risk_if_unaddressed"] = representation_bias["abs_gap_pct_points"].map(
            lambda x: "High" if x >= 15 else "Medium" if x >= 8 else "Low"
        )
        representation_bias = representation_bias[
            [
                "dimension",
                "category",
                "raw_pct",
                "filtered_pct",
                "gap_pct_points",
                "representation_flag",
                "risk_if_unaddressed",
            ]
        ]

    insight_bias = pd.DataFrame(
        [
            {
                "bias_stage": "insight",
                "bias_name": "Correlation interpreted as causation",
                "evidence": "Budget, ratings, and revenue are associated but observational data cannot isolate treatment effects.",
                "risk_if_unaddressed": "High",
                "mitigation": "Frame relationships as hypotheses and validate with controlled experiments or quasi-experimental designs.",
            },
            {
                "bias_stage": "insight",
                "bias_name": "Survivorship in high-revenue titles",
                "evidence": "Heavy-tailed revenue distribution amplifies blockbuster influence on means.",
                "risk_if_unaddressed": "Medium",
                "mitigation": "Use median and percentile KPIs in decision rules, not only averages.",
            },
            {
                "bias_stage": "insight",
                "bias_name": "Metadata quality heterogeneity",
                "evidence": "Low-completeness records are less likely to pass filters, narrowing sample breadth.",
                "risk_if_unaddressed": "Medium",
                "mitigation": "Publish confidence bands and maintain a parallel exploratory view of excluded records.",
            },
        ]
    )

    credibility_flags = pd.DataFrame(columns=["priority_rank", "risk_name", "severity", "business_impact", "recommended_action"])
    if credibility_risk_df is not None and not credibility_risk_df.empty:
        credibility_flags = credibility_risk_df.copy()

    narrative = (
        "Collection bias appears in coverage gaps versus the expected movie population, especially around financial and audience completeness. "
        "Processing bias is material because governance filters increase data reliability but reduce representativeness. "
        "Representation imbalance shows that some segments become over-weighted in the final analytical sample. "
        "Insight bias risk remains if descriptive associations are over-interpreted as causal evidence. "
        "Recommendations in this project are therefore confidence-weighted and should be validated with prospective tests."
    )

    return {
        "population_profile": population_profile,
        "collection_bias": collection_bias,
        "processing_bias": processing_bias,
        "representation_bias": representation_bias,
        "credibility_flags": credibility_flags,
        "insight_bias": insight_bias,
        "narrative": narrative,
    }
