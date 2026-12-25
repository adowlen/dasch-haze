# Experiments on the Harvard plate archive (DASCH)

**Start here: [REPORT.md](REPORT.md)**, a plain report on 313 plates with likely wrong dates and four other data problems. Free to use; not peer reviewed.

1. **[Star clocks](star-clocks/README.md): found wrong dates in the archive.** Variable stars used as clocks led to a block of 108 plates logged as January 1917 that were taken in January 1918, and flag dozens of others as about one day off. Handwritten jackets back all 13 of the block plates checked and 8 of 10 one-day suspects.
2. **[Plate-number check](number-check/README.md): found the same kind of errors across the archive.** Dates should rise with plate number. Across 389,799 plates, 313 have a likely wrong date and a proposed fix, including the 108 above.
3. **Starlight as a haze meter: closed as a negative result.** Described below.

---

## Starlight as a haze meter

Can century-old photographs of the night sky record volcanic haze in Earth's air?

Stars near the horizon shine through more air, so they look dimmer. Haze makes that dimming steeper. One wide photographic plate captures high and low stars together, so each plate can act as a haze reading. The DASCH project normally corrects this effect away. This project tries to measure it.

**Status: closed as a negative result.** The method did not meet its own pass marks. The 1912 Katmai test was inconclusive, and a later check showed that about half of what the method read on the 1980s plates came from plate background, not air. Correcting for that made the readings steady but still too high to pass, so the well-measured 1982 eruption was never opened. See `phase3.md`.

## Result of the Katmai test

**Later finding:** this test did not correct for plate background, so its excess should not be read as volcanic haze.

Pass and fail rules were fixed in `locked_plan.txt` before any 1912 result was seen.

| Test | Excess dimming (mag/airmass) | Compared with normal year-to-year noise | Outcome |
|---|---|---|---|
| Main: Jul 1912 to Jun 1913 | 0.136 | 2.0 times (2.5 needed) | Inconclusive |
| Second: Jul to Dec 1912, camera weights as written in the plan | 0.127 | 2.0 times (2.5 needed) | Inconclusive |
| Second: Jul to Dec 1912, camera weights recomputed by the code | 0.144 | 2.6 times | Not counted, see below |

![Haze by year](katmai_1912_result.png)

For the result: both camera sets read high in 1912, 1912 is above all 12 quiet years tested, and the rise begins after June 1912, not before.

Against it: the excess does not fade. It is 0.136 for 1912, 0.183 for 1913 and 0.118 for 1914. Volcanic haze should shrink over one to two years.

## Correction

`haze_test.py` recalculates the camera weights for the second test. The locked plan gave only one set of weights and did not mention recalculating them. With the recalculated weights the second test passes; with the written ones it does not. The written plan is what counts, so it is reported as inconclusive. The script is unchanged so that it matches what was reviewed.

## Adversarial review

A separate AI reviewer was asked to disprove the result with its own calculations. Its verdict was "seriously weakened". See `adversarial_review.md`. Most damaging findings:

1. The excess does not fade as volcanic haze should.
2. The second test's pass depended on undocumented weights.
3. Both camera sets show changes in image quality or plate pattern around 1912, so a camera change could imitate haze.
4. One camera set has no usable plates from mid-September 1912 to the end of January 1913.

An AI reviewer can share the blind spots of the AI that did the work. This is not a substitute for review by an atmospheric scientist or a plate expert.

## Files

- `dasch_download.py` downloads the star data from DASCH (about 25 minutes, 230 MB after trimming). Run `fields` first, then `stars`, repeating until none are left. For phase 2, run `faintfields`, then `faintstars`; for phase 3, `faintbg`.
- `haze_test.py` runs the test: `python3 haze_test.py DATA_DIR` (about 30 seconds; needs numpy, pandas, scipy).
- `after_katmai.py` compares the two weightings and computes 1913 and 1914.
- `phase2.md`, `chichon_test.py` and `phase2_checks.py` cover the 1982 El Chichon work.
- `phase3_gates.md`, `phase3.md` and `phase3_background.py` cover the final attempt. The gates were published first.
- `locked_plan.txt` holds the rules, written before 1912 was opened.
- `adversarial_review.md` is the reviewer's report.

The star data is not included because it is too large for GitHub. The light curve file used here has a sha256 that begins `ff41e226c164`.

## Known limits

- Artificial haze added to real plates is recovered at about 80% strength.
- Given the real noise, a haze optical depth of 0.1 would pass the main test only about 12% of the time. An early simulation was too optimistic because it assumed steadier plates.
- The reviewer looked at the years after the 1902 eruptions as part of its checks, so a future 1902 test on camera set AC would not be fully blind.

## Data and credit

Data come from DASCH Data Release 7, Harvard College Observatory. See https://dasch.cfa.harvard.edu/citing/ for how to cite and acknowledge it. DASCH's citation page does not state a data licence.

Analysis code and text were produced with Claude (Anthropic), directed by Alex Dowlen.

## License

Copyright 2026 Alex Dowlen.

- **Code** (scripts and programs): [MIT](LICENSE). Use it for anything; keep the copyright notice.
- **Our results and write-ups** (tables, figures, notes and reports we made): [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0.txt). Use them for anything; credit Alex Dowlen, link to this repository, and say if you changed them.

**Not ours to license:** plate data, dates and pictures from DASCH (Harvard College Observatory), and data from other sources named in the write-ups. Those stay under their owners' terms. For DASCH, see its [citation page](https://dasch.cfa.harvard.edu/citing/).
