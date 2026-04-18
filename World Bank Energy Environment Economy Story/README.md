# Flourish Executive Implementation Master Guide
## World Bank Scenario: Energy, Environment, Economy (1990-2014)
### Single Source of Truth: This is the only official build manual for this project.

Owner: `[Replace with your full name]`  
Tool: `Flourish Studio`  
Dataset: `energy-environment-economy.csv`  
Required output: One public Flourish Story URL that is rubric-complete and presentation-ready

---

## 1) Executive Objective and Success Criteria

This assignment is a full storytelling implementation task, not just chart creation.  
Your submission succeeds only when one published story link demonstrates all of the following:

1. Hans Rosling-style animated bubble chart.
2. Correct role mapping for `X`, `Y`, `Name`, `Color`, `Size`, `Time`, and `Series`.
3. Story structure with at least 3 tiles (recommended 5 tiles for distinction quality).
4. Top navigation labels visible in the published story player.
5. Legend visible and readable.
6. Title page containing author, source, and tool.
7. Audio narration aligned to tile flow.
8. Final tile visibly animating bubbles across years.
9. Professional text, layout, annotation, and formatting quality.

Any missing item above creates direct rubric risk.

---

## 1A) Start Here: Complete Ordered Workflow (Read and Execute in Sequence)

Use this section as your day-of-build checklist.  
Do not skip steps. Do not change order.

### Step 1: Pre-build decisions

Goal:

1. Lock essential decisions before opening Flourish.

Do:

1. Confirm author name exactly as it should appear.
2. Confirm dataset file is `energy-environment-economy.csv`.
3. Confirm primary mapping choice (Section `5.1`).
4. Keep this README open while working.

Required inputs:

1. Author full name.
2. Dataset file path.

Output check:

1. You have a written note with author/source/tool text ready.

### Step 2: Open Flourish and create visualization

Goal:

1. Start in the correct template and save early.

Do:

1. Log in to Flourish.
2. Click `New visualization`.
3. Choose animated scatter/bubble template.
4. Rename project to `WB_Animated_Bubble_[YourName]_v1`.
5. Save once immediately.

Required settings:

1. Template must support `Time` animation and connected trajectories.

Output check:

1. Editor opens with a chart canvas and settings panel.

### Step 3: Import dataset

Goal:

1. Replace sample data with your CSV cleanly.

Do:

1. Open `Data` tab.
2. Delete sample table if present.
3. Upload `energy-environment-economy.csv`.
4. Confirm header row and preview grid load.

Required checks:

1. `Year` column is visible.
2. `GDP per capita, PPP` and `CO2 emissions...` columns are visible.

Output check:

1. Data preview loads without blocking errors.

### Step 4: Map all rubric-required roles

Goal:

1. Complete required mapping before styling.

Do:

1. `X` = `GDP per capita, PPP`
2. `Y` = `CO2 emissions (metric tons per capita)`
3. `Name` = `Country Name`
4. `Color` = `Income group`
5. `Size` = `Population`
6. `Time` = `Year`
7. `Series` = `Country Code`
8. Open the chart text section named one of these:
   - `Header`
   - `Title`
   - `Text`
   - `Chart title`
9. Turn chart title visibility `On`.
10. Set chart title exactly:
   `How Income and Emissions Evolved Across Countries`
11. Set chart subtitle exactly:
   `Each bubble represents a country; bubble size shows population; color shows income group`

Required settings:

1. Do not leave any required role blank.
2. Title and subtitle must be visible above the chart canvas.

Output check:

1. Chart shows bubbles and a time control.
2. Chart title and subtitle are visible.

### Step 5: Apply exact axis specification

Goal:

1. Set analytical scales correctly and lock comparability.

Do:

1. X scale = `Logarithmic`.
2. X min = `300`.
3. X max = `150000`.
4. Y scale = `Linear`.
5. Y min = `0`.
6. Y max = `75` (default full-range).
7. Optional focus mode: Y max = `25` only if you add clipping disclosure text.
8. Disable dynamic axis rescaling.
9. Set axis titles exactly (Section `5.6`).

Required settings:

1. Fixed ranges across all years.

Output check:

1. Axis frame does not jump while scrubbing years.

### Step 6: Apply bubble and trail style specification

Goal:

1. Make motion readable and professional.

Do:

1. Bubble opacity = `65%`.
2. Bubble border = `1 px`, `#FFFFFF`, high opacity.
3. Trails = `On`, `Solid`, `1 px`, `25%` opacity.
4. Trail color = match category color.
5. Bubble size method = `Area-based`.
6. Bubble size range = min `3 px`, max `40 px`.

Output check:

1. Dense regions remain readable.
2. Trails are visible but not overpowering.

### Step 7: Configure color and legend

Goal:

1. Ensure category decoding is clear and consistent.

Do:

1. Use `Income group` for color.
2. Apply palette in Section `5.12`.
3. Enable legend.
4. Legend title = `Income group`.
5. Legend order = low to high income.

Output check:

1. All four categories are visible and distinguishable.

### Step 8: Configure labels and tooltip

Goal:

1. Balance insight and clutter control.

Do:

1. Labels = selected countries only.
2. Add selected labels:
   - United States
   - China
   - India
   - Germany
   - Denmark
   - Iceland
   - Brazil
   - Nigeria
3. Tooltip field order as in Section `5.5`.
4. Number formatting as in Section `5.11`.

Output check:

1. Hover shows clean, ordered metrics with readable formats.

### Step 9: Set playback behavior

Goal:

1. Control timing and animation experience.

Do:

1. Start year = `1990`.
2. End year = `2014`.
3. Duration = `24 seconds`.
4. Loop = `Off`.
5. Autoplay = `Off` on all non-final tiles.

Output check:

1. Manual play gives smooth full-range animation.

### Step 10: Save chart states

Goal:

1. Prepare exact chart states for tile-specific storytelling.

Do:

1. Use Story editor as the primary state system (recommended for beginners).
2. Create the story now if not already created.
3. Duplicate the first chart slide until you have 5 chart slides.
4. Build each state exactly with the recipe below:
5. `S1_1990_Static`: year = 1990, playback paused, trails on, no annotation callouts.
6. `S2_1990_Static_Annotated`: duplicate `S1`, keep year = 1990 paused, add 2 baseline annotations, keep trails on.
7. `S3_2000_Static_Trails`: duplicate `S1`, set year = 2000 paused, trails on, no autoplay.
8. `S4_2014_Static`: duplicate `S1`, set year = 2014 paused, trails on, no autoplay.
9. `S5_1990_2014_Animated`: duplicate `S1`, return year to 1990, enable playback state for full run to 2014, autoplay only on this slide if used.
10. Rename slide labels to match state meaning:
11. `Overview`, `Baseline 1990`, `Transition 2000`, `Endpoint 2014`, `Full Animation`.
12. If your template supports explicit state saving, save with the same names above.
13. If not, the slide itself is the saved state (Flourish stores slide view automatically).

Output check:

1. Slide 1 opens at 1990 paused.
2. Slide 2 opens at 1990 paused with two baseline annotations.
3. Slide 3 opens at 2000 paused.
4. Slide 4 opens at 2014 paused.
5. Slide 5 opens at 1990 and is ready to animate across years.
6. Moving between slides preserves each slide view.

### Step 11: Create story shell

Goal:

1. Build complete narrative container.

Do:

