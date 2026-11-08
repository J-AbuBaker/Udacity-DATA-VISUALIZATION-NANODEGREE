# AI Chatbot Performance and User Satisfaction Analysis

**▶ [View the interactive Tableau dashboard](https://public.tableau.com/app/profile/.jameel.abu.baker./viz/Project1_17729986301360/AIChatbotPerformanceUserSatisfactionInsights)** · [PDF report](./AI_Chatbot_Interaction.pdf)


## Business Context
This project evaluates whether an AI chatbot can scale without degrading user experience, and where product teams should prioritize improvement.

Primary decision questions:
1. Does user satisfaction drop as interaction volume increases?
2. What response-length range is associated with stronger sentiment?
3. How strongly does operational efficiency influence satisfaction?

## Dataset Source
- Source: Kaggle `AI Chatbot Interaction Dataset` (simulated interactions)
- Coverage: 30,000 records across chatbot versions, languages, and query categories
- Key fields: `InteractionID`, `UserID`, `SessionDuration`, `SentimentScore`, `ResponseLength`, and efficiency indicators
- Scope note: findings are descriptive and correlational, not causal

## Tools Used
- Tableau Public (analysis, visualization, and dashboard design)
- Kaggle (dataset hosting/source)
- Udacity data storytelling framework (narrative structure)

## Analytical Approach
- Built three explanatory views aligned to explicit business questions.
- Aggregated performance by month, response-length bands, language, version, and query category.
- Combined KPI trends and diagnostic breakdowns in an interactive dashboard with global filters.

## Key Findings
1. Chatbot performance remained stable under higher usage; satisfaction stayed near `3.0-3.2/5` while monthly interactions stayed high.
2. Strongest sentiment outcomes clustered in the `20-60` word response range.
3. Efficiency and satisfaction moved together strongly; higher efficiency scores corresponded to materially higher average satisfaction.
4. `Technical Support` and `Product Inquiry` categories showed lower efficiency than `Feedback` and `General Query`.
5. English dominates current usage, while non-English segments show expansion potential.

## Business Recommendations
1. Standardize response guidance around the `20-60` word range where context allows.
2. Prioritize process and model improvements for `Technical Support` and `Product Inquiry`.
3. Invest in multilingual quality improvements to grow non-English satisfaction and adoption.
4. Track efficiency and satisfaction together as a core KPI pair.

## Deliverables
- Final report: [AI_Chatbot_Interaction.pdf](./AI_Chatbot_Interaction.pdf)
- Project documentation: `README.md`
- Tableau Public links: included in the report PDF

## Folder Contents
```text
AI_Chatbot_Performance_Analysis/
- AI_Chatbot_Interaction.pdf
- README.md
```