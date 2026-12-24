# CIMA zone insurance data

Life and non-life insurance in the 14 member states of CIMA (the regional insurance regulator for French-speaking West and Central Africa): each country's market, its insurers, and the zone as a whole. Part of a set of country repositories that share one structure with the Kenya data.

**Explorer:** https://claude.ai/artifact/7NYSza6x5BpqTwG9btPAeM

**Country profiles:** [profiles/](profiles/README.md) has a page for the zone and for each country with the main indicators, premium by class and every insurer's premium for the latest two years, in local currency and US dollars. The explorer's Country profile page shows the same for every year, and `data/processed/country_profile.csv` holds the table. Rebuild with `python tools/country_profile.py`.

**Registered companies:** the explorer lists insurers and reinsurers by year on one page, and brokers and other licensed firms on another, one type at a time. `reference/register.csv` holds the names as printed, with the source; `reference/register_counts.csv` holds the numbers the regulator (or insurers' federation) published; `data/processed/register.csv` is the joined table. The `basis` column says where a name comes from: `register` is a printed list for that year, `filings` or `returns` means the insurer reported figures for the year (used when no list is available, so a licensed company that did not report is missing), and `licence_date` means the year was worked out from the licence date on a later list (so companies that have since closed are missing). Individual agents are counted, not named. Rebuild with `python tools/register.py`.

## What is here

72,286 values on standard lines, 204 insurers, 2006 to 2024.

| Country | Code | Insurers | Insurer years |
|---|---|---|---|
| Benin | `ben` | 17 | 2006 to 2024 |
| Burkina Faso | `bfa` | 16 | 2006 to 2024 |
| Cameroon | `cmr` | 30 | 2006 to 2024 |
| Central African Republic | `caf` | 2 | 2006 to 2024 |
| Chad | `tcd` | 3 | 2006 to 2024 |
| Congo | `cog` | 10 | 2006 to 2024 |
| Côte d'Ivoire | `civ` | 49 | 2006 to 2024 |
| Equatorial Guinea | `gnq` | 2 | 2009 to 2015 |
| Gabon | `gab` | 11 | 2006 to 2024 |
| Guinea-Bissau | `gnb` | 0 | market only |
| Mali | `mli` | 14 | 2006 to 2024 |
| Niger | `ner` | 8 | 2006 to 2024 |
| Senegal | `sen` | 28 | 2006 to 2024 |
| Togo | `tgo` | 14 | 2006 to 2024 |

| File | What it is |
|---|---|
| `data/processed/cima_market.csv` | Every country's market by year and line, one row each |
| `data/processed/cima_insurers.csv` | Every insurer by country, year and line |
| `data/processed/cima_standard.csv.gz` | All values, long format, in CFA francs and US$ (same columns as the other country repositories) |
| `countries/<code>/` | One country in the usual layout: `reference/figures.csv` (every figure with file and page), `data/processed/`, `validation/` |
| `countries/zone/` | The zone, with member states in the place of insurers |
| `data/raw/` | 13 CIMA annual reports (2010 to 2022), 13 FANAF yearbooks, two FANAF market studies; links and checksums in `manifest.csv` |

## Sources

- **CIMA annual reports** (https://cima-afrique.org): the market of every member state, 2008 to 2022. These are the primary source.
- **FANAF yearbooks and market studies** (https://fanaf.org): all insurer figures, the market for 2006, 2007, 2023 and 2024, non-life claims by class from 2019, and reinsurance.

## Read this before using the data

- Zone totals and classes for 2008 to 2022 are CIMA's own. 2023 and 2024 are the sum of the 12 countries FANAF covers; Equatorial Guinea and Guinea-Bissau, about 2% of non-life premium, are missing in those years.
- The zone's paid ratio for group death in 2017 (38%) is lifted by one large reinsured loss in Mali (SONAVIE, CFAF 8.5bn).
- Market figures for 2008 to 2022 come from CIMA's annual reports: premium (total and by class), non-life claims and earned premium, commission, expenses, financial income, assets and commitments. FANAF supplies 2006, 2007, 2023 and 2024, claims by non-life class from 2019, reinsurance, and everything by insurer.
- The two sources agree on market premium within 2% in most years. Where they differ, CIMA's figure is used and the gap is listed when tools/build_figures.py runs.
- Group death cover ('contrats collectifs en cas de deces') is the closest line to group risk. It is part of group life and is also shown on its own. Credit life is not reported separately, so it is probably inside the group or individual death lines.
- Loss ratio for life classes: benefits paid in the year divided by gross premium, for the insurers that filed with FANAF (shown when they make up at least half of the market). It is a paid ratio, gross of reinsurance.
- Benefits and provisions ratio (CIMA): benefits plus the change in provisions, divided by premium. For death cover this is an incurred ratio. CIMA prints it by class for the zone only; by country it covers all life business, where savings push it to 70% to 85%.
- Non-life claims are incurred claims (charges de sinistres). Net claims, net earned premium and the net ratios use FANAF's reinsurance figures.
- Class premium for 2006, 2007, 2023 and 2024 that no source prints for the market is the sum of insurers, shown only when they make up at least 90% of the market.
- The zone starts in 2008, because not every country has figures before then.
- For 2006 to 2008 the yearbooks split life into three broad classes only (grande branche, group, capitalisation), so group life then includes group savings.
- Insurer figures come from FANAF's yearbooks. 2019 has none (that yearbook is not online), and some insurers do not file every year, so a missing year does not mean the insurer had stopped.
- Renamed insurers are one line where consecutive yearbooks print the same premium under both names. Joins marked 'Inferred' in the corporate events rest on size and timing only.

### Country notes

- **Burkina Faso:** Sunu's name moved in 2018: see the corporate events for Raynal and Allianz.
- **Cameroon:** Many insurers are missing from the 2018 and 2023 yearbooks: only about a third of the market has insurer figures for 2018, 2022 and 2023.
- **Central African Republic:** CIMA reports no life business. FANAF gives life premium of about CFAF 0.7bn to 1.1bn a year from 2020.
- **Congo:** ARC, the largest insurer, has no page for 2016, 2017, 2020 or from 2022. 2016 premium differs widely between the sources: CFAF 88.3bn (CIMA) against 60.1bn (FANAF).
- **Côte d'Ivoire:** SanlamAllianz's 2023 is Sanlam plus Allianz, as the 2024 yearbook prints it. To 2022 the two are separate.
- **Equatorial Guinea:** Two insurers filed with FANAF, for 2009 to 2015 only. Market figures come from CIMA. No life business is reported.
- **Gabon:** Only one or two insurers filed for 2022 to 2024 (NSIA and, to 2023, ASSINCO and AXA).
- **Guinea-Bissau:** Market figures only, from CIMA, for the years it reports (non-life; no life business). No insurer files with FANAF.
- **Mali:** Group death claims of SONAVIE in 2017 are CFAF 8.5bn on CFAF 2.0bn of premium. It is a real, heavily reinsured loss: reinsurers' share of claims is CFAF 7.8bn, and CIMA's figures for Mali show the same jump.
- **Senegal:** FANAF filings are thin for 2020 and 2021 (Allianz, AMSA Vie and Wafa Vie among others are missing) and Sanlam has no page for 2020 to 2023.

## Checks

| Check | Pass |
|---|---|
| CIMA's member states add up to its zone total (0.5%) | 1155 of 1187 |
| A market figure printed in two tables agrees (2%) | 91 of 123 |
| A year's figure agrees with the next report's prior-year column (2%) | 28707 of 29685 |
| Classes add up to the insurer's or market's total (1%) | 2724 of 2758 |

Most misses are small revisions between editions, or CIMA and FANAF differing for the same market. `python tools/build_figures.py` lists every one.

## Rebuild

```bash
pip install -r requirements.txt
python tools/build_figures.py   # reads data/raw into countries/*/reference/figures.csv (needs poppler-utils, about 5 minutes)
./run_all.sh                    # all outputs; ./run_all.sh sen rebuilds one country
python -m pytest -q tests
```

To add a report, put it in `data/raw/` and add its year to `tools/build_figures.py`. Insurer names, groups and renames are in `tools/companies.py`.