1. Click `Create a story`.
2. Create exactly 5 tiles.
3. Enable top navigation labels.
4. Name labels:
   - Overview
   - Baseline 1990
   - Transition 2000
   - Endpoint 2014
   - Full Animation

Output check:

1. Tile panel and top navigation both show 5 aligned labels.

### Step 12: Fill Tile 1 completely

Goal:

1. Complete title page and metadata requirement.

Do:

1. Apply Tile 1 state from Section `18.1`.
2. Paste title, subtitle, body, metadata, caption, annotation exactly.

Output check:

1. Author/source/tool are visible and typo-free.

### Step 13: Fill Tile 2 completely

Goal:

1. Establish baseline interpretation.

Do:

1. Apply Tile 2 state from Section `18.2`.
2. Paste full Tile 2 text and both annotations.

Output check:

1. Baseline narrative is clear and readable.

### Step 14: Fill Tile 3 completely

Goal:

1. Communicate transition dynamics.

Do:

1. Apply Tile 3 state from Section `18.3`.
2. Paste full Tile 3 text and annotations.

Output check:

1. Movement interpretation is clear and not cluttered.

### Step 15: Fill Tile 4 completely

Goal:

1. Present final-year distribution and interpretation.

Do:

1. Apply Tile 4 state from Section `18.4`.
2. Paste Tile 4 text and annotation.

Output check:

1. Endpoint message and caption are clear.

### Step 16: Fill Tile 5 completely

Goal:

1. Deliver required animated final tile.

Do:

1. Apply Tile 5 state from Section `18.5`.
2. Enable autoplay for this tile only (if desired).
3. Paste Tile 5 text, caption, and annotation.

Output check:

1. Final tile visibly animates from 1990 to 2014.

### Step 17: Add and sync narration

Goal:

1. Align voice with visuals.

Do:

1. Upload MP3 in story audio settings.
2. Use timing in Section `9`.
3. Test full story playback once without interruption.

Output check:

1. Narration and tile transitions are synchronized.

### Step 18: Apply final QA and publish

Goal:

1. Ensure rubric completeness before submission.

Do:

1. Run Section `11` QA protocol.
2. Run Section `19` implementation gate.
3. Publish story.
4. Open URL in incognito.
5. Re-test audio, legend, top labels, and final animation.

Output check:

1. Public URL works end-to-end without login.

---

## 1B) Beginner Micro-Execution Script (Every Click, Every Check)

Use this section if you are new to Flourish.  
For each step: follow clicks exactly, then confirm the pass-check before moving on.

### Step 1 Micro: Prepare files and notes

Click/actions:

1. Open File Explorer.
2. Open this folder: `Flourish_Implementation_Workspace`.
3. Confirm file exists: `energy-environment-economy.csv`.
4. Open a text note (Notepad is fine) and pre-write:
   - `Author: [Your Full Name]`
   - `Source: World Bank World Development Indicators (Energy-Environment-Economy extract)`
   - `Tool: Flourish Studio`

Pass-check:

1. You can see dataset file and your metadata text is ready to paste.

Common mistakes:

1. Using the wrong CSV file version.
2. Forgetting author name placeholder replacement.

### Step 2 Micro: Enter Flourish and start the correct template

Click/actions:

1. Open browser and go to `https://flourish.studio`.
2. Log in.
3. Click `New visualization`.
4. In template search, type `scatter`.
5. Choose the animated scatter/bubble template.
6. When editor opens, click project title at top and rename:
   `WB_Animated_Bubble_[YourName]_v1`.
7. Click `Save`.

What you should see:

1. A chart area with sample data bubbles.
2. A settings panel and data tab.

Pass-check:

1. Project renamed and saved successfully.

Common mistakes:

1. Picking a static scatter template with no time animation.
2. Forgetting to save early.

### Step 3 Micro: Import your CSV and verify headers

Click/actions:

1. Click `Data` tab.
2. Remove sample data table if present.
3. Click `Upload data`.
4. Select `energy-environment-economy.csv`.
5. Wait for data table preview to load.
6. Scroll header row and confirm:
   - `Country Name`
   - `Country Code`
   - `Income group`
   - `Year`
   - `GDP per capita, PPP`
   - `CO2 emissions (metric tons per capita)`
   - `Population`

What you should see:

1. Thousands of rows.
2. Year values like `1990`, `1991`, ... `2014`.

Pass-check:

1. Data appears correctly and no import error blocks rendering.

Common mistakes:

1. Importing XLSX instead of CSV.
2. Accidentally keeping sample rows mixed with real data.

### Step 4 Micro: Map required fields exactly

Click/actions:

1. Go to chart settings section where data bindings are set.
2. Set `X` to `GDP per capita, PPP`.
3. Set `Y` to `CO2 emissions (metric tons per capita)`.
4. Set `Name` to `Country Name`.
5. Set `Color` to `Income group`.
6. Set `Size` to `Population`.
7. Set `Time` to `Year`.
8. Set `Series`/`Connect by` to `Country Code`.
9. In left panel, open one of these sections:
   - `Header`
   - `Title`
   - `Text`
   - `Chart title`
10. Enable chart title if toggle exists.
11. Paste chart title exactly:
   `How Income and Emissions Evolved Across Countries`
12. Paste chart subtitle exactly:
   `Each bubble represents a country; bubble size shows population; color shows income group`
13. If title does not show, check for a toggle named `Show title` or `Display header`.

What you should see:

1. Bubbles appear.
2. Time slider appears.
3. When year changes, bubble positions change.
4. Title and subtitle appear above chart.

Pass-check:

1. All required roles are mapped and visible in the settings panel.
2. Chart title and subtitle are visible and typo-free.

Common mistakes:

1. Mapping `Series` to `Country Name` when codes are cleaner and safer.
2. Forgetting `Time`, which prevents animation.
3. Confusing project filename with chart title (both are needed).

### Step 5 Micro: Configure axes and scale behavior

Click/actions:

1. Open axis settings.
2. Set X scale to `Logarithmic`.
3. Set X min = `300`.
4. Set X max = `150000`.
5. Set Y scale to `Linear`.
6. Set Y min = `0`.
7. Set Y max = `75` (full-range default).
8. Set X axis title exactly:
   `GDP per capita, PPP (constant international $; log scale)`.
9. Set Y axis title exactly:
   `CO2 emissions per capita (metric tons)`.
10. Turn off dynamic axis rescaling/autoscale per frame.

What you should see:

1. Stable axes while year changes.
2. Plot area does not jump.

Pass-check:

1. Scrub timeline from 1990 to 2014 and frame remains fixed.

Common mistakes:

1. Leaving X as linear, which compresses most countries.
2. Keeping autoscale on, causing jittery comparisons.

### Step 6 Micro: Configure bubbles and trails (visual readability)

Click/actions:

1. In the left settings panel, open the section named one of these:
   `Points`, `Markers`, `Circles`, or `Bubbles` (name depends on template version).
2. If you do not see those labels, use panel search and type `opacity`.
3. Set point/bubble opacity to `65%`.
4. Set point/bubble stroke (border) width to `1 px`.
5. Set border color to `#FFFFFF` with high opacity.
6. In the left settings panel, open movement-line section named one of these:
   `Trails`, `Lines`, `Path`, or `Connect points`.
7. Enable movement lines/trails.
8. Set line type to `Solid`.
9. Set line width to `1 px`.
10. Set line opacity to `25%`.
11. Set line color behavior to category-matched.
12. Return to `Points/Markers` and set size scaling to area-based.
13. Set min radius = `3 px`.
14. Set max radius = `40 px`.

