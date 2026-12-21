# Cleaning decisions

Data: freMTPL2freq (678,013 policies) and freMTPL2sev (26,639 claim amounts), from OpenML. The raw CSVs in data/ are not changed; these rules are applied in the analysis.

| Issue | Finding | Decision |
|---|---|---|
| Claims with no amount | 9,116 of 34,060 policies with claims (26.8%) have no row in freMTPL2sev. Not random: brand B12 is 53.7% missing and holds 4,430 of the 9,116 gaps. (outputs/check_missing_amounts.csv) | Frequency uses all policies. Severity excludes B12. B12 is flagged as a data gap. |
| Claim rows with no policy | 195 rows in freMTPL2sev belong to 6 policy IDs that are not in freMTPL2freq. | Left out. |
| Exposure over 1 year | 1,224 policies have Exposure above 1, up to 2.01. | Capped at 1. This is an assumption, not a proven error. |
| Claim counts of 5+ | 9 policies. 7 look like one fleet split across short policies (all B1, R91, BonusMalus 50, driver age 52-53). 19471 has 11 claims and no amount rows. 93954 repeats 1,128.12 four times. (outputs/check_high_claim_counts.csv) | ClaimNb capped at 4 for frequency; raw count kept. Flagged as "can't tell: error, fleet or fraud". |
| Very high driver ages | 3 policies at age 100 look real (BonusMalus 50 is normal at that age). Age 99 spikes to 70 policies against 5 at 98. (outputs/check_high_ages.csv) | Kept. Age 99 flagged as a likely cap or code. |
| Very high car ages | 48 policies have car age 99 or 100 (none at 95-98), which looks like a filler value. 20 policies with car age 50+ have car age exactly equal to driver age, which looks like a copy error. Rule used: car age over 50 is "Unknown". It marks 97 policies: 48 at 99 or 100 and 49 at 51-98. It still catches 16 of the 20 car-age-equals-driver-age cases; the other 4 are at exactly 50. (outputs/check_high_ages.csv) | Put in an "unknown" car-age band (car age over 50), not deleted. |
| Renewal twins | 116,464 policies have a policy with IDpol + 1,000,000. Only 16 of these pairs (32 policies, under 0.01% of all policies) have driver age exactly 1 higher and the same Region, VehBrand, Area and VehGas. Most pairs are coincidence: IDs run from 1 to about 6.1 million, so many land 1,000,000 apart by chance. (outputs/check_renewal_twins.csv) | All rows kept. Noted that a small number of customers may appear twice. |
