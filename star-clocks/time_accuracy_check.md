# Do DASCH's own date accuracies flag the suspect plates? (Dec 25)

DASCH gives each light curve point an estimated uncertainty on its time (`time_accuracy`), based on consistency checks of the logbook entries. An AI referee asked whether the 313 plates already carry a poor value. **They don't.**

- 205 of the 313 plates appear in light curves already on disk. 143 of those have a value; it isn't given for nondetections.
- Their median is 0.0007 day, about 1 minute, the same as for 164,625 other plates with a value.
- Only 5 of the 205 (2.4%) carry a value worse than half a day, against 0.7% of all plates.

So a user who filters on this column would keep nearly all of these plates. The other 108 plates were not looked up.
