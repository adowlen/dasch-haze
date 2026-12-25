# Star clocks: finding wrong dates in the Harvard plate archive

Stars that brighten and fade on a fixed rhythm are clocks. If the date written for a plate is wrong, its variable stars will be at the wrong point in their cycles. This project uses about 1,500 such stars to check the recorded dates of Harvard's photographic plates.

A position check cannot do this. Until 1953 Harvard logged times by the stars (sidereal time), so a plate with a wrong date can still have every star in the right place.

## Main results

**1. A block of plates logged as January 1917 was taken in January 1918.** 108 plates, ac19632 to ac19751 (every dated plate in that range except ac19718 and ac19749, which the archive already has as 1918). An earlier version said 96: those are the ones with enough star data to score.
- **Plate numbers.** They fall between December 1917 and February 1918. The genuine January 1917 plates are ac18385 to ac18498. With the block moved to 1918, ac19622 to ac19761 run in perfect time order.
- **One camera in two places.** Taking the archive's dates as true, 38 of the 108 were exposed at the same time as a genuine January 1917 plate from the same camera (60 overlaps of 10 minutes or more). Genuine plates never overlap each other, and neither do block plates. `block_check.py` repeats this with no stars involved.
- **Jackets.** 21 of 21 read are dated 1918 by hand. The author read eight of them without being told which plates they were ([result](../number-check/author-review/result.md)). AI models read the other 13: the first and last plates of the block, all five that the stars could not decide, and six others. Three were read blind in round 3; the other ten were read later, knowing what to look for. On ac19652 the year is clear but the written day is one earlier than the archive's night.
- **Stars.** They prefer 1918 for 91 of the 96 they can score.
- **Edges.** The jackets of ac19631 and ac19752, just outside the block, agree with the archive. So do those of ac19718 and ac19749 inside it.

A quick pair to check: the archive has [ac18468](https://starglass.cfa.harvard.edu/plate/ac18468) and [ac19728](https://starglass.cfa.harvard.edu/plate/ac19728) taken 5 minutes apart on 23 January 1917 (UT), 30 degrees apart in the sky. Their jackets read Jan. 22, 1917 and Jan. 22, 1918.

`block_1917.csv` lists all 108 with the evidence for each.

**2. Dozens of other plates are dated about one day off.** 61 were frozen as suspects before new stars were downloaded.
- New stars prefer the new date for 58 of the 60 that could be judged.
- Ten jackets were read by a reader not told which plates were suspects. Eight carry the star clocks' date, two carry the archive's. All ten comparison jackets carry the archive's date.

**3. One example from outside the tests:** plate ai40444 is archived as September 1941. The clocks gave Julian day 2432079.6. Its jacket reads "Sept 15-16, 1946" and "2432079".

![Result](star_clocks_result.png)

`proposed_corrections.csv` lists every plate scored with stars, with its archive date, proposed date, evidence and doubts. These are proposals, not confirmed corrections. For one-day plates the score comes from the new stars only; for the 1917 block it combines all three teams.

## How it got here, including what failed

| Round | Question | Outcome |
|---|---|---|
| 1 (`pass_marks.md`, `round1.md`) | Can any plate with 8 clocks be checked to the day? | Failed all four marks. Eight clocks are too few |
| 2 (`round2_marks.md`, `round3_marks.md`) | When one team of stars rejects a date, does another team agree? | Failed: 43% agreed, 80% needed |
| 3 (`round3_marks.md`) | For one-day errors only, on a frozen list, does a brand new team agree? | Passed: 96.7% (80% needed), comparison plates 7.2% (10% allowed), 1917 block score 140 (10 needed) |

The one-day pattern was noticed after round 2 failed. That is why round 3 used a frozen list and stars nobody had used.

## Adversarial review

A separate AI reviewer tried to disprove both claims. The 1917 claim survived. The one-day claim was judged weakened but not disproved. See `adversarial_review.md`. Main points:

- The comparison plates were too easy. On harder ones, the third team prefers a one-day shift about 28% to 32% of the time. The preset 10% limit would fail against those, though some of them may be real errors.
- It estimates that about 3 of the 61 are false, with an upper limit of 15%.
- Three plates are wrong by about 0.9 to 1.2 days, not exactly one. One plate should come off the list, and two are unproven.
- Many errors look systematic, which points to how dates were converted, not to separate slips by observers.

## Limits

- Few plates can be checked alone. About 5% of exposures are in groups where the method would catch a one-day error at least half the time.
- The reviewer's rough extrapolation is about 1,000 one-day errors across the archive. Treat it as an order of magnitude.
- A jacket can repeat a logbook's mistake, or be right where the database is wrong. The cause of each error has not been traced.
- It is not known whether DASCH is already aware of these plates. Its known-issues page did not mention wrong dates when checked in December 2026, and DASCH has its own date checks. The 1917 block can be found from plate numbers alone, so the star clocks were how it was noticed here, not the only way to see it. No published use of variable stars to audit an archive's dates to the day was found, but a search cannot prove there is none.

## Running it

Variable stars come from the General Catalogue of Variable Stars as packaged by Stellarium, and positions from the HYG database. Fetch `gcvs_hip.dat` (Stellarium v0.22.2, `stars/default/gcvs_hip_part.dat`), `gcvs_new.cat` (Stellarium master, `stars/hip_gaia3/gcvs.cat`) and `hyg.dat` (astronexus/HYG-Database, `hyg/CURRENT/hygdata_v41.csv`). Then run, in order: `pick_teams_ab.py`, `get.py 4 520`, `run_all.py`, `judge.py`, `run_half.py`, `judge2.py`, `freeze.py`, `pick_team3.py`, `get3.py 4 520`, `run3.py`, `judge3.py`. Needs numpy, pandas and astropy-healpix, and about 15 minutes. `jackets_check.py` holds the blind reader's transcriptions.
