# World Bank Energy, Environment, and Economy Data Story

## Project Context
This project builds an interactive Flourish data story to explain how countries evolved from 1990 to 2014 across economic development and environmental pressure indicators.

The core narrative focus:
1. How GDP per capita changes across countries over time.
2. How per-capita CO2 emissions evolve alongside income.
3. How country trajectories differ by income group and population scale.

## Dataset Source
- Source: World Bank World Development Indicators (Energy-Environment-Economy extract)
- File used: `energy-environment-economy.csv`
- Coverage: 217 countries/territories, years 1990-2014
- Key fields: `Country Name`, `Country Code`, `Income group`, `Year`, `GDP per capita, PPP`, `CO2 emissions (metric tons per capita)`, `Population`

## Tooling
- Flourish Studio (interactive chart and story production)
- Microsoft PowerPoint/wording workflow (script drafting and story text planning)
- Markdown documentation for project organization

## Story Structure
The final story is designed as a guided sequence:
1. Title Page
2. Overview
3. Baseline 1990
4. Transition 2000
5. Endpoint 2014
6. Full Animation (final animated conclusion)

## Visualization Design
- Chart type: Animated scatter/bubble (Hans Rosling style)
- X axis: `GDP per capita, PPP` (log scale)
- Y axis: `CO2 emissions (metric tons per capita)` (linear scale)
- Bubble size: `Population`
- Bubble color: `Income group`
- Time: `Year`
- Trajectories: connected by `Country Code`

## Published Project Link
- Live story: https://public.flourish.studio/story/3644820/

## Deliverables in This Folder
1. `README.md` - Full implementation and execution guide.
2. `PROJECT_OVERVIEW.md` - Project summary and publication reference.
3. `energy-environment-economy.csv` - Working dataset copy.

