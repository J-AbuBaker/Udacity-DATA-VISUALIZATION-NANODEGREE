# Strategic Business Performance Dashboard (FY2018)

**▶ [View the interactive Tableau dashboard](https://public.tableau.com/app/profile/.jameel.abu.baker./viz/SuperstoreDashboared/GlobalSuperstore2018StrategicPerformanceOverview)** · [PDF report](./Strategic_Business_Performance_2018.pdf)


## Business Context
Executive leadership needed a single view of growth quality, not only growth magnitude, for FY2018 performance management.

Primary decision questions:
1. What are FY2018 headline KPIs and YoY results versus 2017?
2. Which customer segments, categories, and sub-categories are creating or eroding value?
3. Where does volume growth diverge from profitability?

## Dataset Source
- Source: Global Superstore Unified ERP dataset
- Fiscal scope: FY2018 with YoY comparison to FY2017
- Dimensions: customer segment, category, sub-category, and month
- Measures: sales, profit, profit ratio, and units sold

## Tools Used
- Tableau Public (dashboard development and interaction design)
- KPI modeling with YoY and profit-ratio calculations
- Udacity data storytelling and dashboard design practices

## Key Findings
1. Revenue reached `$733,284` with `20.4%` YoY growth.
2. Units sold increased `26.8%`, confirming strong top-line scaling.
3. Global profit ratio declined to `12.74%` (`-0.7%` YoY), indicating margin dilution.
4. `Home Office` showed the strongest segment momentum with `51.5%` YoY sales growth.
5. `Tables` remained a recurring underperformer, while `Copiers` acted as a high-margin anchor with more than `$21,000` in profit.

## KPI Framework
- Revenue: total sales for FY2018.
- Profit: total net earnings after costs.
- Profit Ratio: percentage of revenue retained as profit.
- Units Sold: volume measure used to assess scaling behavior.
- YoY Growth: normalized comparison of 2018 versus 2017.

Reference formulas used in the project:
```text
YoY Growth = (Sales2018 - Sales2017) / Sales2017
Profit Ratio = (Total Profit / Total Sales) * 100
```

## Dashboard Architecture
The dashboard follows a deliberate executive reading order (`top-to-bottom`, `left-to-right`) so stakeholders can move from summary to diagnosis without friction.

Core functional zones:
- Global header for fiscal context and dashboard identity.
- Interactive control zone with a dynamic metric selector (`Sales`, `Profit`, `Units Sold`).
- KPI summary rail with high-priority BANs (Big Angry Numbers).
- Segment growth view for YoY momentum by customer segment.
- Comparative matrix for category and sub-category performance by segment.

## Strategic Recommendations
1. Prioritize margin recovery programs in underperforming sub-categories, especially `Tables`.
2. Preserve momentum in high-velocity segments such as `Home Office` while tightening cost controls.
3. Increase investment in high-margin anchors (`Technology`, especially `Copiers`) to stabilize profitability.
4. Use the dynamic metric selector in executive reviews to compare growth quality, not just growth magnitude.

## Deliverables
- Executive report PDF: [Strategic_Business_Performance_2018.pdf](./Strategic_Business_Performance_2018.pdf)
- Project documentation: `README.md`
- Public dashboard link: included in the report submission package

## Folder Contents
```text
Strategic_Business_Performance_Dashboard_2018/
- Strategic_Business_Performance_2018.pdf
- README.md
```