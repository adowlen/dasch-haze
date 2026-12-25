# Checking dates against plate numbers

Each Harvard camera numbered its plates in order, so dates should rise with plate number. This looks for places where they don't. It uses no stars and no images.

**Checked:** 389,799 scanned plates with a date, 90.8% of the 429,274 in DR7. The rest were not reached by the sky grid used to collect dates.

## What turned up: 313 plates with a likely fix (`wrong_dates.csv`)

| Pattern | Plates | Why it looks wrong |
|---|---|---|
| January 1917 block | 108 | See [star clocks](../star-clocks/README.md) |
| Year climbs by one per plate | 76 | Same day and month on consecutive plates, while the year counts up. Plates i23577 to i23596 run from 1899 to 1918 |
| Year out of step with neighbours | 95 | Changing only the year puts the plate back between its neighbours |
| Julian day off by a round number | 34 | Camera "a" only. Off by about 100, 1,000 or 10,000 days, as one wrong digit would do |

- **Chance.** Of 559 out-of-order plates with close neighbours, 194 are put right by changing only the year. About 5 would be by chance.
- **The climbing years look like a spreadsheet fill**, where dragging a date down a column counts up instead of copying. That is an inference, not something the records state.
- **Camera "a".** As archived, 19 of the 34 plates would have been taken with the target below 10 degrees or in a sky that was not dark. As corrected, none would.

## Jackets (`jackets.csv`)

- Four picked by hand: all four support the correction.
- Eleven drawn at random from different groups: six support it, one is mixed, and four can't settle it (three not photographed, one with no year).
- The mixed one is ac06265. Its written date says 1915, like the archive, but the Julian day on the same jacket and the plate number both say 1905. So some errors were made when the plate was filed, not later.
- None of these readings were blind. The author later read 22 more jackets himself, camera "a" included, and all 22 agreed with the lists: see [author-review](author-review/result.md).

## Limits

- Only errors of more than 25 days are caught. One-day errors need the star clocks.
- Another 397 plates are out of order with no fix offered. Some will be wrong dates. Others may be plates numbered out of sequence.
- Cameras dny, h and me were left out because too many of their plates are out of order for the test to mean much.
- These are proposals, not confirmed corrections. The proposed day can be off by one.

## Running it

`python3 download_dates.py 8 5` collects dates through DASCH's public API (about 35 minutes), then `python3 check_numbers.py db.pkl`. That alone covers 381,180 plates and gives 306 of the 313. The full run adds plates from the star-clocks work: `python3 check_numbers.py db.pkl plates.pkl`.
