# Phase 3 result: failed one of four pass marks

**Outcome: the volcano test is dropped under the rule set in `phase3_gates.md`. El Chichon (1982.25 to 1986.5) was never opened.**

Correcting for plate background fixed most of the problem. Best of the four corrected versions (`mag_iso`, background level):

| Pass mark | Needed | Before the fix | After the fix | Result |
|---|---|---|---|---|
| 1. Artificial haze comes back | 90% to 110% | 100%, 101% | 104%, 97% | Pass |
| 2. Reading in every quiet season | 0.2 to 0.7 | 1.43 to 1.95 | 0.82 to 0.94 | **Fail** |
| 3. Directions agree within | 0.15 | 0.37, 0.39 | 0.15, 0.05 | Pass, just |
| 4. Quiet-year noise | 0.07 or less | 0.199 | 0.045 | Pass |

Units are mag/airmass. East is left out of mark 3 because it has fewer than 100 plates.

![Readings before and after the fix](phase3_result.png)

## All versions tried

| Brightness measure | Background term | Mark 1 | Mark 2 | Mark 3 | Mark 4 |
|---|---|---|---|---|---|
| mag_iso | level | Pass | Fail | Pass | Pass |
| mag_iso | level and brightness | Pass | Fail | Fail | Pass |
| mag_aper | level | Fail | Fail | Fail | Fail |
| mag_aper | level and brightness | Fail | Fail | Fail | Fail |

Full numbers are in `phase3_output.txt`. The script is `phase3_background.py`.

## What was learned

- Without a background correction, about half of the dimming toward the horizon, and most of its change from year to year, came from how dark the plate is around the stars, not from haze. The likely source is sky glow, though this was not proven.
- The Katmai analysis had no such correction. Its excess of 0.136 should not be read as evidence of volcanic haze.
- After the correction the camera gives a steady reading, about twice what clean air should give. Something else still adds to it.

## If anyone picks this up again

Mark 2 used a general figure for clean air, not one measured at Oak Ridge. A steady offset might not matter when comparing one year with another. That is an argument for a new plan, not a reason to pass this one. A fair restart would need:

1. A pass range for mark 2 taken from published extinction measurements near the site, chosen without looking at 1982.
2. A new locked plan, stating openly that this one failed.
3. The 1982 data kept closed until then. It is still unopened.
