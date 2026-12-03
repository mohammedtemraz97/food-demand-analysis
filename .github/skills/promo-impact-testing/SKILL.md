---
name: promo-impact-testing
description: Compare observed order levels for email promotions and homepage features within the same meal and fulfilment center, while accounting for discounts and overlapping promotions.
---

# Promotion and Featured-Placement Analysis

Use this skill to compare `num_orders` when `emailer_for_promotion` or
`homepage_featured` is on versus off. Treat results as observed associations,
not causal effects, unless the study design provides valid causal evidence.

## Project requirements

- Read source data only; never modify or overwrite anything in `data/raw/`.
- Before and after every merge, row filter, or row deletion, print `len(df)` and
  `df["num_orders"].sum()` so row counts and order totals can be compared.
- Add clear code comments explaining why each cleaning or transformation step
  is needed.
- Do not report a number unless it is calculated and documented in an analysis
  notebook. Avoid causal wording; describe associations or observed differences.
- Include a clear **حدود التحليل** section in every report.

## Validate the comparison data

1. Confirm the required columns are present and that both promotion fields use
   valid binary values (`0`/`1`) or documented missing values.
2. Check missingness, duplicate keys, and value ranges before analysis. Do not
   silently turn missing promotion flags or orders into zero.
3. Calculate the row-level discount rate as
   `(base_price - checkout_price) / base_price` only when both prices are
   present and `base_price > 0`. Keep negative rates visible as price premiums;
   do not clip them to zero.
4. If cleaning or joining is required, explain the reason in a code comment and
   print row count and `num_orders` sum immediately before and after each
   operation. Never edit the raw files.

## Compare like with like

Analyze `emailer_for_promotion` and `homepage_featured` as separate exposures.
For each exposure, compare promoted and unpromoted observations within the
same `(meal_id, center_id)` group across weeks. A group is eligible only when
both exposure states are observed; report how many groups are eligible and
exclude ineligible groups from paired comparisons with the exclusion explained.

For each eligible pair, calculate:

- Mean `num_orders` with the exposure on.
- Mean `num_orders` with the exposure off.
- Difference in means: `mean_on - mean_off`.
- Percent difference: `100 * (mean_on - mean_off) / mean_off`.

If `mean_off` is zero, mark the percent difference undefined rather than
substituting an arbitrary denominator. Report the distribution of pair-level
differences (for example, mean and median) and state whether pairs are weighted
equally. Do not rely on an unstratified overall comparison as the main result:
meal and center mix can differ between promoted and unpromoted rows.

## Account for overlapping promotions and discounts

Email promotion, homepage placement, and price discounts can occur together.
Show the overlap counts for the four combinations of the two flags, and do not
attribute a combined result to either flag alone.

For inferential analysis, prefer an adjusted model when the data has sufficient
variation. Include both promotion flags, their interaction, the discount rate,
week effects, and a meal-center effect; use standard errors clustered by
meal-center where supported. For example, the model structure can be:

```text
num_orders ~ emailer_for_promotion
           + homepage_featured
           + emailer_for_promotion:homepage_featured
           + discount_rate
           + week effects
           + meal-center effects
```

Report unadjusted and discount-adjusted estimates side by side. A discount may
be part of the promotion package, so adjustment changes what the estimate
describes; do not present either estimate as a causal effect. If a reliable
adjusted model cannot be fit, state why and limit the conclusion to descriptive
comparisons.

## Statistical significance

- For the unadjusted within-pair differences, use a paired t-test only when its
  assumptions are reasonable; otherwise consider the Wilcoxon signed-rank
  test. Explain that these tests do not adjust for week or discount differences.
- For adjusted inference, test the promotion coefficients in the model above
  and report the model, estimate, confidence interval, p-value, and sample size.
- Because the two promotion indicators are tested, use a stated multiple-test
  correction (such as Holm) when reporting both tests.
- Statistical significance does not establish causality; a non-significant
  result does not prove that no association exists.

## Reporting

Document the notebook, comparison unit, eligible-pair count, missing-data
handling, observed and adjusted differences, statistical test, confidence
intervals, p-values, and discount/overlap treatment. In **حدود التحليل**, note
relevant limitations such as non-random promotion assignment, time trends,
price changes, small or unbalanced groups, and unmeasured center or meal
factors. Use wording such as “ارتبط العرض بفرق ملاحظ” rather than causal claims.