What you should see:

1. Trails visible but subtle.
2. Overlap is readable in dense regions.

Pass-check:

1. Animation shows clear motion without over-dark visual clutter.

Common mistakes:

1. Thick trails that overwhelm bubbles.
2. Very large max bubble size that hides small countries.

### Step 7 Micro: Configure colors and legend

Click/actions:

1. Open color settings.
2. Confirm color field is `Income group`.
3. Apply colors:
   - Low income = `#8C564B`
   - Lower middle income = `#E15759`
   - Upper middle income = `#F28E2B`
   - High income = `#4E79A7`
4. Open legend settings.
5. Enable legend.
6. Set legend title to `Income group`.
7. Reorder categories low-to-high income if manual ordering exists.
8. Move legend away from densest data area.

Pass-check:

1. All four categories appear with clear color distinction.

Common mistakes:

1. Inconsistent color mapping after duplicating slides.
2. Legend covering dense bubble clusters.

### Step 8 Micro: Configure labels and tooltip details

Click/actions:

1. Open labels settings.
2. Set label mode to selected points only.
3. Add selected labels:
   - United States
   - China
   - India
   - Germany
   - Denmark
   - Iceland
   - Brazil
   - Nigeria
4. Open tooltip settings.
5. Set tooltip fields order:
   - Country Name
   - Year
   - GDP per capita, PPP
   - CO2 emissions (metric tons per capita)
   - Population
   - Income group
6. Set GDP format to integer with thousands separator.
7. Set CO2 format to 2 decimals.
8. Set population to compact or comma-separated format.

Pass-check:

1. Hover shows clean, ordered, readable metrics.

Common mistakes:

1. Turning on labels for all countries.
2. Tooltip order that hides key variables.

### Step 9 Micro: Configure animation timing

Click/actions:

1. Open animation settings.
2. Set start year to `1990`.
3. Set end year to `2014`.
4. Set duration to `24 seconds`.
5. Set loop to off.
6. Keep autoplay off for setup phase.
7. Press play once to test full run.

Pass-check:

1. Full animation plays smoothly end-to-end once.

Common mistakes:

1. Loop on, making narration sync harder.
2. Duration too fast to interpret.

### Step 10 Micro: Save reusable chart states

Click/actions:

1. Click `Create a story` from the chart if you are still in visualization editor.
2. In story editor, keep Slide 1 as base state and set:
3. Year `1990`, paused, trails on -> this is `S1_1990_Static`.
4. Click `Duplicate slide` -> this becomes Slide 2.
5. On Slide 2, keep year `1990` paused, add two baseline annotations -> this is `S2_1990_Static_Annotated`.
6. Click `Duplicate slide` from Slide 1 or Slide 2 to make Slide 3.
7. On Slide 3, set year `2000`, paused, trails on -> this is `S3_2000_Static_Trails`.
8. Duplicate again for Slide 4.
9. On Slide 4, set year `2014`, paused, trails on -> this is `S4_2014_Static`.
10. Duplicate again for Slide 5.
11. On Slide 5, set year `1990`, enable play mode for full run to 2014 -> this is `S5_1990_2014_Animated`.
12. Rename top labels to:
13. `Overview`, `Baseline 1990`, `Transition 2000`, `Endpoint 2014`, `Full Animation`.
14. Optional: if explicit save-state button exists, store the same names for backup.

If explicit state save is not available:

1. Continue with duplicate-slide method only; each slide view is your saved state.

Pass-check:

1. Slide 1 = 1990 paused.
2. Slide 2 = 1990 paused + annotations.
3. Slide 3 = 2000 paused.
4. Slide 4 = 2014 paused.
5. Slide 5 = 1990 start and animation-ready.
6. No slide unexpectedly changes when you click another slide.

Common mistakes:

1. Editing the wrong slide after duplication.
2. Forgetting to pause slides 1 to 4.
3. Enabling autoplay on all slides instead of only final slide.

### Step 11 Micro: Create story and base structure

Click/actions:

1. Click `Create a story` from this visualization.
2. Add slides until total = 5.
3. Set top navigation labels:
   - Overview
   - Baseline 1990
   - Transition 2000
   - Endpoint 2014
   - Full Animation
4. Keep navigation visible in story player settings.
5. Confirm slide-state targets before adding long text:
6. Slide 1 target = 1990 paused.
7. Slide 2 target = 1990 paused + annotations.
8. Slide 3 target = 2000 paused.
9. Slide 4 target = 2014 paused.
10. Slide 5 target = 1990 start + animation enabled.

Pass-check:

1. Top bar shows all five labels.
2. You can move across slides and each one keeps its own state.

Common mistakes:

1. Navigation disabled accidentally.
2. Unclear label names.

### Step 12 Micro: Build Tile 1 completely

Click/actions:

1. Select slide 1.
2. If using explicit saved states, apply `S1_1990_Static`.
3. If using duplicate-slide workflow, just confirm slide is year 1990 paused with trails on.
4. Paste content from Section `18.1`:
   - title
   - subtitle
   - body
   - metadata
   - caption
   - annotation
5. Confirm author/source/tool are visible.

Pass-check:

1. Tile 1 satisfies title-page rubric requirement.

### Step 13 Micro: Build Tile 2 completely

Click/actions:

1. Select slide 2.
2. Duplicate slide 1 first if needed, then rename it `Baseline 1990`.
3. Ensure year is `1990` and playback is paused.
4. Add annotations using one of these controls:
   - Pen icon on chart toolbar, or
   - `Add annotation`, or
   - `Annotate` button in story slide controls.
5. Click near the lower-left cluster and add annotation text:
   `Large baseline gap: many low-income countries remain in the lower-left cluster.`
6. Click near high-income cluster and add annotation text:
   `High-income economies start at much higher GDP levels with varied emissions intensity.`
7. Drag annotation boxes to avoid covering dense bubbles.
8. Exit annotation mode.
9. Paste the rest of Tile 2 content from Section `18.2`.
10. This slide state now functions as `S2_1990_Static_Annotated` (Flourish saves slide view changes automatically).

Pass-check:

1. Baseline interpretation is clear and uncluttered.

### Step 14 Micro: Build Tile 3 completely

Click/actions:

1. Select slide 3.
2. If using explicit saved states, apply `S3_2000_Static_Trails`.
3. If using duplicate-slide workflow, set year to 2000 and pause playback.
4. Paste all Tile 3 content from Section `18.3`.
5. Ensure trails remain visible but subtle.

Pass-check:

1. Transition narrative and trails are both readable.

### Step 15 Micro: Build Tile 4 completely

Click/actions:

1. Select slide 4.
2. If using explicit saved states, apply `S4_2014_Static`.
3. If using duplicate-slide workflow, set year to 2014 and pause playback.
4. Paste all Tile 4 content from Section `18.4`.
5. Check annotation placement against dense clusters.

Pass-check:

1. Endpoint comparison is clear.

### Step 16 Micro: Build Tile 5 completely (animated finale)

Click/actions:

1. Select slide 5.
2. If using explicit saved states, apply `S5_1990_2014_Animated`.
3. If using duplicate-slide workflow, set year to 1990 and enable full playback behavior.
4. Paste all Tile 5 content from Section `18.5`.
5. Enable autoplay for this tile only if desired.
6. Press play and verify visible movement.

Pass-check:

1. Final tile clearly animates over time.

### Step 17 Micro: Add narration and sync timing

Click/actions:

