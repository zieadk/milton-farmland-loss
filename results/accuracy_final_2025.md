# Error matrices 2025: final maps (26 inputs, reviewed v3 training points)

Rows = map class, columns = reference class (blind validation labels). Sample counts.

## RF

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             42     23      2      1      3     71    59%
agriculture       16     30      8      0      1     55    55%
forest             5      2     47      0      0     54    87%
water              0      0      0     49      1     50    98%
bare               6      3      1      0      9     19    47%
total             69     58     58     50     14    249
PA               61%    52%    81%    98%    64%
```

OA 71.1%, kappa 0.63, area-weighted OA 68.2%.

## ML

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             47     13      5      3      1     69    68%
agriculture       14     37     10      0      2     63    59%
forest             2      0     43      0      0     45    96%
water              0      0      0     47      1     48    98%
bare               6      8      0      0     10     24    42%
total             69     58     58     50     14    249
PA               68%    64%    74%    94%    71%
```

OA 73.9%, kappa 0.66, area-weighted OA 69.0%.

## SVM

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             40     15      2      0      1     58    69%
agriculture       23     41      7      0      3     74    55%
forest             2      1     49      0      0     52    94%
water              0      0      0     49      1     50    98%
bare               4      1      0      1      9     15    60%
total             69     58     58     50     14    249
PA               58%    71%    84%    98%    64%
```

OA 75.5%, kappa 0.68, area-weighted OA 71.2%.
