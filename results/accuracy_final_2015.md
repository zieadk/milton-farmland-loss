# Error matrices 2015: final maps (26 inputs, reviewed v3 training points)

Rows = map class, columns = reference class (blind validation labels). Sample counts.

## RF

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             43      9      0      0      4     56    77%
agriculture       10     51     13      0      1     75    68%
forest             1      5     44      5      0     55    80%
water              0      0      2     37      5     44    84%
bare               3      8      2      0      7     20    35%
total             57     73     61     42     17    250
PA               75%    70%    72%    88%    41%
```

OA 72.8%, kappa 0.65, area-weighted OA 70.1%.

## ML

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             39      4      4      2      5     54    72%
agriculture       16     64     23     10      3    116    55%
forest             0      3     34      0      0     37    92%
water              0      0      0     30      3     33    91%
bare               2      2      0      0      6     10    60%
total             57     73     61     42     17    250
PA               68%    88%    56%    71%    35%
```

OA 69.2%, kappa 0.59, area-weighted OA 62.6%.

## SVM

```
Map \ Ref      urban agricu forest  water   bare  total    UA
urban             41      5      4      0      0     50    82%
agriculture        8     46     11      3      6     74    62%
forest             3      7     45      1      0     56    80%
water              0      0      1     38      3     42    90%
bare               5     15      0      0      8     28    29%
total             57     73     61     42     17    250
PA               72%    63%    74%    90%    47%
```

OA 71.2%, kappa 0.63, area-weighted OA 68.0%.