1. Open story audio settings.
2. Upload MP3 narration.
3. Set approximate timing windows:
   - Tile 1: 0:00-0:25
   - Tile 2: 0:25-0:55
   - Tile 3: 0:55-1:25
   - Tile 4: 1:25-1:55
   - Tile 5: 1:55-2:45
4. Play full story from start and adjust timing.

Pass-check:

1. Voice and visuals align naturally across all 5 tiles.

Common mistakes:

1. Audio starts before text appears.
2. Transition too early and cuts sentence endings.

### Step 18 Micro: QA, publish, and submission readiness

Click/actions:

1. Run Section `11` QA checklist.
2. Run Section `19` final gate.
3. Click `Publish & share`.
4. Copy public URL.
5. Open URL in incognito/private browser.
6. Verify all of these in published mode:
   - top navigation labels
   - legend visibility
   - tooltip behavior
   - audio playback
   - final tile animation
7. Submit this final URL only.

Pass-check:

1. Full story works without login and meets rubric criteria.

---

## 2) Senior Review Verdict and Upgrades Applied

This master version was upgraded after reviewing your Word report and the audited dataset.

### 2.1 What was strong and retained

1. Story-first orientation.
2. Strong emphasis on annotations, narration, and tile sequencing.
3. Useful country examples for highlighting trajectories.

### 2.2 What was strengthened to senior standard

1. Dataset-grounded field selection based on actual completeness and continuity.
2. Explicit rubric evidence ledger with verification gates.
3. Full copy deck for all slide text components.
4. Detailed publish sign-off protocol with hard fail conditions.
5. Structured production workflow with freeze points to prevent rework.

---

## 3) Dataset Forensic Audit (Authoritative)

### 3.1 Structural integrity

1. Total rows: `5,425`
2. Columns: `13`
3. Distinct entities: `217 countries/territories`
4. Year range: `1990-2014`
5. Distinct years: `25`
6. Rows per year: `217 for every year`
7. Duplicate country-year rows: `0`

Conclusion: structure is ideal for animated, year-by-year country trajectories.

### 3.2 Confirmed column names

1. `Country Name`
2. `Country Code`
3. `Region`
4. `Income group`
5. `Year`
6. `Energy use (kg of oil equivalents per capita)`
7. `Population`
8. `CO2 emissions (metric tons per capita)`
9. `Renewable energy consumption (% of energy)`
10. `GDP per capita, PPP`
11. `Electric power consumption (kWh per capita)`
12. `Access to electricity (% of population)`
13. `Forest area (% of land)`

### 3.3 Completeness profile

1. `Population`: `99.7%`
2. `Access to electricity (% of population)`: `97.4%`
3. `Forest area (% of land)`: `95.8%`
4. `Renewable energy consumption (% of energy)`: `95.5%`
5. `CO2 emissions (metric tons per capita)`: `91.3%`
6. `GDP per capita, PPP`: `85.2%`
7. `Energy use (kg of oil equivalents per capita)`: `66.5%`
8. `Electric power consumption (kWh per capita)`: `63.9%`

### 3.4 Data-informed mapping decision

1. Primary story mapping should prioritize `GDP + CO2 + Population` for continuity and readability.
2. `GDP + Energy use` remains valid and academically classic, but has visibly more missing points.
3. Color by `Income group` gives cleaner legend behavior than `Region` for beginner execution.

---

## 4) Rubric Evidence Ledger

| Rubric requirement | Implementation action | Evidence checkpoint before submit |
|---|---|---|
| Rosling-style animated bubble chart | Use animated scatter/bubble with time slider and trails | Final tile visibly animates from 1990 to 2014 |
| Required data roles set | Map `X/Y/Name/Color/Size/Time/Series` | Mapping panel shows all roles populated |
| Story created from chart | Build story from the visualization | Story opens with multiple tiles |
| At least 3 tiles | Build 5 tiles | Left panel shows 5 slide items |
| Top navigation labels | Keep navigation style enabled and label each tile | Published top bar shows slide labels |
| Legend included | Enable legend and place outside dense data region | Legend visible on all chart tiles |
| Title page includes author/source/tool | Use Tile 1 metadata block exactly | Tile 1 text contains all 3 elements |
| Audio narration present | Upload MP3 and assign timing per tile | Audio control works in published view |
| Final tile animates | Tile 5 saved with playback-ready state | Animation visibly runs on Tile 5 |
| Professional formatting | Apply design system and copy deck below | No clutter, clear hierarchy, consistent style |

---

## 5) Chart Architecture Specification

## 5.1 Primary chart specification (recommended)

1. X axis: `GDP per capita, PPP`
2. Y axis: `CO2 emissions (metric tons per capita)`
3. Name: `Country Name`
4. Color: `Income group`
5. Size: `Population`
6. Time: `Year`
7. Series / connect lines: `Country Code`
8. Shape: circle

Rationale:

1. Strong continuity relative to energy-use mapping.
2. High narrative relevance to development and environmental outcomes.
3. Cleaner 4-class legend for audience readability.

### 5.2 Fallback chart specification (if explicitly required by instructor)

1. X axis: `GDP per capita, PPP`
2. Y axis: `Energy use (kg of oil equivalents per capita)`
3. Name: `Country Name`
4. Color: `Region`
5. Size: `Population`
6. Time: `Year`
7. Series: `Country Code`
8. Shape: circle

Risk note:

1. This mapping is conceptually strong but less complete, so expect more disappearing points in some years.

### 5.3 Axis and scale settings

Primary mapping recommended settings:

1. X scale: logarithmic
2. Y scale: linear
3. X label: `GDP per capita, PPP (constant international $; log scale)`
4. Y label: `CO2 emissions per capita (metric tons)`
5. Suggested range:
   - X min `300`
   - X max `150000`
   - Y min `0`
   - Y max `75` (full-range default)

Fallback energy mapping suggested settings:

1. X scale: logarithmic
2. Y scale: linear
3. Y label: `Energy use per capita (kg oil equivalent)`
4. Suggested Y max start point: `12000` (adjust visually if needed)

### 5.4 Styling settings

1. Bubble opacity: `65%`
2. Bubble border: thin, subtle dark stroke
3. Trail opacity: low, trail width thin
4. Axis behavior: fixed range over time (no frame-by-frame rescale)
5. Label mode: selective labels only

### 5.5 Tooltip order

1. `Country Name`
2. `Year`
3. `GDP per capita, PPP`
4. `CO2 emissions (metric tons per capita)` or `Energy use...` if fallback
5. `Population`
6. `Income group` or `Region` based on color encoding
7. Optional support fields:
   - `Renewable energy consumption (% of energy)`
   - `Access to electricity (% of population)`
   - `Forest area (% of land)`

### 5.6 Exact technical settings sheet (Primary chart)

Apply these values exactly for your first production build.

