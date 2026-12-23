# Revision plan, round 2 (minor comments, Dec 2026)

**Status: CARRIED OUT 2026-12-22** (author pasted the plan back as the go-ahead). See
"What was done" at the end for where the work departs from the plan.
The framing rules in `revision_plan.md` still apply, with one exception: public
USGS and NOAA records may be used to describe flow conditions (author, 2026-12-22).

## Author decisions

- (iii) Use gauges **and** rainfall, with the `baseflow` Python package, and cite its paper.
- Author's test for baseflow: flow near or below median, little recent rain, and
  the other gauges in the area also at baseflow.

## (iii) Baseflow: what the records show

Only one Wappinger Creek gauge was active in 2018 and 2020: USGS 01372500 (181 mi2,
downstream of all three sites). Four others on the creek and its tributaries closed
between 1963 and 1975. Neighbours used: 01200000 Tenmile, 01199050 Salmon Creek,
01198000 Green River, 0137449480 East Branch Croton. Not used: Housatonic main stem,
Esopus, Rondout and other Croton gauges (large rivers, or thought to be affected by
reservoirs; confirm before saying so in the paper).

BFI = baseflow / total flow, median (range) of the 12 methods in `baseflow` 0.1.0.
Percentiles are for 01372500: season = within 7 days of the date in other years.

| Survey | Q (cfs) | Pct, season | Pct, all days | BFI, Wappinger | BFI median, 4 neighbours | Rain, prior 3 / 7 d, Millbrook (mm) |
|---|---|---|---|---|---|---|
| Site 1, 28 Sep 2018 | 1390 | 99 | 98 | 0.28 (0.11-0.71) | 0.22-0.25 | 51.7 / 54.8, plus 18.0 that day |
| Site 2, 5 Oct 2018 | 997 | 98 | 96 | 0.51 (0.17-0.73) | 0.34-0.79 | 27.7 / 47.4 |
| Site 3, 19 Oct 2018 | 428 | 95 | 82 | 0.94 (0.54-1.00) | 0.54-1.00 | 0.0 / 7.0 |
| Site 3, 26 Oct 2018 | 257 | 85 | 65 | 1.00 (1.00-1.00) | 0.75-1.00 | 5.5 / 8.1 |
| Chloride, 20 Jul 2020 | 20.5 | 12 | 8 | 0.99 (0.85-1.00) | 0.78-1.00 | 6.8 / 10.2 |

Median flow at 01372500: 160 cfs over all days; 49 and 63 cfs for the seasons of
19 and 26 October. No day in October 2018 was at or below 160 cfs.

**Against the author's test:**

- 20 Jul 2020 passes: low flow, baseflow-dominated.
- 26 Oct 2018 passes on separation and rain. Flow is above median at Wappinger Creek
  and at or above the all-days median at the neighbours (50th-68th percentile).
- 19 Oct 2018 passes on rain and on most separation methods, but not on the median:
  73rd-82nd percentile of all days at every gauge.

**Does the one gauge represent Site 3?** Reasonably. While both ran (1956-63), daily flow
at the closed East Branch gauge (01372100) tracked 01372500 with a Spearman
correlation of 0.98 (0.94 in Sep-Oct).

**Wording to use:** Site 3 was surveyed during baseflow-dominated recession, at
above-median flow. Never "low flow" for Site 3. Contrast E (26 Oct) has the stronger
case; Contrast D (19 Oct) carries the caveat.

**Text that must change:**

- Methods 2.2: add the criterion, the gauge, the package and the flow table.
- Every "at baseflow" for Site 3: abstract, 2.2, 2.3, 3.1, 4.1.
- "We have no discharge or other measurements with which to explain" the day offset:
  flow at the gauge fell 40% (428 to 257 cfs) between the days, consistent with less
  dilution, though a downstream gauge cannot prove it.
- Limitations: no discharge *at the sites*; above-median flow would dilute a small
  fault input, so a null result at Site 3 is weaker than one at low flow.
- The July 2020 sentence: replace "we expect" with the gauge evidence.

## (iv) Reference [35]

Replace `miller2014`. Read each paper before inserting it; so far only abstracts or
search summaries have been seen.

- Lombard et al. 2021, River Research and Applications 37, 10.1002/rra.3835: August baseflow, Maine.
- Burns et al. 1998, Water Resources Research 34(8), 10.1029/98WR01282: Catskills;
  springs, fed by a deeper bedrock-fracture system, were the principal source of low flow
  in a headwater reach. Older, but the closest setting.
- For the package: Xie et al. 2020, 10.1016/j.jhydrol.2020.124628 (methods), and
  Xie et al. 2024, 10.1038/s41561-024-01483-5. The package docs request both.

Citation count: 45 - 1 + 4 = 48, of which 16 are from 2022-2026 (33%; minimum 30%).

## (v) Structure

