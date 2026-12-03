---
name: demand-kpi-calculation
description: Calculate reproducible demand, revenue, discount, promotion-coverage, and per-meal demand-variability indicators from the food-demand data.
---

# Demand KPI Calculation

Use this skill to calculate demand and pricing KPIs consistently from the
project data and document the calculations in an analysis notebook.

## Project requirements

- Treat source data as read-only; never modify or overwrite anything in
  `data/raw/`.
- Before and after every merge, row filter, or row deletion, print `len(df)` and
  `df["num_orders"].sum()` to compare row counts and order totals.
- Add clear code comments explaining why each cleaning or transformation step
  is needed.
- Report no number unless it is calculated and documented in a notebook.
- Include a clear **حدود التحليل** section in every report.

## Validate inputs

Confirm that the required columns exist and inspect data types, missing values,
duplicate records, and reasonable value ranges before calculating KPIs. Do not
silently replace missing orders, prices, or promotion flags with zero. If any
rows must be filtered or deleted, explain the reason in a comment and print
`len(df)` and the `num_orders` sum immediately before and after the operation.
Never write cleaned data back into `data/raw/`.

## KPI definitions

Calculate and label each metric using these definitions:

1. **Total orders** — Sum `num_orders` over the stated dataset and period.
   Report missing-order handling and the number of records included.
2. **Average weekly orders** — First sum `num_orders` across all records in
   each observed `week`, then take the arithmetic mean of those weekly totals.
   Label this as the mean for observed weeks; do not invent zero-order weeks
   that are absent from the data.
3. **Revenue** — Calculate row-level `checkout_price * num_orders`, then sum
   over the stated period. Use the price and order units present in the data;
   do not assign a currency unless the data documentation confirms it. Keep
   missing price/order values visible and disclose their handling.
4. **Average discount rate** — For rows with non-missing prices and
   `base_price > 0`, calculate
   `(base_price - checkout_price) / base_price` and take the arithmetic mean
   across eligible rows. Report the eligible-row denominator. Preserve
   negative values as price premiums rather than clipping them; if reporting
   only positive markdowns, label that as a separate metric.
5. **Rows with promotions** — Report the share of rows with either
   `emailer_for_promotion == 1` or `homepage_featured == 1`. Also report each
   flag's share separately and disclose the denominator. Rows with an unknown
   flag are not automatically unpromoted; state how they are handled.
6. **Demand variability per meal** — Sum `num_orders` by `(meal_id, week)`
   across centers, then calculate each meal's sample standard deviation
   (`ddof=1`) of weekly totals divided by that meal's mean weekly total:
   `std / mean`. Report observed-week coverage. If a meal has fewer than two
   observed weeks or a zero mean, mark this KPI undefined rather than forcing a
   value. If center-level variability is needed, calculate and label it
   separately by `(meal_id, center_id)`.

## Reproducibility and interpretation

- State the input files, period, aggregation level, formulas, and handling of
  missing or invalid values beside the calculations in the notebook.
- Keep row-level calculations distinct from grouped and aggregated values.
  Explain aggregation choices so figures with different denominators are not
  compared as if they were equivalent.
- After any join, filter, or deletion, print the before-and-after row counts
  and `num_orders` sums. Comment on every cleaning or conversion step.
- In reports, include only KPI values traceable to notebook outputs. Describe
  observed differences or associations without claiming that a promotion or
  price change caused them.
- Include **حدود التحليل**, covering data coverage, missing values, period,
  aggregation, price units, and any assumptions that affect interpretation.
