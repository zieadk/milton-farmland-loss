# Rationality check of the raw final RF maps (Liu & Zhou 2004 rules)

Script `scripts/rationality_check.py`. Raw maps in `data/rf_final/`, nothing edited. Pixel = 30 m (0.0009 km²). Rules from Liu & Zhou (2004), *International Journal of Remote Sensing* 25(5), 1037-1050, applied to each pixel's 2005-2015-2025 trajectory. Rule VI needs more than two changes, so it can't apply with three dates. Their method assesses accuracy; it does not edit the maps.

Valid pixels (all three dates classified): 407,633 = 366.9 km².

## Result by rule

| Rule | Verdict | Pixels | km² | % of valid |
|---|---|---|---|---|
| I | correct | 289,371 | 260.4 | 70.99 |
| II | correct | 86,469 | 77.8 | 21.21 |
| III | incorrect | 7,567 | 6.8 | 1.86 |
| IV | correct | 18,192 | 16.4 | 4.46 |
| V (fuzzy) | fuzzy | 3,199 | 2.9 | 0.78 |
| V (reverse) | incorrect | 2,835 | 2.6 | 0.70 |

| Verdict | Pixels | km² | % of valid |
|---|---|---|---|
| correct | 394,032 | 354.6 | 96.66 |
| fuzzy | 3,199 | 2.9 | 0.78 |
| incorrect | 10,402 | 9.4 | 2.55 |

Of the 118,262 pixels that change at all (106.4 km²), 8.8% are incorrect and 2.7% are fuzzy.

## Incorrect and fuzzy pixels by trajectory (top 12)

| 2005 → 2015 → 2025 | Rule | km² |
|---|---|---|
| urban → agri → agri | III | 3.65 |
| agri → bare → urban | V (fuzzy) | 1.57 |
| urban → urban → bare | III | 1.26 |
| urban → forest → forest | III | 0.97 |
| urban → agri → forest | V (reverse) | 0.83 |
| agri → urban → bare | V (reverse) | 0.71 |
| urban → urban → agri | III | 0.40 |
| forest → agri → urban | V (fuzzy) | 0.37 |
| agri → forest → urban | V (fuzzy) | 0.36 |
| urban → water → water | III | 0.26 |
| urban → forest → agri | V (reverse) | 0.25 |
| bare → agri → urban | V (fuzzy) | 0.19 |

## Do flagged pixels coincide with validation errors?

Each year's raw map at the validation points, split by the verdict of the pixel's trajectory (same points and labels as Table 2; the 2015 labels were made by an AI model, Claude). Small samples, so indicative only.

| Year | Verdict | Points | Correct | Map accuracy |
|---|---|---|---|---|
| 2005 | correct | 227 | 190 | 84% |
| 2005 | fuzzy | 6 | 3 | 50% |
| 2005 | incorrect | 16 | 5 | 31% |
| 2005 | nodata | 1 | | |
| 2015 | correct | 222 | 165 | 74% |
| 2015 | fuzzy | 6 | 2 | 33% |
| 2015 | incorrect | 22 | 15 | 68% |
| 2025 | correct | 223 | 162 | 73% |
| 2025 | fuzzy | 3 | 2 | 67% |
| 2025 | incorrect | 23 | 13 | 57% |

## Link to the cleanup rule

Urban → non-urban transitions in the raw maps: 16.2 km². Rules III and V (reverse) flag 9.4 km² of it as incorrect. The rest is Rule IV: urban → other → urban (4.5 km²) and other → urban → other (2.4 km²), which Liu & Zhou accept as one-off errors in the middle date.

The final cleanup (`scripts/clean_maps.py`, default `rule4`) applies Rule IV only: urban → other → urban keeps 2015 urban. The pixels flagged by Rules III and V stay as mapped, because the rules say they are errors but not which date is wrong.