| Setting group | Exact setting | Value |
|---|---|---|
| Data roles | X | `GDP per capita, PPP` |
| Data roles | Y | `CO2 emissions (metric tons per capita)` |
| Data roles | Name | `Country Name` |
| Data roles | Color | `Income group` |
| Data roles | Size | `Population` |
| Data roles | Time | `Year` |
| Data roles | Series/connect | `Country Code` |
| X-axis | Scale type | `Logarithmic` |
| X-axis | Min | `300` |
| X-axis | Max | `150000` |
| X-axis | Title | `GDP per capita, PPP (constant international $; log scale)` |
| Y-axis | Scale type | `Linear` |
| Y-axis | Min | `0` |
| Y-axis | Max | `75` |
| Y-axis | Title | `CO2 emissions per capita (metric tons)` |
| Axes behavior | Rescale over time | `Off` (fixed range) |
| Bubbles | Opacity | `65%` |
| Bubbles | Border | `1 px`, color `#FFFFFF`, opacity `85%` |
| Bubble size | Scale method | `Area-based` (not radius-based) |
| Bubble size | Min radius | `3 px` |
| Bubble size | Max radius | `40 px` |
| Trails | Enabled | `Yes` |
| Trails | Line type | `Solid` |
| Trails | Width | `1 px` |
| Trails | Opacity | `25%` |
| Trails | Color logic | `Match bubble color` |
| Animation | Start year | `1990` |
| Animation | End year | `2014` |
| Animation | Duration | `24 seconds` |
| Animation | Loop | `Off` |
| Animation | Autoplay | `Only on Tile 5` |
| Labels | Mode | `Selected countries only` |
| Labels | Font size | `11 px` |
| Labels | Halo/outline | `On` (white) |
| Legend | Visibility | `On` |
| Legend | Title | `Income group` |
| Legend | Position | `Top-right outside dense cluster` |
| Tooltip | Number format: GDP | `0 decimals, thousands separator` |
| Tooltip | Number format: CO2 | `2 decimals` |
| Tooltip | Number format: Population | `Compact if available, else full with separators` |
| Chart title | Main | `How Income and Emissions Evolved Across Countries` |
| Chart subtitle | Secondary | `Each bubble represents a country; bubble size shows population; color shows income group` |
| Footer | Source line | `Source: World Bank WDI, 1990-2014. Missing values are not plotted in affected years.` |

### 5.7 Exact technical settings sheet (Fallback energy chart)

Use only if your instructor specifically requests energy-use on Y.

| Setting group | Exact setting | Value |
|---|---|---|
| Data roles | X | `GDP per capita, PPP` |
| Data roles | Y | `Energy use (kg of oil equivalents per capita)` |
| Data roles | Name | `Country Name` |
| Data roles | Color | `Region` |
| Data roles | Size | `Population` |
| Data roles | Time | `Year` |
| Data roles | Series/connect | `Country Code` |
| X-axis | Scale type | `Logarithmic` |
| X-axis | Min | `300` |
| X-axis | Max | `150000` |
| Y-axis | Scale type | `Linear` (first pass) |
| Y-axis | Min | `0` |
| Y-axis | Max | `12000` |
| Y-axis | Alternate mode | If clustering is too compressed, switch Y to `Logarithmic` |
| Y-axis | Title | `Energy use per capita (kg oil equivalent)` |
| Legend | Title | `Region` |
| Animation | Duration | `24 seconds` |

Data note:

1. `Y max = 12000` retains about `98.2%` of non-missing energy-use points.

### 5.8 Log-scale decision rules (no ambiguity)

1. X-axis (`GDP per capita, PPP`) must be logarithmic in both primary and fallback charts.
2. Primary chart Y-axis (`CO2`) should remain linear for easier audience interpretation.
3. Fallback energy Y-axis starts linear; move to logarithmic only if low/mid values are unreadable.
4. Never use both axes linear for GDP-based chart; distribution becomes too compressed.

### 5.9 Min/max policy and outlier handling

1. CO2 dataset maximum is `70.135641442`; full-range display should use `Y max = 75`.
2. Full-range default (`0-75`) avoids clipping and is safest for strict rubric review.
3. Optional focus-range (`0-25`) is acceptable for readability and contains about `98.0%` of non-missing CO2 points.
4. Keep fixed axes across all tiles to preserve visual comparability.
5. If focus-range clipping is used, mention it in footer or caption.

Recommended disclosure sentence:

`For readability, y-axis is capped at 25; extreme outliers above this threshold are outside plotting range in some years.`

### 5.10 Line, trail, and marker standards

1. Trail line type: `Solid`.
2. Trail width: `1 px`.
3. Trail opacity: `20-30%`.
4. Trail color: inherited from bubble category color.
5. Bubble border type: `Solid`.
6. Bubble border width: `1 px`.
7. Bubble border color: white with high opacity.
8. No dashed lines in main chart (reduces clarity in dense motion).

### 5.11 Number and text formatting standards

1. GDP axis ticks: compact format (`300`, `1k`, `3k`, `10k`, `30k`, `100k`) if available.
2. CO2 ticks: one decimal or integer ticks depending on template readability.
3. Population in tooltip: compact units (`M`, `B`) when available.
4. Use sentence case for titles and captions.
5. Keep title max length around 70 characters.
6. Keep caption max length around 140 characters.

### 5.12 Color and contrast standards

Primary palette (Income group):

1. Low income: `#8C564B`
2. Lower middle income: `#E15759`
3. Upper middle income: `#F28E2B`
4. High income: `#4E79A7`

Layout colors:

1. Page background: `#F7F7F5`
2. Plot background: `#FFFFFF`
3. Axis labels/ticks: `#222222`
4. Major grid lines: `#D7DCE2` at about `45%` opacity
5. Minor grid lines: `Off`

Legend ordering:

1. Low income
2. Lower middle income
3. Upper middle income
4. High income

### 5.13 Template-version compatibility note

Flourish template labels can vary slightly by version. If setting names differ, map by function:

1. `Series`, `Group`, `Entity id`, or `Connect by` all serve the same continuity purpose.
2. `Trail`, `Path`, `Line history`, or `Connect points` all control historical movement lines.
3. `Autoscale`, `Fit to data`, or `Dynamic axes` all relate to axis rescaling over time.
4. Always prioritize functional equivalence over exact label wording.

---

## 6) Master Text and Label Pack (Copy-Paste Ready)

### 6.1 Story-level title components

Story title:

`Global Development, Energy, and Emissions (1990-2014)`

Story subtitle:

`An animated country-level view of prosperity, carbon intensity, and population dynamics using World Bank indicators`

### 6.2 Required title-page metadata block

`Author: [Your Full Name]`  
`Source: World Bank World Development Indicators (Energy-Environment-Economy extract)`  
`Tool: Flourish Studio`

### 6.3 Chart-level title components

Primary chart title:

`How Income and Emissions Evolved Across Countries`

Primary chart subtitle:

`Each bubble represents a country; bubble size shows population; color shows income group`

Fallback chart title:

`How Income and Energy Use Evolved Across Countries`

Fallback chart subtitle:

`Each bubble represents a country; bubble size shows population; color shows region`

### 6.4 Legend and source text

Legend title:

`Income group`

Footer/source line:

`Source: World Bank WDI, 1990-2014. Missing values are not plotted in affected years.`

---

## 7) Slide Production Cards (All Text Components Included)

Use these cards exactly. This section defines every required text element per tile.

### Tile 1 Card

1. Top navigation label: `Overview`
2. On-slide title: `Global Development, Energy, and Emissions (1990-2014)`
3. On-slide subtitle: `World Bank country trajectories over 25 years`
4. Body text:
   `This interactive story examines how countries moved across prosperity and environmental pressure from 1990 to 2014.`
5. Metadata block:
   - `Author: [Your Full Name]`
   - `Source: World Bank World Development Indicators (Energy-Environment-Economy extract)`
   - `Tool: Flourish Studio`
6. Chart state: `1990 static`
7. Caption:
   `Bubble size represents population and color represents income group.`
8. Annotation:
   `Baseline positions reveal substantial global inequality in income and emissions.`

