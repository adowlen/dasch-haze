# Adversarial review of star clocks

Written by a separate AI reviewer that did not do the original work and was asked to disprove it by computing. It did not see the jackets. Lightly edited for layout. An AI reviewer can share the blind spots of the AI that did the work.

## Verdicts

1. One-day errors: **weakened, not disproved.** The effect is real. The 13 of 180 control rate is flattering, 3 of the 61 are not one-day errors, and at least 11 look like systematic archive errors.
2. AC January 1917 is really 1918: **survives.** "I could not dent it."

## Attacks

| Attack | Found | Hurts? |
|---|---|---|
| Reproduce | 58/60 and 13/180 exactly (one control is duplicated) | No |
| Leakage | Third team retrained without any plate within 5 days of a suspect or control: 58/60, controls 15/179 | No |
| Shared stars | No shared names or catalogue numbers; nearest pair 238 arcsec apart | No |
| Other shifts, same suspects | Opposite day 26/60; sampled shifts of 2 to 20 days 23 to 36/60, against 58/60 | No |
| Rank of the claimed shift among 491 | Third team alone: first for 36/60, top ten for 49. All teams: first for 59/61 | No |
| Bad photometry | Median fit at new date -0.40, controls -0.48, suspects at old date -1.19 | No |
| Harder controls: 184 plates rejected at a random shift with the other team disagreeing | Third team prefers a one-day shift in 27.7% per offered shift, 32.1% when the other teams pick the sign | **Yes.** The preset 10% mark fails here. Some of these may be real date errors |
| Exactly one day? | Stacked peak 0.9987 days (95% 0.996 to 1.001). Half-day and hour-scale errors are excluded for the group. Sidereal and solar day are barely separable | No, except 3 plates |
| Nights | 61 plates are 48 nights; 46 of 47 testable nights favour the new date | No |
| Unlisted plates on the same nights | 49 of 61 suspects have at least one agreeing strongly (background 0.6%) | Helps |
| Plate numbering | Whole-night test: 18 favour new, 4 written, 39 tie. Single-plate test: 17 new, 27 written, probably because whole nights moved together | Mixed |
| Multiple looks | The freeze rule gives 61 plates at one day, against 0.24 per shift on average at 2 to 200 days. The third team was untouched | No |

Nights where different cameras agree on the new date (listed plus unlisted plates): 1936-08-20 (AC, RL, AI, RH; six other series logged that date disagree), 1949-11-25 and 1949-12-18 (AI, KB), 1950-01-22 and 1950-01-23 (AI, KA), 1950-10-18 (FA, KA), 1951-01-14 (FA, KA, KH), 1951-01-15 (FA, KA), 1966-07-21 (DNB, DNY), 1967-06-02 and 1977-05-17 (DNB, DNR).

## The 1917 block

- 96 AC plates (19632 to 19748) are logged 2 to 31 January 1917. 91 prefer 1918.
- The five that do not are weak: 19697 (-0.4), 19727 (-2.1), 19728 (-1.1), 19729 (-0.1), 19732 (-3.6).
- Stacked score: 366 sidereal days +1307, 365 +54, 367 +80; next-best whole year +62.
- The 87 plates outside the frozen list give +932 on their own.
- Numbering alone agrees: 19631 is dated 1918-01-01, 19718 is 1918-01-21 and 19749 is 1918-01-31. AC numbers from 18385 already cover the real January 1917.

## Design faults

- `judge3.py` leaves every team-rejected plate out of the controls. This gives 7% where harder controls give about 30%.
- `run_all.py` tests whole sidereal days only, so errors of a day plus some hours are labelled "one day".

## False and missed cases

- About 5% false (roughly 3 of 61; 95% upper limit 15%), from the third team's two failures corrected for the hard-control rate.
- Average power to catch a one-day error is 6%. Only 4.8% of 200,770 exposures are in clock-count groups with at least 50% power.
- With more than 20 clocks, 45 were flagged and about 104 are implied, roughly 0.5% of plates, or about 1,000 archive-wide. This is a crude extrapolation.

## Strongest remaining alternative

Systematic date conversion, not isolated logbook slips:

- **Noon rollover.** 8 of the 61 are AI and FA plates from 1949 to 1951 logged just after 12:00 UT, when the Julian day changes. Of 49 such plates from 1949 to 1954 with 20 or more clocks, 16 strongly prefer the next day, against 29 of 1,344 at other hours.
- **DSB 1978.** 30 of 37 plates from April to July prefer the next day.

Safer wording: "archive dates wrong by about one day, partly in systematic groups."

## Plates to remove or reclassify

- **Remove** ai50007.
- **Date wrong, but not by exactly one day:** ai41473 (1.14 days), dnb7067 (1.18), fa6927 (-0.92).
- **Unproven:** ai43633, ak777 exposure 2.
- **Keep** ai44371 despite a third-team score of -3.2: only 5 clocks, and its neighbours and the numbering agree.

## Not checked

Jackets or logbooks; DASCH's conversion code; actual observing sites; whether these errors are already known; shifts beyond 3 days on a fine grid; plates without clock stars.
