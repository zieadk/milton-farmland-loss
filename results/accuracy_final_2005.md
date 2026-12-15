# Error matrices 2005: final maps (26 inputs, reviewed v3 training points)

Rows = map class, columns = reference class (blind validation labels). Sample counts.

## RF

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             34      5      1      2      8     50    68%
agriculture        7     50      3      0      3     63    79%
forest             0      7     46      3      1     57    81%
water              0      2      2     36      1     41    88%
bare               4      2      0      0     33     39    85%
total             45     66     52     41     46    250
PA               76%    76%    88%    88%    72%
```

OA 79.6%, kappa 0.74, area-weighted OA 85.0%.

## ML

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             35      6      7     10     10     68    51%
agriculture        7     56      7      3      1     74    76%
forest             0      3     37      0      0     40    92%
water              0      0      1     23      0     24    96%
bare               3      1      0      5     35     44    80%
total             45     66     52     41     46    250
PA               78%    85%    71%    56%    76%
```

OA 74.4%, kappa 0.68, area-weighted OA 82.6%.

## SVM

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             36      5      2      4     14     61    59%
agriculture        7     48      3      0      5     63    76%
forest             0      9     45      1      0     55    82%
water              0      2      2     35      2     41    85%
bare               2      2      0      1     25     30    83%
total             45     66     52     41     46    250
PA               80%    73%    87%    85%    54%
```

OA 75.6%, kappa 0.69, area-weighted OA 80.1%.