### Tile 2 Card

1. Top navigation label: `Baseline 1990`
2. On-slide title: `Starting Distribution in 1990`
3. On-slide subtitle: `Initial global structure by income grouping`
4. Body text:
   `Lower-income countries cluster at lower GDP levels, while high-income countries begin farther right with varied emissions intensity.`
5. Chart state: `1990 static`
6. Caption:
   `This baseline establishes the reference point for all later movement.`
7. Annotation 1:
   `Large baseline gap: many low-income countries remain in the lower-left cluster.`
8. Annotation 2:
   `High-income economies start at much higher GDP levels with varied emissions intensity.`

### Tile 3 Card

1. Top navigation label: `Transition 2000`
2. On-slide title: `Movement Through the 1990s`
3. On-slide subtitle: `Growth is visible, but emissions responses differ`
4. Body text:
   `By 2000, many countries move rightward as income rises. Vertical movement diverges, indicating non-uniform environmental outcomes.`
5. Chart state: `2000 static + trails on`
6. Caption:
   `Trajectory direction and slope reveal differences in development pathways.`
7. Annotation 1:
   `Rightward movement indicates rising income per person during the 1990s.`
8. Annotation 2:
   `Different vertical shifts show non-uniform emissions responses to growth.`

### Tile 4 Card

1. Top navigation label: `Endpoint 2014`
2. On-slide title: `Global Position in 2014`
3. On-slide subtitle: `Income gains broaden, but emissions remain uneven`
4. Body text:
   `By 2014, many countries have moved toward higher income levels, yet per-capita emissions remain broadly dispersed.`
5. Chart state: `2014 static`
6. Caption:
   `Countries at similar GDP levels can still display very different emissions outcomes.`
7. Annotation:
   `At similar GDP levels, emissions can still differ substantially across countries.`

### Tile 5 Card

1. Top navigation label: `Full Animation`
2. On-slide title: `Complete Trajectory: 1990 to 2014`
3. On-slide subtitle: `Synthesis through full time-motion`
4. Body text:
   `Watch the complete animation and compare direction, speed, and separation of country paths across income groups.`
5. Chart state: `1990 -> 2014 animated`
6. Caption:
   `Use bubble trails to evaluate trajectory shape, not only final position.`
7. Annotation:
   `The key finding is divergence: similar growth levels can produce different environmental outcomes.`

---

## 8) Flourish Build SOP (Execution Sequence)

### Phase A: Setup and control

1. Preserve raw dataset unchanged.
2. Build from one working CSV copy.
3. Lock primary mapping decision before styling.
4. Rename project: `WB_Animated_Bubble_[YourName]_v1`.

### Phase B: Data import

1. Open visualization template for animated scatter/bubble.
2. Remove sample data.
3. Upload `energy-environment-economy.csv`.
4. Confirm all headers exactly match Section 3.2.
5. Confirm `Year` is numeric and covers `1990-2014`.

### Phase C: Mapping and chart setup

1. Apply primary mapping in Section 5.1.
2. Set X/Y scales and ranges as in Section 5.3.
3. Enable trails using `Country Code` series continuity.
4. Configure tooltip order from Section 5.5.
5. Enable legend and apply fixed color palette.

### Phase D: State-saving protocol

Save states in this order:

1. `S1_1990_Static`: 1990 paused, trails on, no annotation.
2. `S2_1990_Static_Annotated`: 1990 paused, trails on, two baseline annotations.
3. `S3_2000_Static_Trails`: 2000 paused, trails on.
4. `S4_2014_Static`: 2014 paused, trails on.
5. `S5_1990_2014_Animated`: 1990 start, full animation enabled.
6. Recommended method: build these as 5 duplicated story slides.
7. Optional method: use explicit save-state feature if available in your template version.

### Phase E: Story assembly

1. Click `Create a story`.
2. Create 5 tiles.
3. Set top navigation labels from Section 7.
4. Assign one state recipe per tile exactly in the order above.
5. Paste tile-specific text components exactly from Section 7.

### Phase F: Narration integration

1. Record or upload narration MP3.
2. Assign per-tile timings from Section 9.
3. Validate voice timing against tile transitions.
4. Ensure final tile narration includes explicit motion guidance.

### Phase G: Final polish

1. Check typography and spacing consistency.
2. Remove any overlapping annotation or label.
3. Verify legend placement does not obscure dense clusters.
4. Save and publish.

### Phase H: Publish validation

1. Open published URL in incognito.
2. Confirm navigation labels visible.
3. Confirm audio playback.
4. Confirm final tile animation.
5. Confirm no missing title metadata.

---

## 9) Narration Script and Timing Plan

Target full runtime: `2:30 to 2:50`

### Tile 1 (0:00-0:25)

`This story tracks country-level development and environmental outcomes from 1990 to 2014. Each bubble is a country. Horizontal position represents GDP per capita, vertical position represents emissions per person, bubble size represents population, and color indicates income group.`

### Tile 2 (0:25-0:55)

`At the 1990 baseline, countries are strongly stratified. Many low-income countries cluster at lower GDP levels, while high-income countries start farther right. Emissions are uneven at baseline, highlighting substantial differences in starting conditions.`

### Tile 3 (0:55-1:25)

`By 2000, many countries shift rightward as income rises. But vertical movement is not uniform. Some countries increase emissions quickly, while others grow with smaller emissions changes, indicating different development pathways.`

### Tile 4 (1:25-1:55)

`In 2014, income gains are broad, yet emissions remain widely dispersed. This confirms that prosperity and emissions are related, but not fixed into a single trajectory.`

### Tile 5 (1:55-2:45)

`Now view the full animation from 1990 through 2014. Track large-population countries and compare trajectory shape across groups. The core insight is divergence: countries can improve income while following different environmental paths.`

Recording standards:

1. Pace `125-145` words per minute.
2. Quiet recording space.
3. Consistent microphone distance.
4. Export as MP3 and test in published mode.

---

## 10) Design, Layout, and Accessibility Specification

### 10.1 Visual system

1. Background: `#F7F7F5`
2. Text: dark gray or black for contrast
3. No decorative visual noise

### 10.2 Category colors (income group)

1. Low income: `#8C564B`
2. Lower middle income: `#E15759`
3. Upper middle income: `#F28E2B`
4. High income: `#4E79A7`

### 10.3 Typography hierarchy

1. Story title: clear, semibold, concise
2. Tile titles: short and objective-driven
3. Captions: one sentence each
4. Annotation text: single insight sentence

### 10.4 Readability controls

1. Selective labels only
2. Keep legend outside dense clusters
3. Avoid annotation overlap with key points
4. Use fixed axes for comparability

### 10.5 Accessibility controls

1. High-contrast text and axis labels
2. Do not rely on color alone; captions explain encoding
3. Ensure narration meaning is reinforced in on-screen text

---

## 11) Professional QA Protocol

### 11.1 Hard-fail criteria (must be zero)

1. Missing required mapping field.
2. No animation on final tile.
3. Missing author/source/tool on title page.
4. No audio in published story.
5. Legend disabled or unreadable.

### 11.2 Technical QA checklist

1. CSV schema loaded correctly.
2. `X/Y/Name/Color/Size/Time/Series` all mapped.
3. Time slider runs `1990 -> 2014`.
4. Trails connect correctly by `Country Code`.
5. Axis scales fixed and readable.

### 11.3 Story QA checklist

