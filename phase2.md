# Phase 2: known-answer test on El Chichon (1982)

**Outcome: stopped before opening 1982. The method failed its readiness checks.**

## Why the plan changed

The adversarial review suggested repeating the 1912 test on another northern Harvard camera with steady optics from 1911 to 1915. No such camera exists in this data set. The other series cover too little sky per plate, or start or stop too close to 1912.

El Chichon is a better check because its haze was measured at the time. Lidar at Garmisch-Partenkirchen gave an optical depth of 0.13 at 550 nm for December 1982 (Reiter et al. 1983, Geophysical Research Letters 10, abstract only). The Oak Ridge blue camera, series `dnb`, ran at one site with steady image quality from 1973 to 1988.

## What was checked, in quiet years only

| Check | Needed | Found |
|---|---|---|
| Artificial haze comes back | about 100% | 100% and 101%, after the plate-response model was corrected |
| Reading is physically sensible | about 0.3 to 0.4 mag/airmass | 1.4 to 2.0 |
| Quiet years are steady | well below the expected signal of 0.14 | 0.20 |
| Same reading in every compass direction | yes | no, see below |

The expected clean-air figure is a general one for blue light at low altitude, not a measurement from this site.

Reading (mag/airmass) by the direction the low side of the plate faces:

| Camera | Years | North | East | South | West |
|---|---|---|---|---|---|
| Oak Ridge dnb | 1976-82 | 1.70 | 2.09 | 1.36 | 1.33 |
| Oak Ridge dnb | 1986-89 | 1.44 | 1.45 | 1.05 | 1.20 |
| Cambridge AC | 1905-12 | 0.69 | 0.41 | 0.82 | 0.50 |
| Cambridge AC | 1915-22 | 0.71 | 0.72 | 0.77 | 0.52 |
| Cambridge AI | 1905-12 | 0.54 | 0.49 | 0.60 | 0.49 |
| Cambridge AI | 1915-22 | 0.56 | 0.60 | 0.71 | 0.51 |

Air should dim stars about equally in every direction. So the reading contains something other than air.

## What this means for the Katmai result

In the Cambridge cameras the reading differs by direction by up to 0.4 mag/airmass. The Katmai excess was 0.14. A change in where the cameras were pointed, or in whatever causes the direction effect, could be as large as the signal. This weakens the 1912 result further.

## Likely causes, not confirmed

- Sky glow from towns raises the background near the horizon and changes how star images are measured. The pattern does not simply point at Boston, so this is not the whole story.
- Uneven lens or plate effects that do not turn with the horizon.

## Mistakes caught along the way

- The first attempt used stars that are overexposed on the 1980s plates.
- The original plate-response model returned only 7% to 39% of artificial haze on this camera. The corrected model is in `phase2_checks.py`. The Katmai test used the original model, which returned about 80%.

## What would have to be true to continue

The reading must be physically sensible, and the same in every direction, before 1982 is opened. The most direct next step is to download the plate background value beside each star, which was not kept, and correct for it. If that fails, the idea should be dropped. 1982 to 1986 remains unopened, so it is still a fair test.
