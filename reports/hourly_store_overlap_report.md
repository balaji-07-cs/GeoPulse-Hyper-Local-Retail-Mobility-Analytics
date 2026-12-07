# Hourly Cross-Store Device Overlap Analysis

## Overview

This analysis examines shared synthetic device identifiers
between store pairs across 24 hours.

## Dataset Summary

- Input records: 6,860
- Unique devices: 1,000
- Stores analyzed: 4
- Hours analyzed: 24
- Store pairs analyzed: 6
- Hourly comparison records: 144

## Peak Hourly Overlap by Store Pair

| StoreA   | StoreB   |   Hour |   DevicesInStoreA |   DevicesInStoreB |   SharedDevices |   JaccardSimilarity |   OverlapPercentage |
|:---------|:---------|-------:|------------------:|------------------:|----------------:|--------------------:|--------------------:|
| ADY01    | ANN01    |      9 |                72 |                83 |               9 |              0.0616 |                6.16 |
| ADY01    | TNG01    |      8 |                83 |                80 |               8 |              0.0516 |                5.16 |
| ADY01    | VEL01    |     16 |                54 |                64 |               7 |              0.0631 |                6.31 |
| ANN01    | TNG01    |     12 |                67 |                73 |               8 |              0.0606 |                6.06 |
| ANN01    | VEL01    |      0 |                74 |                56 |               9 |              0.0744 |                7.44 |
| TNG01    | VEL01    |      1 |                70 |                61 |               9 |              0.0738 |                7.38 |

## Overall Peak Overlap

|   Hour | StoreA   | StoreB   |   DevicesInStoreA |   DevicesInStoreB |   SharedDevices |   JaccardSimilarity |   OverlapPercentage |
|-------:|:---------|:---------|------------------:|------------------:|----------------:|--------------------:|--------------------:|
|      0 | ANN01    | VEL01    |                74 |                56 |               9 |              0.0744 |                7.44 |
|      1 | TNG01    | VEL01    |                70 |                61 |               9 |              0.0738 |                7.38 |
|      6 | ANN01    | VEL01    |                70 |                75 |               9 |              0.0662 |                6.62 |
|      9 | ADY01    | ANN01    |                72 |                83 |               9 |              0.0616 |                6.16 |
|     12 | ANN01    | TNG01    |                67 |                73 |               8 |              0.0606 |                6.06 |
|     23 | TNG01    | VEL01    |                78 |                63 |               8 |              0.0602 |                6.02 |
|      8 | ADY01    | TNG01    |                83 |                80 |               8 |              0.0516 |                5.16 |
|     16 | ADY01    | VEL01    |                54 |                64 |               7 |              0.0631 |                6.31 |
|      0 | TNG01    | VEL01    |                65 |                56 |               7 |              0.0614 |                6.14 |
|     23 | ADY01    | ANN01    |                63 |                70 |               7 |              0.0556 |                5.56 |

## Methodology

For each hour and store pair:

- Identify unique devices associated with each store.
- Calculate shared devices using set intersection.
- Calculate Jaccard similarity using set intersection divided
  by set union.
- Identify the hour with the highest shared-device count.

## Limitations

- The dataset contains synthetic GPS observations.
- Observations do not represent continuous movement trajectories.
- Shared devices do not prove actual customer visits or store switching.
- Hourly overlap is an analytical indicator, not confirmed retail cannibalization.

## Output

reports/hourly_store_overlap.csv
