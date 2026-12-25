# Likely wrong dates and other data problems in the DASCH archive of Harvard plates

**Alex Dowlen** (ORCID: [0009-0007-3594-0288](https://orcid.org/0009-0007-3594-0288))

*Report, version 1.0, 25 December 2026. **Not peer reviewed, and no astronomer has checked it.** AI assistants did most of the work, as Section 6 explains. Anyone is welcome to use, check, correct or build on it. The text and results are under CC BY 4.0, which asks only for a credit to the source.*

## Abstract

DASCH has digitized Harvard’s photographic plates into a century of light curves. While searching them, we found five data problems that can imitate or hide a real change in a star.

The most important is wrong dates. We checked the dates of 389,799 plates against their plate numbers, and 313 look wrong, each with a proposed correction. The evidence is strong for 108 of these: plates archived as January 1917 that were taken in January 1918. Plate numbers, overlapping exposures, handwritten plate jackets and periodic variable stars all support that. The other 205 are probable. DASCH’s own date uncertainties do not flag these plates.

We also describe plates that list almost no stars in part of a field, rows that never hold a detection, catalog entries that follow the wrong star, and one false fade caused by plates that are not blue-sensitive. We give lists and simple precautions. DASCH has not confirmed our corrections.

## 1. Introduction

DASCH (Digital Access to a Sky Century @ Harvard) has scanned 429,274 glass plates taken between about 1880 and 1990. Its Data Release 7 (DR7) contains light curves for 252,458,490 catalog sources (Grindlay et al. 2012; Williams 2025). Laycock et al. (2010) and Tang et al. (2013) describe the photometry.

The plates are the only record of much of the sky over that century. Anyone who uses them to look for rare events depends on two things: that each plate’s date is right, and that a missing star was really missing. We met cases where one or the other fails.

DASCH’s own pages already warn of missing light-curve points, split sources, blends, plate defects and differing emulsions, and say that logbook dates can contain copying errors. Its known-issues page does not mention wrong dates. We add counts and lists (Table 1). DASCH may already know of these cases. We emailed DASCH about wrong dates before writing this report and had no reply by 25 December 2026.

The problems in Sections 3 and 4 came up in a search for stars that faded or vanished. That search used 8,803 catalog entries of magnitude 10 to 14, in 57 fields more than 20 degrees from the Galactic plane, and is described in a [companion report](https://github.com/adowlen/dasch-pilot/blob/main/REPORT.md).

**Table 1. The five problems**

| Problem | Extent found | What we suggest |
| --- | --- | --- |
| Likely wrong plate dates | 313 of 389,799 plates checked | Skip, or correct and say so |
| Plates blind to part of a field | 638 of 80,535 field-plate records | Leave out the listed records |
| Solution number of 1 or more | No detection in 21,648 rows | Drop these rows |
| Displaced catalog entries | 34 of 8,803 | Skip if over 12 arcsec from the catalog place |
| Plates that are not blue-sensitive | One star false by about 0.6 mag | Use color terms from -0.6 to 0.6 only |

## 2. Plates with likely wrong dates

### 2.1 The check

Each Harvard camera numbered its plates in order, so dates should rise with plate number. We collected dates for 389,799 plates, 90.8% of those scanned, and looked for plates out of step with their neighbors. We left out three cameras (dny, h and me), because too many of their plates are out of order for the test to mean much.

For 313 plates the date looks wrong and a specific correction fits (Table 2). Another 397 plates are out of order with no correction offered. Errors under 25 days are not caught by this check.

**Table 2. The 313 plates**

| Pattern | Plates | Strength of evidence |
| --- | --- | --- |
| Logged January 1917, taken January 1918 (camera “ac”) | 108 | Strong: four kinds agree |
| Year out of step with neighboring plates | 95 | Probable |
| Year climbs by one on each consecutive plate | 76 | Probable |
| Julian day off by a round number (camera “a”) | 34 | Probable; few plate jackets were photographed |

### 2.2 January 1917 was really January 1918

This block covers every dated plate from ac19632 to ac19751 except two, ac19718 and ac19749, which the archive already dates to 1918. Four kinds of evidence agree.

- **Plate numbers.** The block sits between plates of December 1917 and February 1918 (Figure 1). The genuine January 1917 plates are numbered ac18385 to ac18498.
- **One camera in two places.** By the archive’s dates, 38 of the 108 were exposed at the same time as a genuine January 1917 plate from the same camera. Genuine plates never overlap each other, and neither do plates in the block.
- **Plate jackets.** All 21 paper jackets read for the block carry 1918 dates. AI models read 13, ten of them knowing what to look for. The author read the other eight, mixed with four genuine January 1917 plates and with the plate numbers hidden (Section 2.3). The jackets of the plates just outside the block agree with the archive.
- **Variable stars.** Stars that brighten and fade on a fixed rhythm act as clocks. They prefer 1918 for 91 of the 96 plates they can score.

One pair is quick to check. The archive has [ac18468](https://starglass.cfa.harvard.edu/plate/ac18468) and [ac19728](https://starglass.cfa.harvard.edu/plate/ac19728) taken 5 minutes apart on 23 January 1917 (Universal Time), 30 degrees apart in the sky. Their jackets read 22 January 1917 and 22 January 1918.

![Exposure date against plate number for camera ac. The 108 plates sit a year below the line as archived and on it when moved one year later.](star-clocks/report_figure1.png)

**Figure 1.** The 108 plates fall into line when moved one year later. Dates of plates ac18100 to ac20250, one point per plate. Squares: the 108 plates at their archived dates. Triangles: the same plates with one year added. Circles: the other 2,036 dated plates from this camera.

### 2.3 The other 205

These are less certain. The main general support is numerical: of 559 out-of-order plates with close neighbors, changing only the year puts 194 back in order, where about 5 would be expected by chance.

- **Jackets.** The author read ten, drawn at random from plates with a jacket photo, and all ten support the correction. AI models had earlier read eleven others drawn at random: six support the correction, one is mixed and four cannot settle it. Three of those four had no photograph, and the fourth had no year. The mixed one, ac06265, has 1915 written as its date, but its Julian day and plate number both say 1905.
- **Climbing years.** Plates i23577 to i23596 have the same day and month but run from 1899 to 1918, one year per plate. This looks like a date dragged down a spreadsheet column. That is our inference; the records do not say so.
- **Camera “a”.** As archived, 19 of the 34 plates would have been taken with the target below 10 degrees altitude or under a sky that was not dark. As corrected, none would.

The author’s test covered 22 jackets, under rules published before any of the photos was opened: eight from the January 1917 block, these ten, and four genuine January 1917 plates as a check. Plate numbers were cropped out. All 18 corrected plates carry our proposed date, and all four check plates carry the archive’s. With no failures in ten, up to about 26% of the 205 corrections could still be wrong (95% confidence). The proposed day can also be off by one.

### 2.4 Dates about one day off

Plate numbers cannot catch small errors, so we used the variable stars there too. Our first two versions of this method failed their preset checks. The first tried to date any plate with eight clock stars and failed all four of its marks. The second needed two sets of stars to agree on a new date: 80% agreement was required, and it reached 43%.

The third looked only for errors of one day, a pattern we had noticed in the second. It fixed a list of 61 plates first, then tested them with stars not used before. The new stars preferred the new date for 58 of the 60 plates that could be judged, against a required 80%.

This claim is still weaker than the 1917 one. On harder comparison plates, the same test preferred a one-day shift about 28% to 32% of the time. A separate AI review estimated that about 3 of the 61 are false. It would also drop one plate from the list, and found three that are off by 0.9 to 1.2 days, not exactly one. We suggest flagging these plates, not correcting them.

Some of the errors look systematic. Eight of the 61 were logged just after 12:00 Universal Time from 1949 to 1951, when the Julian day number changes. Among 49 plates logged at that hour from 1949 to 1954 with enough stars to test, 16 strongly prefer the next day, against 29 of 1,344 at other hours. Those may be date-conversion slips, not logbook errors. Checking the conversion step could settle many at once.

### 2.5 The archive’s own uncertainties do not flag them

DASCH gives each detection an estimated uncertainty on its time, the time\_accuracy column, based on consistency checks of the logbook entries. We looked up 205 of the 313 plates in light curves we already held, and 143 have a value. Their median is about one minute, the same as for other plates. Only 5 of the 205 have an uncertainty above half a day. A user who filters on this column would keep nearly all of the plates listed here.

## 3. Plates blind to part of a field

Some plates list almost none of the stars they should show in part of a field. A user who counts non-detections would take each of those stars for faint or gone.

For each field and plate, we took stars at least 1.5 mag brighter than the plate’s listed limit and worked out how many should be listed, from each star’s usual record on that camera. We call a field-plate record blind when at least 5 stars were expected and at most 10% are listed. This is the second version of the method. After the first run we left blind plates out when working out the usual record, which raised the count from 622 to 638.

In 38 fields, 638 of 80,535 testable records are blind (0.79%), on 570 plates. Shuffled data gave 0.25 blind records per run.

- **They matter more than their number suggests.** Blind records hold 35% of all missing records for stars that should have been seen.
- **They are patches, not dead plates.** Of the 480 that are not extra solutions (Section 4.1), 452 come from plates that cover only part of the field. The blind rate is 2.2% there, and 0.05% where the plate covers the whole field. Of 222 that could be tested in another field, 214 looked normal there.
- **The cause is unknown.** We viewed only five of these plates, all in one field, and they showed no stars there. DASCH notes that catalog matching can fail for a plate, which would look like this for the rest.

Anyone counting non-detections should check whether other stars are missing from the same plate. In our own search, removing blind records moved the share of simulated fades caught only from 68.8% to 68.9%. Four flagged stars went away and one, a false alarm, appeared.

## 4. Rows, entries and colors that mislead

### 4.1 Solution numbers

One plate can have several astrometric solutions, numbered from 0. In our data, rows numbered 1 or more never held a detection: none in 21,648 rows on 183 plates, and none in 4,776 rows for 1,200 other stars. Solution 0 gave 1.8 million detections in 3.7 million rows.

Left in, the higher-numbered rows look like non-detections. This may be how the archive is meant to work, but we did not find it stated. We do not know whether it holds across all of DR7.

### 4.2 Displaced catalog entries

Some catalog entries collect detections of a star at a different position. That can count one star twice and create false gaps. In our sample, 34 of 8,803 entries lie more than 12 arcsec (up to 39.7) from the median position of their detections. Nineteen of the 57 fields were only partly checked, so about 10 more may remain. One of the 34 is a real, fast-moving star whose motion the catalog lacks.

### 4.3 Plates that are not blue-sensitive

DASCH gives each plate a color term, near 0 for blue-sensitive plates and near -1 or below for red- and yellow-sensitive ones, and advises users to work from it. Here is what can happen otherwise.

The star T936703801 appeared to fade by typically 0.5 to 0.8 mag in 1952 and 1953. Three cameras agreed, and comparison stars on the same plates, including red ones, were normal. But all 18 plates that showed the fade had color terms from -0.93 to -1.57. On other red and yellow plates from 1917 to 1984 the star also reads about 0.6 mag faint, and on about 5,000 blue plates it reads normal.

The fault probably lies in this star’s own catalog color or magnitude, so comparison stars did not reveal it. We now use only plates with a color term between -0.6 and 0.6. The cut is our choice; it admits some plates that DASCH calls yellow, whose range starts at -0.53.

## 5. Advice, and limits of this work

For anyone using DASCH light curves to look for change:

1. Check plate dates against our list before trusting an event that rests on a few plates.
2. Before reading a missing star as faint, check that similar stars nearby were seen on the same plate.
3. Drop rows with a solution number of 1 or more.
4. Compare each entry’s catalog place with the median position of its detections.
5. Use only blue-sensitive plates for blue magnitudes, or treat each color type separately.

What we could not do:

- **Confirm the dates.** Our corrections are proposals. A jacket can repeat a logbook’s mistake. We have not traced the cause of each error.
- **Read the jackets blind.** Most of those read by AI models were read knowing what to look for. The author did not know which plates he was reading, but he knew of the 1917 claim.
- **Cover everything.** We checked dates for 90.8% of scanned plates. Sections 3 and 4 rest on a sample of fields away from the Galactic plane, so the rates may differ elsewhere.
- **Rerun our own search.** We adopted the color cut after our search for fades was finished, and have not repeated the search with it.

## 6. How the work was done

AI assistants, directed by Alex Dowlen, produced the analysis code, the plate viewing, most of the jacket readings and most of the text. The two main assistants were Claude Opus 5.6 (Anthropic) and Muse Wonder (Meta). Claude’s thinking level was “high” when its session settings were checked on 24 December 2026; its earlier settings were not logged. Muse Wonder’s app shows no thinking-level setting, and none was logged.

The author set the direction and read 22 plate jackets himself (Section 2.3). He did not view plates for this report. From the afternoon of 23 December 2026 he let the assistants act on their own recommendations, which covers the rules on solution numbers, blind plates and color terms.

A separate AI agent was asked to break the date claims. It could not weaken the January 1917 claim, and it weakened the one-day claim, as Section 2.4 says. These checks are not fully independent, because AI systems can share blind spots. No astronomer has reviewed this work. Nearly all of it was done from 21 to 25 December 2026.

Alex Dowlen is responsible for the content, including any errors. The AI systems are not authors.

## 7. Data and code

- Evidence for the wrong dates, with the full lists: https://github.com/adowlen/dasch-haze
- Lists of blind plates and displaced entries, and the search code: https://github.com/adowlen/dasch-pilot
- Light curves and plate images: https://dasch.cfa.harvard.edu/dr7/

The code is released under the MIT license, and our results and write-ups under Creative Commons Attribution 4.0. DASCH’s own data and plate images are not covered by these licenses.

## Acknowledgments

This work uses data provided by Digital Access to a Sky Century @ Harvard (DASCH), which has been partially supported by NSF grants AST-0407380, AST-0909073, and AST-1313370. Work on DASCH Data Release 7 received support from the Smithsonian American Women’s History Initiative Pool.

This research was made possible through the use of the AAVSO Photometric All-Sky Survey (APASS; Henden et al. 2018), funded by the Robert Martin Ayers Sciences Fund and NSF AST-1412587. The variable stars used as clocks come from the General Catalogue of Variable Stars (Samus’ et al. 2017), as packaged by the Stellarium project, with positions from the HYG database.

## References

- DASCH DR7 documentation: known issues (https://dasch.cfa.harvard.edu/dr7/ki), color terms (https://dasch.cfa.harvard.edu/dr7/colorterms), exposure columns (https://dasch.cfa.harvard.edu/dr7/exposurelist-columns), light curve columns (https://dasch.cfa.harvard.edu/dr7/lightcurve-columns)
- Grindlay, J., Tang, S., Los, E., & Servillat, M. 2012, Proc. IAU Symp. 285, 29. doi:10.1017/S1743921312000166
- Henden, A. A., Levine, S., Terrell, D., et al. 2018, AAS Meeting 232, 223.06
- Laycock, S., Tang, S., Grindlay, J., et al. 2010, AJ, 140, 1062. doi:10.1088/0004-6256/140/4/1062
- Samus’, N. N., Kazarovets, E. V., Durlevich, O. V., et al. 2017, Astronomy Reports, 61, 80. doi:10.1134/S1063772917010085
- Tang, S., Grindlay, J., Los, E., & Servillat, M. 2013, PASP, 125, 857. doi:10.1086/671760
- Williams, P. K. G. 2025, arXiv:2501.12977
