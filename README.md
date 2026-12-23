# Zippto Night Owl: Business Performance Analysis

## Project Overview

Zippto is a food delivery platform that launched night delivery services between 12 AM and 4 AM IST on September 28, 2026.

This project analyzes 16 weeks of order data to understand night delivery performance, customer behavior, revenue, refunds, delivery efficiency, and contribution margins.

The objective is to answer 12 business questions and identify opportunities to improve night delivery profitability.

## Business Problem

The business wants to understand:

- How night delivery performs compared with day delivery.
- Which cities generate the highest net GMV.
- Whether customers repeat night orders.
- Whether free delivery improves night order activity.
- Whether night operations are financially sustainable.

## Tools and Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Git and GitHub
- VS Code

## Dataset

The project uses the following datasets:

- orders.csv
- customers.csv
- stores.csv
- riders.csv
- experiment_assignment.csv
- cost_sheet.json
- cost_rider_by_hour.csv

## Data Cleaning and Preparation

The following steps were performed:

1. Loaded all seven datasets.
2. Checked missing values and duplicate records.
3. Removed 1,133 exact duplicate rows.
4. Removed another 2,569 duplicate order ID rows.
5. Removed test orders.
6. Standardized city names.
7. Converted timestamps into IST.
8. Classified orders into Day and Night.
9. Filtered records from the night delivery launch date.
10. Separated delivered orders and refund records.
11. Matched refunds to their original orders.
12. Excluded 33 refunds associated with pre-launch orders from Q9.

## Business Questions and Key Findings

| Question | Analysis                                   | Result              |
| -------- | ------------------------------------------ | ------------------- |
| Q1       | Total delivered orders after cleaning      | 316,981             |
| Q2       | Net GMV since launch                       | ₹9.51 crore         |
| Q3       | Night order share                          | 16.89%              |
| Q4       | Day vs Night AOV                           | ₹575.30 vs ₹475.08  |
| Q5       | Day vs Night on-time delivery              | 66.58% vs 80.31%    |
| Q6       | Day vs Night contribution margin/order     | ₹97.17 vs -₹21.52   |
| Q7       | City with most negative night margin/order | Hyderabad (-₹52.14) |
| Q8       | Night customer repeat rate                 | 85.72%              |
| Q9       | Day vs Night refund GMV rate               | 1.81% vs 2.72%      |
| Q10      | Duplicate rows removed                     | 3,702               |
| Q11      | Raw rows with UTC timestamps               | 102,224             |
| Q12      | Free-delivery experiment lift              | 14.85%              |

## City-wise Net GMV

| City      |         Net GMV |
| --------- | --------------: |
| Bengaluru | ₹3,21,19,888.75 |
| Mumbai    | ₹2,91,61,024.59 |
| Gurugram  | ₹1,70,13,914.02 |
| Hyderabad | ₹1,68,12,980.89 |

## Q9: Refund GMV Rate

| Period |       Total GMV |    Refund GMV | Refund Rate |
| ------ | --------------: | ------------: | ----------: |
| Day    | ₹8,30,63,651.18 | ₹15,03,782.75 |       1.81% |
| Night  | ₹1,39,40,154.26 |  ₹3,78,998.28 |       2.72% |

### Refund Validation

- Total refund rows: 5,710
- Matched refund rows: 5,677
- Excluded pre-launch refunds: 33
- Day refunds: 4,320
- Night refunds: 1,357

Refunds were classified using the original order's delivery period rather than the refund transaction's period.

## Key Business Insights

- Night orders account for 16.89% of delivered orders since launch.
- Night delivery has a higher on-time delivery rate than day delivery.
- Night average order value is lower than day average order value.
- Night contribution margin is negative, indicating a profitability challenge.
- Hyderabad has the most negative contribution margin per night order.
- Night customers show a strong repeat rate of 85.72%.
- Night refund GMV rate is 0.91 percentage points higher than day.
- The free-delivery experiment group generated 14.85% more night orders per assigned user than the control group.

## Project Structure

```text
zippto-night-owl-analysis/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── scripts/
│   ├── 01_data_loading_cleaning.py
│   ├── 02_q1_analysis.py
│   ├── 03_q2_analysis.py
│   ├── ...
│   ├── 13_q12_analysis.py
│   └── check_q9_refunds.py
│
├── results/
│   └── q9_refund_rate.csv
│
├── README.md
└── .gitignore
```

## How to Run the Project

### Step 1: Clone the repository

```bash
git clone https://github.com/CodeWithAnji/zippto-night-owl-analysis.git
```

### Step 2: Open the project folder

```bash
cd zippto-night-owl-analysis
```

### Step 3: Install dependencies

```bash
pip install pandas numpy matplotlib
```

### Step 4: Run the data cleaning script

```bash
python scripts/01_data_loading_cleaning.py
```

### Step 5: Run individual business question scripts

Run the required analysis scripts from the scripts folder.

### Step 6: Run the corrected Q9 analysis

```bash
python scripts/check_q9_refunds.py
```

## Conclusion

The analysis shows that night delivery has promising customer retention and delivery performance but faces profitability challenges due to lower order value, higher refund rates, and night operating costs.

The business should focus on:

- Increasing night average order value.
- Reducing night refund rates.
- Optimizing rider and store operating costs.
- Improving profitability in Hyderabad.
- Evaluating the financial sustainability of free-delivery promotions.
