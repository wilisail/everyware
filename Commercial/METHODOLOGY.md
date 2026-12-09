# Methodology and comparability

Prepared 9 December 2026. This is a purposive benchmark of **18 listed manufacturers, 36 issuer-years**, using FY2025 annual reports/audited financial statements and the FY2024 comparatives presented in those documents. These are reported figures, not consensus forecasts. The study does not establish national manufacturing cost averages or causal effects of country location.

## Sample and exclusions

The six-country core contains **two finished food/beverage manufacturers per country**. Three separate two-company contrasts cover tyres, electronics/EMS and textiles/garments. These contrasts are not pooled into country scores. Mining, plantation groups, primary petrochemicals and other upstream commodity processors are excluded as the principal business. Packaged food manufacturers remain included even when they use agricultural/fish/commodity inputs. Finished tyre groups can have captive upstream support activities; these are flagged in issuer notes. This is not a comprehensive list of listed manufacturers.

Countries refer to **issuer domicile**, not factory location or customer location. Consolidated results can include overseas factories, distribution, retail, acquisitions and minority interests. Group rather than standalone-parent statements are used. A Malaysian issuer's investment in a Philippine factory cannot be labelled investment in Malaysia. Revenue weighting can be dominated by the larger issuer; both individual company results are supplied.

## Cost definitions

| Metric | Included / meaning | What it does not establish |
| --- | --- | --- |
| Revenue | Net sales / operating revenue; excludes finance, dividends and other non-sales income when separable | Domestic manufacturing output |
| Cost of sales / COGS | Reported functional production/product cost, including materials and embedded factory labour/overhead/depreciation where classified here | Cash costs only, or all variable costs |
| Selling / distribution | Selling, distribution and marketing functional expenses when separately presented; F&N distribution + marketing are summed | Total marketing if only advertising is disclosed |
| Administration / G&A | Reported administration; broad proxy for non-production overhead | Office rent/utilities alone |
| SG&A / OpEx proxy | Selling/distribution/marketing + G&A, or the nearest separately reported SM&A / operating-expense line | All OpEx in the broad sense used in the article; see COGS + SG&A below |
| COGS + SG&A | Broader production-plus-overhead cost proxy; ratios supplied in CSV | A fully adjusted operating-cost measure or cash expense measure |
| Cash CapEx | Gross cash PPE purchases plus explicitly reported related advances and intangibles; excludes acquisitions, financial investments and sale proceeds | Only new plants, announced project value, installed capacity or productivity |

Standalone interest, taxes, acquisition spend, separately reported impairment/restructuring and standalone amortisation lines are not added to SG&A. **Items embedded within a reported expense subtotal have not been uniformly removed.** This is a consistent line-item extraction, not a normalised-earnings exercise. Capital spending is an investing cash outflow and must not be added to income-statement expenses to calculate a margin.

Vinamilk's combined investing line also includes **biological assets**. Masan Consumer and Thanh Cong disclose fixed-assets/other-long-term-assets purchase lines, broader than PPE-only. F&N's dairy-farm investment affects the manufacturing interpretation. V.S.'s FY2024 cash CapEx group perimeter differs from continuing-operations P&L. Nestlé's separately reported leasehold-land payment is excluded. IFRS right-of-use asset additions and lease-principal payments are excluded. These boundaries are visible in the company notes; exact cash line-item standardisation is not possible from every summary statement.

## Marketing, salaries and office overhead

These are **non-additive disclosures by nature**, already inside COGS and/or SG&A. Production payroll often sits in COGS. Some firms disclose total employee benefits; others selling + administration or G&A only. Advertising may be only one part of marketing; trade promotion can be booked as an expense or deducted from sales. A G&A rent line is not all office overhead. Missing separate marketing/payroll/office numbers are **NR, not zero**. We do not estimate salary/office splits using arbitrary percentages. Expense detail scopes are preserved in every CSV row and table.

## Calculation and units

`metric % revenue = original-currency metric / original-currency revenue × 100`.

`food-country ratio = sum(metric for the two issuers) / sum(revenue for the same two issuers) × 100`.

`USD millions = reported amount × reported_unit_scale / annual-average LCU-per-USD / 1,000,000`.

IDR amounts are **not converted**: summary tables use Rp trillions and CSVs preserve full rupiah. Other currencies, including PHP/VND/MYR/THB, display USD millions. All original-currency inputs are retained for audit. Display rounding can cause small apparent summation differences. Ratios are calculated before rounding and are unaffected by USD conversion.

| Local currency per USD | 2024 average | 2025 average | Source / caveat |
| --- | ---: | ---: | --- |
| MYR | 4.5764 | 4.2844 | DOSM, Average exchange rates 2015–2025 |
| THB | 35.267 | 32.870 | IRS yearly average exchange rates |
| PHP | 57.2907 | 57.5051 | BSP annual average, Table 12 |
| VND | 24,170.4 | 24,976.91 | Vietnam NSO annual-average central rate; not a company transaction rate |
| USD | 1 | 1 | No translation |
| IDR | Not used | Not used | Retain original rupiah |

F&N closes 30 September; V.S. closes 31 July. Calendar-year FX averages are an explicit **display proxy** for these non-calendar FYs. USD movements therefore combine underlying local-currency changes and FX. VND central-rate translations are estimates, not the companies' realised conversion rates. Ratios remain the preferred cross-company comparison. FX sources and direct report URLs are in [SOURCES.md](SOURCES.md).

## Limits for an industrial-competitiveness pitch

Higher SG&A does not prove waste: it can reflect brands, channels, R&D, product mix and accounting classification. Lower SG&A does not prove better factory productivity. Higher CapEx/sales can reflect a one-off expansion or lower revenue, and says nothing by itself about returns on capital. US food COGS in 2025 is affected by cocoa/derivative/LIFO effects. Vinamilk uses IFRS figures here, while Masan Consumer and Thanh Cong use VAS. Netting/classification differences remain after using the same formulas.

For a stronger country claim, expand to a matched sector panel, plant-location CapEx, physical output per worker/hour, energy/logistics costs, capacity utilisation and multi-year returns. This first comparison supports account selection and pilot sizing, not a conclusion that one country's industry is inherently uncompetitive.

## Reproduce

Run `python3 Commercial/analyze.py` from the repository root, or run `python3 analyze.py` inside this directory. The script uses only Python's standard library, reads `raw_data.json`, writes CSV/JSON/Markdown comparisons and checks issuer counts, coverage and subtotal arithmetic. It does not download reports or use paid APIs. `build_deliverables.py` regenerates the narrative and slide-data specification after the analysis. Source inputs were manually extracted and checked against issuer reports; arithmetic validation is not an audit opinion.
