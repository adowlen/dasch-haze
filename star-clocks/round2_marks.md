# Star clocks, round 2: pass marks set in advance

Written before any half-sample score was computed. Round 1 failed (see `round1.md`), and its results shaped this design, so round 2 uses a test round 1 did not touch.

**Design:** the clock stars are split into two fixed teams by catalogue number (even and odd HIP). Each team scores every plate alone. Team A picks plates whose written date it rejects and names a new date. Team B, which had no part in that choice, is then asked whether it prefers A's date or the written date. Then the roles swap. If A's rejections were noise or bad plates, B should side with the written date.

A plate counts as rejected by a team if the best date beats the written one by 10 or more, and the team's stars fit about as well at the new date as stars usually do (mean log-likelihood per star no more than 0.5 below the typical value). The second condition removes plates that are simply bad.

Only plates where the other team has at least 5 clocks are judged.

1. **Independent agreement:** the other team prefers the new date over the written one in at least 80% of cases.
2. **Exact agreement:** the other team, choosing freely among 491 dates, names the same date (within 1 day) in at least 40% of cases. By chance this would be about 1%.
3. **Known-answer check:** for 2,000 in-order plates with 40 or more clocks that are given a random wrong date, the true date is recovered in at least 90%.

If all three pass, plates rejected with both teams in agreement form the candidate list, for logbook checks and adversarial review. If any fails, no list is claimed.