1. At least 5 tiles present (minimum 3 acceptable).
2. Top navigation labels visible and correct.
3. Tile text components match Section 7.
4. Annotations are meaningful and non-overlapping.
5. Final tile visibly animated.

### 11.4 Communication QA checklist

1. Titles and labels are typo-free.
2. Units and terms consistent across all tiles.
3. Caption and narration wording aligned.
4. Visual hierarchy is clear and uncluttered.

### 11.5 Publish QA checklist

1. Public link opens outside account.
2. Audio works in published mode.
3. Legend, navigation, and animation all active.
4. Desktop and mobile view both readable.

---

## 12) Submission Checklist (Final Sign-Off)

1. Public story URL copied and tested.
2. Story includes required chart and full tile flow.
3. Tile 1 includes author/source/tool.
4. Legend visible in all chart tiles.
5. Audio included and synchronized.
6. Final tile animation confirmed in published mode.
7. Rubric evidence ledger fully satisfied.

Submit only after all seven items pass.

---

## 13) Troubleshooting Matrix

| Problem | Likely cause | Corrective action |
|---|---|---|
| Chart does not animate | `Time` not mapped correctly | Map `Year` to time and retest playback |
| Trails not continuous | Wrong `Series` field | Set series to `Country Code` |
| Too many missing bubbles | Sparse X/Y combination | Use primary mapping from Section 5.1 |
| Legend absent | Legend toggle off | Enable legend in chart settings |
| Labels unreadable | Over-labeling | Reduce to selective labels |
| Axis jumping each frame | Dynamic axis auto-rescale | Fix axis min/max values |
| Top labels not shown | Navigation disabled | Enable story navigation style |
| Audio missing in publish | No upload or invalid file | Upload valid MP3 and republish |
| Final tile static | Saved paused state | Save tile state with playback-ready animation |
| Link fails for grader | Shared editor link instead of public story URL | Copy published story URL |

---

## 14) Distinction-Level Enhancement Options

1. Add optional comparative tile using:
   - X `GDP per capita, PPP`
   - Y `Renewable energy consumption (% of energy)`
2. Add timed annotations for key trajectory years.
3. Add executive conclusion line in final tile:
   `Income growth is broad, but environmental outcomes remain policy-sensitive and uneven.`
4. Add indicator-definition footnote for methodological clarity.
5. Validate polished readability on both desktop and mobile.

---

## 15) Final Self-Audit (Go/No-Go)

Project is submit-ready only if all are true:

1. Required mappings complete.
2. Multi-tile story complete.
3. Top navigation labels present.
4. Legend, captions, and annotations present.
5. Title page includes author/source/tool.
6. Audio narration present and synchronized.
7. Final tile animates in published mode.
8. Public link opens without login.

If any condition fails, correct and republish before submission.

---

## 16) Reference Links

1. World Bank indicator definition: Energy use per capita  
   https://databank.worldbank.org/metadataglossary/world-development-indicators/series/EG.USE.PCAP.KG.OE
2. World Bank indicator definition: GDP per capita, PPP  
   https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NY.GDP.PCAP.PP.KD
3. Context article: Energy and economic output  
   https://visualizingenergy.org/what-is-the-relationship-between-energy-use-and-economic-output/
4. Flourish help: Animated scatter setup  
   https://helpcenter.flourish.studio/hc/en-us/articles/8761562912271-How-to-create-an-animated-Scatter-plot
5. Flourish help: Creating a story  
   https://helpcenter.flourish.studio/hc/en-us/articles/8761559998351-Creating-a-story
6. Flourish help: Audio-driven stories  
   https://helpcenter.flourish.studio/hc/en-us/articles/8761537759631-How-to-create-an-audio-driven-story-in-Flourish

---

## 17) End-to-End Detailed Implementation Runbook (Click-by-Click)

This section is intentionally granular. Execute in order without skipping.

### 17.1 Pre-flight setup (before opening Flourish)

1. Confirm your working dataset file is exactly `energy-environment-economy.csv`.
2. Confirm the file opens and has one header row.
3. Confirm you know your author name exactly as it should appear on Tile 1.
4. Create a short project note with:
   - project title
   - your author name
   - data source line
   - tool line
5. Decide now: use primary mapping in Section 5.1.
6. Keep this README open during implementation.

### 17.2 Create visualization in Flourish

1. Open `https://flourish.studio` and sign in.
2. From dashboard, click `New visualization`.
3. In template search, type `scatter` or `bubble`.
4. Select animated scatter/bubble template (name can vary by account/template version).
5. As soon as the editor opens, rename project:
   `WB_Animated_Bubble_[YourName]_v1`.
6. Click `Save` once immediately.

Checkpoint:

1. You are in editor view with a sample chart loaded.

### 17.3 Import your dataset

1. Open the `Data` tab.
2. Remove sample data table if present.
3. Click `Upload data` and choose `energy-environment-economy.csv`.
4. Wait until data preview loads fully.
5. Verify visible columns include `Country Name`, `Year`, `GDP per capita, PPP`, `CO2 emissions (metric tons per capita)`.
6. Confirm row count is large (around 5,425 rows).
7. Confirm year values appear as numeric years (1990, 1991, ... 2014).

Checkpoint:

1. Dataset is loaded and no parsing warning blocks chart rendering.

### 17.4 Map required data roles (rubric-critical)

Apply exactly:

1. `X` = `GDP per capita, PPP`
2. `Y` = `CO2 emissions (metric tons per capita)`
3. `Name` = `Country Name`
4. `Color` = `Income group`
5. `Size` = `Population`
6. `Time` = `Year`
7. `Series` (or connect/group field) = `Country Code`

If the template uses different labels, map equivalent roles:

1. X axis field
2. Y axis field
3. Label/name field
4. Group/color field
5. Size field
6. Time/animation field
7. Entity key for connecting points across time

Checkpoint:

1. All required roles show assigned columns.
2. No role needed by rubric remains empty.

### 17.5 Configure chart axes and scales

1. Open chart settings panel.
2. Set values exactly as specified in Section `5.6` (primary) or Section `5.7` (fallback).
3. Set X-axis scale to `logarithmic`.
4. Set Y-axis scale to `linear`.
5. Set X-axis minimum to `300`.
6. Set X-axis maximum to `150000`.
7. Set Y-axis minimum to `0`.
8. Set Y-axis maximum to `75` (default full-range).
9. Optional focus mode: set Y-axis maximum to `25` and add clipping disclosure text.
10. Set X-axis title:
   `GDP per capita, PPP (constant international $; log scale)`.
11. Set Y-axis title:
   `CO2 emissions per capita (metric tons)`.
12. Disable axis auto-rescaling over time if toggle exists.

Checkpoint:

1. Axis ranges remain stable when scrubbing through years.

### 17.6 Configure bubbles, trails, and playback

1. Set bubble opacity around `65%`.
2. Set bubble border to thin stroke for separation.
3. Turn on trails/connecting lines.
4. Set trail thickness to thin.
5. Set trail opacity low to avoid clutter.
6. Set playback duration target around `20-30 seconds`.
7. Keep shape as circle.

Checkpoint:

1. Animation is visible and smooth.
2. Trails connect each country across years.

### 17.7 Configure colors and legend

1. Keep color field as `Income group`.
2. Set legend to visible.
3. Set legend title to `Income group`.
4. Use consistent palette:
   - Low income: `#8C564B`
   - Lower middle income: `#E15759`
   - Upper middle income: `#F28E2B`
   - High income: `#4E79A7`
5. Place legend where it does not cover dense clusters.

