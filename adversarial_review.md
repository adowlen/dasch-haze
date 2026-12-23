# Adversarial review of the Katmai 1912 result

Written by a separate AI reviewer that did not do the original work and was asked to disprove it. Findings 1 and 2 (no fading, weights) were then recomputed independently and confirmed. The other findings have not been rechecked.

**Verdict: seriously weakened as evidence for Katmai.** The 1912-13 excess could not be made to vanish, so "suggestive excess" stands. But it does not fade as volcanic haze should, and the second test's pass depends on camera weights the plan does not state.

Both headline numbers reproduce exactly (0.136, ratio 2.05; 0.144, ratio 2.56).

Units: event in mag/airmass; ratio = event divided by noise.

| Attack | Found | Hurts the claim? |
|---|---|---|
| Decay | Full year: 1912 0.136, 1913 0.183, 1914 0.118. Half year: 0.144, 0.261, 0.177. Half-year 1913 exceeds a 1-year decay by z = 3.7 (2-year decay: 2.8). Full year: only z = 2.0 and 1.4 | Yes, most |
| Second-test weights | With the plan's stated .329/.671: 0.127, noise 0.064, ratio 1.99. Below the 0.140 bar | Yes |
| AI optics | Median star width 8.6 px (April) to 5.3 (June 1912); response slope 1.19 to 0.93. The change falls between mid-May and 21 June, so it cannot be placed before or after 6 June. Event is 0.144 against pre-change years, 0.084 against 1915-17 | Yes |
| AC optics | Vertical plate gradient 0.06-0.13 (1909-11), then 0.34-0.48 (1912-15). Already 0.36 in Apr-Jun 1912 | Yes |
| AI coverage | No fitted plates 13 Sep 1912 to end Jan 1913. "Jul-Dec" is 55 plates on 22 nights, 24 Jul to 12 Sep. Dropping July: AI -0.016, combined ratio 1.52 | Yes |
| Do the cameras agree? | Quiet-year haze, AC against AI: r = -0.04 (placebo contrasts: 0.50). Same-night Spearman 0.11 over 2,107 nights | Yes |
| Sky-field mix | Field-adjusted: 0.104 (1.71) full, 0.114 (2.27) half | Somewhat |
| Adjusting for star width, shape, response slope | Rises to 0.184 (3.90) full, 0.211 (3.35) half | Attack failed |
| Rise before June 1912 | None: combined anomaly +0.014 (Q1), -0.014 (Q2), then +0.233 (Q3) | Attack failed; helps claim |
| 16 pipeline variants | Positive in 16 of 16. Ratio 1.73-3.09 full (3 of 16 reach 2.5), 1.92-4.67 half (13 of 16). 1913 beats 1912 in 12 of 16 full, 16 of 16 half | Mixed |
| Baseline choice | 8 choices: 1.52-2.66 full, 2.25-2.90 half | Mixed |
| Student-t setting | 2.00-2.14 full, 2.51-2.75 half | Attack failed |
| Leave out one month | 1.68-2.49 full, 1.52-3.97 half | Mixed |
| Night bootstrap | Negative 0% / 0.5%; reaches 2.5 in 17% / 56% (full / half) | Mixed |
| Peru control | -0.214 (ratio -1.33), opposite sign; its noise is 0.161, so low power | Attack failed |
| AC after the 1902 eruptions | +0.151, +0.098, +0.049 for 1902-04: fades as expected | Attack failed; helps method |
| Smoke or weather | Variation shared by both cameras: sd 0.056. Excess peaks in Jul-Sep, not the heating season | Ordinary variation unlikely, not excluded |

## Bugs

No sign, airmass or timing error. Star altitudes match an independent calculation to 0.0004 deg, and no 1912 plate falls in daylight.

- `haze_test.py` line 137 recomputes camera weights per window, so the second test uses AC .656 / AI .344. The plan states .329/.671 with no exception. The plan's second-test noise and maximum match the code's weights, so this looks like an undocumented choice, not a later change. It decides pass or not.
- Lines 57-67 fit two scans of one plate as if they were one (AC 7-23% of plates per season, AI 7-39%). Single-scan plates only: 0.156 (2.25) and 0.199 (3.33), so this does not create the signal.
- Lines 121-125 fit star offsets using 1912-14 plates. Quiet-only offsets: 0.135 and 0.142. No effect.

## Honest p-value

About 0.03 one-sided, plausible range 0.02-0.08. This tests "an excess exists", not "Katmai caused it", and uses the code's weights.

## Most likely non-volcanic explanation

A camera or optics change in 1912 lasting to about 1915. Both cameras' plate properties shift then, and haze stays high for the same years. This is circumstantial: adjusting for star width and response slope did not remove the excess.

## Best settling test

Run the locked statistic, with weights fixed in writing, on an independent northern plate series with no optics change during 1911-15. Require both a mid-1912 onset and a fade by 1914.

## Not checked

Observatory logbooks or emulsion records, other eruptions in 1913-14 that could prolong haze, contemporary sunlight records, a fitted clock error, and the 80% recovery of artificial haze.
