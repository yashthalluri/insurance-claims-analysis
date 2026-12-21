# Motor insurance: where risk sits and what to look at next

## Summary

Using 678,013 real French motor policies (freMTPL2), I asked: where should an insurer reprice, and what should it watch next? On full-year policies, drivers aged 18-20 claim about twice as often as 36-50 year olds, and Areas E and F claim about 40% more often than Area A. Area E holds about 9x Area F's exposure, so it moves the most money. Giant claims land unevenly with no pattern by area, so they are a company-wide watch item, not a pricing lever.

![Where to reprice page](images/where_to_reprice.png)

## Situation

A motor insurer needs to know where its book is losing money. Average claim rates hide the answer, because short policies, missing claim amounts and a few giant claims all distort them.

## Task

Answer one question for managers: where should we reprice, and what should we watch next? This is not a pricing model. It shows where risk sits and how sure we can be.

## Action

1. Checked and cleaned the data in Power Query (see Cleaning decisions).
2. Built measures for claim frequency, severity and cost per policy-year, with capped versions so a few giant claims can't drive the answer.
3. Re-tested every finding on full-year policies only, because short policies inflated the rates.
4. Built a Power BI report: a main page with the answer, a drill-through page for any area, a driver-age slicer, a what-if slider for the full-year cutoff, and row-level security so an area manager sees only their area.

## Key metrics

- Claim frequency = capped claim count / policy-years (exposure capped at 1)
- Cost per policy-year = claim frequency x average claim amount (severity)
- Capped cost per policy-year = claim frequency x capped average claim amount, with each claim capped at the overall 95th percentile
- FY versions = the same, on policies with at least 0.9 policy-years of cover (adjustable with the what-if slider)
- Severity excludes Brand B12 and claims with no matching policy

## Result

- Full-year policies only (0.9+ years of cover). Short policies inflated every rate: new cars looked 3x riskier, and that vanished once filtered.
- Driver age: 18-20 claim 0.15 per policy-year vs 0.07 for 36-50, about double. 21-25 claim 0.095, about 35% above 36-50: much closer to normal than 18-20, but not normal.
- Area: claim rate climbs slowly from A (0.062) to D (0.074), then jumps at E (0.087) and F (0.088).
- Exposure: E has 28,387 policy-years vs 3,018 for F (about 9x).
- Inside Area E, 36-50 drivers still claim about 20% above their all-area rate, so it is the area itself, not just more young drivers.
- Giant claims add 5% (F) to 55% (A, E) on top of capped cost, with no pattern. Area B's "monster claims" sat on short policies and disappear on full-year ones.

## Recommendations

1. Reprice drivers aged 18-20 the most (about 2x). Give 21-25 a smaller increase (about 35% above 36-50), the same size of gap we act on for Areas E and F.
2. Reprice Area E first, then F (same rate, thinner data).
3. Price on capped cost. Treat giant claims as a company-wide (reinsurance-type) question.
4. Watch list: Brand B12 (half its claim amounts missing, ask the claims team why) and Area F cost (too little data yet).

No premiums in the data, so these are % gaps for the pricing team to start from, not final prices.

## Cleaning decisions

| Issue | Finding | Decision |
|---|---|---|
| Missing claim amounts | 26.8% missing (9,116 of 34,060); Brand B12 has 53.7% missing and holds 4,430 of the gaps | Frequency uses all policies; severity excludes B12; B12 on the watch list |
| Claims with no policy | 195 rows (6 policy IDs) | Left out |
| Exposure over 1 year | 1,224 policies | Capped at 1 (assumption, not a proven error) |
| 5+ claims on one policy | 9 policies; 7 look like one fleet, 2 likely errors | Capped at 4 for frequency, raw kept, flagged "can't tell" |
| Driver age 99 | 70 policies | Kept and flagged |
| Car age over 50 | 97 policies | Put in an "Unknown" band |
| Renewal twins | 116,464 ID pairs looked linked; only 16 real matches | No double counting |

## Limits

- No premiums, so no loss ratio. Gaps are % differences, a starting point for pricing, not final prices.
- No dates, so no trends over time.
- No column says why a policy ended early. Totaled cars are a likely reason, but that's a guess.
- No mileage column, so exposure is time only.
- Thin groups: 18-20 drivers inside one area (Area E has 398 policy-years), and Area F's cost figures.

## How I did it

To rerun the work:

1. Download both freMTPL2 tables from OpenML (data ids 41214 and 41215). OpenML serves them as .arff files: put freMTPL2freq.arff and freMTPL2sev.arff in data/raw/, then run `python checks\check_arff_to_csv.py` from the project folder. It writes freMTPL2freq.csv and freMTPL2sev.csv to data/ and prints row counts and basic checks. The raw files are never changed.
2. Open motor_risk_repricing.pbip in Power BI Desktop. Don't use motor_risk_repricing.pbix: it is an older copy without the latest changes.
3. The Policies and Claims queries point to the full path of the CSVs on my machine. If your copy sits somewhere else, open Transform data and change the Source step of both queries to your data/ folder.
4. Refresh (Home > Refresh). This reloads both CSVs and reruns every cleaning step in Power Query.
5. The cleaning rules are listed in cleaning_decisions.md in the project folder, with the reason for each. The Power Query steps follow that file.
6. The Exposure Cutoff slider sets how many policy-years of cover a policy needs to count in the FY measures. It runs from 0 to 1 in steps of 0.1 and defaults to 0.9. At 0, the FY measures include every policy.
7. Run data checks in Python: missing claim amounts, very high claim counts, very high driver and car ages, and renewal twins. Each result is saved as a CSV in outputs/.
   To rerun one, open a terminal in the project folder and run `python checks\<name>.py` (for example `python checks\check_missing_amounts.py`). The scripts read data/ and write to outputs/, and only need Python's standard library.
   Three follow-up scripts print extra numbers to the screen instead of saving a CSV: `check_high_ages_extra.py` (the age-99 driver profile and car age equal to driver age), `check_renewal_twins_extra.py` (how many twin pairs share Region, VehBrand, Area and VehGas) and `check_car_age_rule.py` (the 97 policies the car-age-over-50 rule marks Unknown).

## Data source

freMTPL2freq and freMTPL2sev, French motor third-party liability data, from [OpenML](https://www.openml.org/) (data ids [41214](https://www.openml.org/d/41214) and [41215](https://www.openml.org/d/41215)).

## Tools

Power BI (Power Query, DAX, drill-through, what-if parameter, row-level security), Python for data checks.