Checkpoint:

1. All 4 groups appear in legend and colors are distinguishable.

### 17.8 Configure labels and tooltip

1. Set labels to `selected only` or equivalent.
2. Add these countries to label list:
   - United States
   - China
   - India
   - Germany
   - Denmark
   - Iceland
   - Brazil
   - Nigeria
3. Open tooltip configuration.
4. Order fields as:
   - Country Name
   - Year
   - GDP per capita, PPP
   - CO2 emissions (metric tons per capita)
   - Population
   - Income group
5. Add optional fields:
   - Renewable energy consumption (% of energy)
   - Access to electricity (% of population)
6. Enable number formatting with separators and sensible decimals.

Checkpoint:

1. Hovering a bubble shows clear, readable detail.

### 17.9 Save chart states for story tiles

Recommended method (most reliable): duplicate slides and treat each slide view as a state.

State requirements:

1. `S1_1990_Static`: year 1990, paused, trails on, no callouts.
2. `S2_1990_Static_Annotated`: year 1990, paused, trails on, two baseline callouts.
3. `S3_2000_Static_Trails`: year 2000, paused, trails on.
4. `S4_2014_Static`: year 2014, paused, trails on.
5. `S5_1990_2014_Animated`: year 1990 at start, full playback to 2014 enabled.

Exact click order:

1. Create story from visualization.
2. Keep Slide 1 as `S1`.
3. Duplicate Slide 1 -> Slide 2, then add two baseline annotations -> `S2`.
4. Duplicate Slide 1 -> Slide 3, set year to 2000 paused -> `S3`.
5. Duplicate Slide 1 -> Slide 4, set year to 2014 paused -> `S4`.
6. Duplicate Slide 1 -> Slide 5, set year to 1990 and playback-ready -> `S5`.
7. Rename slide labels to match story navigation names.

If your template has an explicit state-save control:

1. Save named states in the same order as above.
2. Still verify each slide opens with the correct year and play/pause behavior.

Checkpoint:

1. Each slide opens exactly in its defined state.
2. Slides 1 to 4 are paused.
3. Slide 5 is animation-ready.

### 17.10 Create story container

1. Click `Create a story` or `Add to story` from visualization.
2. Create 5 tiles total.
3. Keep top navigation enabled in story player settings.
4. Rename navigation labels:
   - Overview
   - Baseline 1990
   - Transition 2000
   - Endpoint 2014
   - Full Animation

Checkpoint:

1. Story left panel shows 5 tiles.
2. Top navigation labels display in preview.

### 17.11 Build each tile with full text and chart state

Use the full content package in Section 18 without paraphrasing during first build.

Workflow per tile:

1. Select tile.
2. Apply chart state.
3. Paste title.
4. Paste subtitle.
5. Paste body text.
6. Paste caption.
7. Add annotation(s).
8. Check readability at 100% zoom.

Checkpoint:

1. Every tile contains complete text stack and correctly matched visual state.

### 17.12 Add and sync narration

1. Prepare one MP3 for full story or per-slide clips.
2. Open story audio settings.
3. Upload narration file(s).
4. Set per-slide timing:
   - Tile 1: 0:00-0:25
   - Tile 2: 0:25-0:55
   - Tile 3: 0:55-1:25
   - Tile 4: 1:25-1:55
   - Tile 5: 1:55-2:45
5. Play through entire story once.
6. Adjust timing if voice and tile transition are misaligned.

Checkpoint:

1. Audio meaning matches visible content on each slide.

### 17.13 Publish and validate

1. Click `Publish & share`.
2. Choose visibility as required by course.
3. Copy public story URL.
4. Open URL in incognito/private browser.
5. Verify:
   - chart loads
   - top labels visible
   - legend visible
   - audio works
   - Tile 5 animates
6. Open same URL on mobile and verify readability.

Final checkpoint:

1. Story is fully functional without account login.

---

## 18) Full Slide Content Package (Paste Directly)

Use this exact copy for your first complete build. Then polish wording only if needed.

### 18.1 Tile 1: Overview

Navigation label:

`Overview`

Slide title:

`Global Development, Energy, and Emissions (1990-2014)`

Slide subtitle:

`World Bank country trajectories over 25 years`

Body text:

`This interactive story examines how countries moved across prosperity and environmental pressure from 1990 to 2014.`

Metadata text block:

`Author: [Your Full Name]`  
`Source: World Bank World Development Indicators (Energy-Environment-Economy extract)`  
`Tool: Flourish Studio`

Caption:

`Bubble size represents population and color represents income group.`

Annotation:

`Baseline positions reveal substantial global inequality in income and emissions.`

Chart state:

`S1_1990_Static`

### 18.2 Tile 2: Baseline 1990

Navigation label:

`Baseline 1990`

Slide title:

`Starting Distribution in 1990`

Slide subtitle:

`Initial global structure by income grouping`

Body text:

`Lower-income countries cluster at lower GDP levels, while high-income countries begin farther right with varied emissions intensity.`

Caption:

`This baseline establishes the reference point for all later movement.`

Annotation 1:

`Large baseline gap: many low-income countries remain in the lower-left cluster.`

Annotation 2:

`High-income economies start at much higher GDP levels with varied emissions intensity.`

Chart state:

`S2_1990_Static_Annotated`

### 18.3 Tile 3: Transition 2000

Navigation label:

`Transition 2000`

Slide title:

`Movement Through the 1990s`

Slide subtitle:

`Growth is visible, but emissions responses differ`

Body text:

`By 2000, many countries move rightward as income rises. Vertical movement diverges, indicating non-uniform environmental outcomes.`

Caption:

`Trajectory direction and slope reveal differences in development pathways.`

Annotation 1:

`Rightward movement indicates rising income per person during the 1990s.`

Annotation 2:

`Different vertical shifts show non-uniform emissions responses to growth.`

Chart state:

`S3_2000_Static_Trails`

### 18.4 Tile 4: Endpoint 2014

Navigation label:

`Endpoint 2014`

Slide title:

`Global Position in 2014`

Slide subtitle:

`Income gains broaden, but emissions remain uneven`

Body text:

`By 2014, many countries have moved toward higher income levels, yet per-capita emissions remain broadly dispersed.`

Caption:

`Countries at similar GDP levels can still display very different emissions outcomes.`

Annotation:

`At similar GDP levels, emissions can still differ substantially across countries.`

Chart state:

`S4_2014_Static`

### 18.5 Tile 5: Full Animation

Navigation label:

`Full Animation`

Slide title:

`Complete Trajectory: 1990 to 2014`

Slide subtitle:

`Synthesis through full time-motion`

Body text:

`Watch the complete animation and compare direction, speed, and separation of country paths across income groups.`

Caption:

`Use bubble trails to evaluate trajectory shape, not only final position.`

Annotation:

`The key finding is divergence: similar growth levels can produce different environmental outcomes.`

Chart state:

`S5_1990_2014_Animated`

---

## 19) Final Implementation Gate (Do Not Submit Until Pass)

Mark each item pass/fail.

1. Required mappings complete.
2. X and Y axis labels exactly set.
3. Legend visible and titled.
4. Five tiles present and correctly named.
5. Every tile includes title, subtitle, body, caption.
6. Every chart tile includes at least one annotation.
7. Tile 1 includes author/source/tool.
8. Audio narration is uploaded and synchronized.
9. Final tile animates in published mode.
10. Public link works in incognito.

If any item fails, fix and republish before submission.