Approaches considered: (a) reorganize Results and 4.1 around the predictions;
(b) keep the order and only add signposts. **(a)**, because the reviewer asked for it.

- 3.1 An abrupt step at a fault: Contrasts A-E, then change points (all sites).
- 3.2 Persistence at baseflow (Site 3): flow conditions, D and E, repeated reach,
  day offset, pooling. Refer back to 3.1 for the statistics; do not repeat them.
- 3.3 A chloride signature: the 2020 transect.
- 4.1 answers the predictions in the same order, then the tributary check and
  measurement size. 4.2-4.4 stay.

Move interpretation out of Results into 4.1, or delete it where 4.1 already says it.
Examples: "consistent with dilution by runoff"; "better described as part of a gradual
downstream ramp"; "the opposite of what a salt-laden fault input would produce"; "We
believe the disagreement says more about the sample"; "in the direction mixing predicts".

## (i) Figures

Redraw all six at their printed width, with the smallest text about 8 pt in print.
Today it is roughly 5-7 pt. Check each for overlaps. Labels only; no data changes.

## (ii) Figure 5 or 6

`revisions.tex`, both PDFs and both Word files already say Figure 5. Author to check the
uploaded file. If it matches, the letter says the reference was verified.

## Order of work

1. Copy the submitted `revisions.tex`, its figures and bib as the frozen round-2 baseline;
   point `src/letter_linerefs.py` at it.
2. Add `src/flow_conditions.py` (not `baseflow.py`, which would shadow the package) and
   save the gauge and rainfall data in `data/`.
3. Read and add the references.
4. Text: (iii), then (v), then (iv).
5. Figures.
6. New response letter; rebuild the PDFs; check numbers, cross-references, word count
   (at least 5,500) and citation share.

## What was done (2026-12-22)

- **No response letter.** The editor asked only for a revised manuscript with the changes
  highlighted. `revisions_diff.pdf` is now `latexdiff revisions_round1.tex revisions.tex`
  (`src/build_diff.py`). `src/letter_linerefs.py` and the round-1 letter are left as they were.
- **Baseline.** `revisions_round1.tex`, `references_round1.bib` and `figures/round1/` are the
  manuscript as submitted after round 1. Do not edit them.
- **(iii)** `src/flow_conditions.py` reproduces every number in the table above; data are cached
  in `data/flow/`, output in `docs/logs/flow_conditions.{txt,csv}` and `figures/table_flow.tex`
  (new Table 1 in the manuscript). Discharge is given in m3/s (428 cfs = 12.1, 257 = 7.3,
  median 160 = 4.5, 20.5 = 0.58).
- **(iv)** Cited `lombard2021` (read in full) and `burns1998` (read in full) in place of
  `miller2014`. The package is cited as `xie2024` only: its abstract and code-availability
  statement were read (the rest is paywalled) and name the package. **Xie et al. 2020 was not
  cited**, because neither its abstract nor its text could be opened. Add it only after reading it.
- **Citation share:** 37 references cited, 12 from 2022-2026 = 32%. (The plan's 45 and 48 were
  miscounts; before this round it was 35 cited, 11 recent.)
- **(v)** Results are 3.1 An abrupt step at a fault, 3.2 Persistence at baseflow, 3.3 A chloride
  signature; Discussion 4.1 follows the same order. Interpretation moved from Results to 4.1.
- **(i)** `wappingers.min_print_font` raises every label to at least 8 pt at the printed width.
  Printed widths changed: Site 1 0.8, Site 3 and chloride full text width. Change-point panels
  label zones by number only; the basemap credit is one line.
- **(ii)** The junction sentence points to Figure 5 (change points); the chloride transect is
  Figure 6. Checked in both PDFs.
- **Not done:** the three Word files were not regenerated.

## After independent review (2026-12-23)

An Opus reviewer checked the revision against comments (i)-(v) and for readability. Fixed afterwards:

- Highlighted PDF no longer lists Miller 2014: `src/build_diff.py` prints the struck-out citation as its round-1 number "[35]", so reference numbers match the clean PDF.
- Figure 3: Contrast B label moved off the Zone 2-1 survey points. Figures 2-4: basemap credit on a white box, survey path dashed and named in the legend; Figure 4 zone labels moved clear of the Contrast D box and of an inset point.
- Discussion 4.1: the Contrast D sentence no longer says conductance "fell steadily through this boundary" (it is 1.7 µS/cm higher just below it, within instrument accuracy). The "no prediction supported" verdict moved to the section opening.
- Methods 2.2: baseflow, quickflow and recession defined; seasonal percentiles for Site 3 (95th, 85th) stated; neighbouring gauges reported for the chloride day; the three conditions are stated to be a judgment, not fixed thresholds (author may wish to set thresholds).
- Results 3.2 shortened and opens by calling Site 3 a partial test. Prediction 2 in the Introduction now says "late summer" for the Lombard citation.
