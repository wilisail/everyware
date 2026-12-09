from pathlib import Path
import json
from analyze import COUNTRIES, METRICS, DECK_URL, amount_cell

ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/'analysis.json').read_text())
companies=data['companies']; rows=data['observations']; groups=data['food_country']; details=data['expense_details']
lookup={c['key']:c for c in companies}
rowlookup={(r['key'],r['fiscal_year']):r for r in rows}
glookup={(r['country'],r['fiscal_year']):r for r in groups}
REPO='https://github.com/wilisail/everyware/tree/main/Commercial'
ARTICLE='https://colossus.com/article/sarah-guo-conviction/'
SHORT={'MYOR':'Mayora','ICBP':'Indofood CBP','NESTLE':'Nestlé Malaysia','FN':'F&N Holdings','TFMAMA':'Thai President','SNNP':'Srinanaporn','VNM':'Vinamilk','MCH':'Masan Consumer','MONDE':'Monde Nissin','CNPF':'Century Pacific','HSY':'Hershey','MDLZ':'Mondelēz','GT':'Goodyear','GJTL':'Gajah Tunggal','VS':'V.S. Industry','IMI':'IMI','TRIS':'Trisula','TCM':'Thanh Cong'}

method='''# Methodology and comparability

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
'''
(ROOT/'METHODOLOGY.md').write_text(method)

sources=['# Sources and extraction trail','',
 'All operating figures come from issuer-authored FY2025 annual reports or audited consolidated financial statements with FY2024 comparatives. Download mirrors are explicitly identified. PDF page numbers are 1-based; some annual reports place two printed pages on one PDF page. We link the reports rather than redistribute their PDFs.','',
 '## Article note','',
 f'[Sarah’s Wager — Dom Cooke, Colossus, July 2026]({ARTICLE}). The note follows the article’s account of Mike Vernal discussing Jensen Huang’s framing and Sarah Guo discussing the work of product deployment and sales. It is not an independently checked transcript of Huang’s remarks.','',
 '## Issuer filings','']
for c in companies:
    sources += [f"### {c['company']} — {c['ticker']}",'',f"- Country / sector: {c['country']} / {c['sector']}; FY end {c['fiscal_year_end']}.",
        f"- [FY2025 report with FY2024 comparatives]({c['source_url']}).",f"- Extraction: {c['source_locator']}.",
        f"- Reported unit multiplier: {c['reported_unit_scale']:,} {c['currency']} per reported unit.",f"- Scope: {c['scope_notes']}",'']
sources += ['## Official exchange-rate sources','',
 '- MYR: [Department of Statistics Malaysia release, Average exchange rates 2015–2025, p.76](https://www.dosm.gov.my/uploads/release-content/file_20261127101757.pdf).',
 '- THB: [US IRS, Yearly average currency exchange rates](https://www.irs.gov/individuals/international-taxpayers/yearly-average-currency-exchange-rates).',
 '- PHP: [Bangko Sentral ng Pilipinas, Philippine Peso per US Dollar Exchange Rate, Table 12](https://www.bsp.gov.ph/statistics/external/tab12_pus_data.aspx).',
 '- VND 2024: [Vietnam National Statistics Office, Statistical Summary Book 2024, table 56, printed p.150](https://www.nso.gov.vn/wp-content/uploads/2026/01/Nien-giam-tom-tat-2024.pdf).',
 '- VND 2025: [Vietnam NSO, Socio-economic situation in the fourth quarter and 2025, footnote 6](https://www.nso.gov.vn/en/data-and-statistics/2026/01/socio-economic-situation-in-the-fourth-quarter-and-2025/).','',
 '## Additional official context / access routes','',
 '- [SNNP resource center](https://investor.snnp.co.th/en/resource-center); [audited notes DOCX download](https://hub.optiwise.io/en/documents/209791/download). Expense-by-nature tables are in THB thousands, converted to the report input’s full-THB scale.',
 '- [Gajah Tunggal annual-report index](https://www.gt-tires.com/en/category/annual-report/).',
 '- [V.S. Industry FY2025 Annual Report Part 1](https://www.insage.com.my/BursaNews/Attachment/202511/20251128/VS-AN20251128A1-1.pdf): Philippine manufacturing expansion; Part 2 supplies the financial statements.',
 '- [Thanh Cong signed filing transcription](https://financialfilings.com/filings/cong-ty-co-phan-det-may-au-tu-thuong-mai-thanh-cong/annual-report/2026/76041487/) and original signed PDF linked above. Income and cash-flow figures were independently checked on the scanned filing.','',
 'Accessed 9 December 2026. Annual-report copyright stays with the respective issuers/publishers. This repository contains factual numerical extractions, calculations and original commentary.']
(ROOT/'SOURCES.md').write_text('\n'.join(sources))

summary=['# Commercial — Everyware: Garbage Collector','',
 f'[PDF slides](Everyware-Commercial-FY2024-FY2025.pdf) · [Editable slides]({DECK_URL}) · [Full company comparison](COMPARISON.md) · [Expense details](EXPENSE_DETAILS.md) · [Methodology](METHODOLOGY.md) · [Sources](SOURCES.md)','',
 '[![Open the 20-slide Commercial PDF](slides-preview.png)](Everyware-Commercial-FY2024-FY2025.pdf)','',
 '**Commercial question:** Where can connected equipment and AI create measurable operating value, and how should we sell it? This is a separate commercial research section of the virtual conveyor workbench.','',
 '## Article note: the budget becomes the workflow','',
 f'In [“Sarah’s Wager” by Dom Cooke, Colossus, July 2026]({ARTICLE}), Mike Vernal recalls Jensen Huang expanding the technology opportunity from corporate software budgets toward “essentially all of OpEx and all of CapEx.” The article also follows Sarah Guo’s argument that builders still have to place agents inside actual clinical, legal, support, finance and manufacturing workflows. Her mother’s advice emphasises people and sales management.','',
 'Our reading: sell a result that a factory, warehouse or shop already wants—fewer mis-sorts, less rework, faster exception response, reliable throughput—then make the technology fit its equipment and operating practices. AI, controllers, HMI and messaging are tools for delivering that result. Distribution, implementation, trust and operator adoption determine whether it is bought and used.','',
 '**The spending base is not AI vendor revenue.** Most materials, wages and plant investment cannot simply become software revenue, and no savings percentage follows automatically from the article. A buyer needs a bounded use case, measured benefit, integration cost, accountable support and a payback case.','',
 '## What the FY2024–FY2025 comparison actually shows','',
 'The six-country food/beverage core has two listed issuers per country. Figures below are revenue-weighted company-group ratios, not national industry averages.','',
 '| Issuer domicile (2 firms each) | SG&A / sales 2024 | SG&A / sales 2025 | Cash CapEx / sales 2024 | Cash CapEx / sales 2025 |','| --- | ---: | ---: | ---: | ---: |']
for country in COUNTRIES:
    a,b=glookup[country,2024],glookup[country,2025]
    summary.append(f"| {country} | {a['sga_pct_revenue']:.2f}% | {b['sga_pct_revenue']:.2f}% | {a['capex_pct_revenue']:.2f}% | {b['capex_pct_revenue']:.2f}% |")
summary += ['',
 '**Hypothesis 1 — Indonesia has higher OpEx/revenue:** not supported by this food sample. Indonesia’s SG&A ratio is lower than the other five groups in both years. A textile contrast does show Trisula above Thanh Cong, but branded retail versus export manufacturing is a major confounder.','',
 '**Hypothesis 2 — Vietnam and Malaysia have stronger CapEx:** Malaysia’s food sample has higher cash CapEx/sales than Indonesia in both years, led by F&N’s expansion; Vietnam’s is lower in both years. The evidence does not support the combined claim. Gajah Tunggal’s 2025 cash CapEx/sales is 12.85%, above Goodyear’s 4.52%: sector and investment cycle matter.','',
 '**Geography matters:** V.S. Industry is Malaysian-listed, but its FY2025 expansion includes the Philippines. These group accounts cannot identify destination-country industrial investment.','',
 '## How to use this in a pitch','',
 '| Buyer budget / problem | Everyware direction | What must be verified before pricing |','| --- | --- | --- |',
 '| Production COGS: rejects, rework, stoppages | Sensor/camera-assisted classification, visible jams and exception records | Baseline rejects, defect cost, uptime and throughput; safe controller behaviour |',
 '| Selling/admin: slow follow-up, stock and order exceptions | Workflow assistance and traceable hand-offs across warehouse/shop systems | Time saved per task, accuracy, adoption and permission boundaries |',
 '| CapEx: expensive replacement or delayed capacity | Test controls virtually; consider a bounded retrofit before replacing a line | Actual installed cost, integration effort, capacity bottleneck and payback |',
 '| Implementation and distribution | Work with factory operators, machine integrators and maintenance partners | Procurement lead time, support responsibility, commissioning and training |','',
 'The current conveyor is a **virtual learning/demo tool**, not a production industrial control or safety system. Real Modbus/MQTT and QNX evidence retain the status stated in the main project README. Commercial research does not change those technical claims. Later camera/AI functionality requires its own testing; no AI accuracy, factory savings or production deployment is claimed here.','',
 '## Illustrative pilot economics — assumptions, not a forecast','',
 'A hypothetical line with $20m annual sales loses 1% of sales to a defined reject/rework problem ($200k). If a pilot verifies a 25% reduction in that loss, annual gross benefit is $50k. Subtract $10k annual software/support for $40k recurring net benefit; $30k one-time integration/sensors gives **9 months simple payback**. This ignores taxes, financing, ramp-up and discounting. Every input needs buyer validation. The revenue-sized illustration is not derived from a claim that all COGS or payroll is addressable.','',
 '## Coverage and files','',
 '- **Food/beverage:** Mayora, Indofood CBP; Nestlé Malaysia, F&N Holdings; Thai President Foods, Srinanaporn; Vinamilk, Masan Consumer; Monde Nissin, Century Pacific; Hershey, Mondelēz.',
 '- **Tyres:** Gajah Tunggal and Goodyear. **Electronics/EMS:** V.S. Industry and IMI. **Textiles/garments:** Trisula and Thanh Cong.',
 '- [comparison.csv](comparison.csv): all 36 issuer-years, exact original amounts, USD/Rp displays and revenue ratios.',
 '- [expense_detail.csv](expense_detail.csv): 72 non-additive component observations, with payroll/marketing/office scope.',
 '- [food_country_comparison.csv](food_country_comparison.csv): transparent two-issuer weighted comparisons.',
 '- [raw_data.json](raw_data.json), [fx_rates.json](fx_rates.json), [analyze.py](analyze.py): reproducible inputs and calculations.',
 '- [20-slide PDF](Everyware-Commercial-FY2024-FY2025.pdf), [slide outline and data](SLIDES.md), [editable slide deck]('+DECK_URL+').','',
 'IDR stays in rupiah; other currencies are translated to USD using documented annual averages. Public reports do not consistently isolate office-only overhead or all-company marketing/payroll. NR means not separately disclosed/extracted, not zero. See the methodology before citing a country comparison.','',
 'Prepared 9 December 2026. [Return to the technical workbench](../README.md).']
(ROOT/'README.md').write_text('\n'.join(summary))

def sources_for(keys):
    return '\n\n'.join(f"{lookup[k]['company']}: {lookup[k]['source_url']}\n{lookup[k]['source_locator']}\nScope: {lookup[k]['scope_notes']}" for k in keys)
slides=[]
def add(kind,title,subtitle='',**kw):
    slides.append(dict(kind=kind,title=title,subtitle=subtitle,**kw))
add('cover','Everyware Commercial','Manufacturing costs and investment\nFY2024–FY2025',
    caption='18 listed manufacturers · 6 countries · finished products',
    bottom='Evidence for pilot selection and industrial competitiveness discussions\nPrepared 9 December 2026',
    notes='Purpose: assess the cost and investment thesis without forcing country conclusions. 18 purposively selected issuers and 36 full-year observations; not representative national statistics. Full source trail: '+REPO+'/SOURCES.md')
add('table','Sell the operating result, then fit the technology','Commercial interpretation of Colossus’s “Sarah’s Wager”',
    headers=['Budget','Customer result','Evidence to earn the sale'],widths=[190,440,538],
    values=[['Production costs','Fewer mis-sorts, rework and unplanned stops','Baseline defects, output, downtime and safe hand-offs'],['Selling / admin','Faster exception follow-up and usable records','Time per task, error rates and operator adoption'],['Capital spending','Validate controls before a larger retrofit','Installed cost, bottleneck and commissioning plan']],
    note='OpEx and CapEx describe a spending base. They are not a forecast of AI revenue or automatically recoverable savings.',
    source='Colossus, “Sarah’s Wager”, Dom Cooke, July 2026; Everyware commercial interpretation',
    notes='Article: '+ARTICLE+'\nThe article reports Mike Vernal reflecting on Huang’s addressable-market framing and Guo on deployment/people/sales. These applications are our interpretation, not claims that the article measured factory savings.')
add('table','The first benchmark challenges the starting hypothesis','Food / beverage groups · two issuers per country · revenue-weighted',
    headers=['Hypothesis','2025 evidence','Conclusion for the pitch'],widths=[340,360,468],
    values=[['Indonesia has higher OpEx / sales','SG&A: ID 13.6%; MY 18.1%; VN 14.6%','Not supported in the food sample'],['Malaysia and Vietnam invest more','Cash CapEx: ID 4.2%; MY 6.9%; VN 3.5%','Malaysia above ID; Vietnam below ID'],['Headquarters reveal plant investment','Malaysian V.S. expands in the Philippines','Need plant-location data to infer geography']],
    note='Use the results to find specific accounts and bottlenecks. These are company-group comparisons, not country productivity rankings.',
    source='Calculations from FY2025 annual filings; FY2024 comparatives also supplied',notes=sources_for(['MYOR','ICBP','NESTLE','FN','VNM','MCH','VS'])+'\nCountry ratios are sum(cost)/sum(sales), not a simple mean.')
add('table','Compare the same cost buckets before comparing countries','Reported functional costs; no invented payroll or office split',
    headers=['Measure','Definition','Boundary'],widths=[245,480,443],
    values=[['Sales cost / COGS','Materials, product cost and embedded factory costs','Separate from selling expenses'],['SG&A / OpEx proxy','Selling + marketing + administration','COGS is also operating cost in the broader sense'],['Cash CapEx','Cash PPE + explicit advances / intangibles','Not acquisitions; not only new plants'],['Expense detail','Advertising, staff or rent disclosures by nature','Already in COGS / SG&A; do not add again']],
    note='Core: 12 food/beverage firms across 6 countries. Separate contrasts: 2 tyres, 2 electronics/EMS, 2 textiles/garments. No pooled country score.',
    source='Everyware methodology; 18 issuer filings, FY2025 with FY2024 comparatives',notes=method)
for metric,title,note,maxv in [
 ('sga','Indonesia’s food sample has lower reported SG&A','Reporting, brand and distribution differences remain; lower SG&A does not establish higher factory productivity.',.25),
 ('capex','Malaysia leads this food sample’s 2025 cash CapEx ratio','F&N’s expansion drives Malaysia. Vietnam remains below Indonesia; higher spending does not prove higher returns.',.09)]:
    order=sorted(COUNTRIES,key=lambda c:glookup[c,2025][metric+'_pct_revenue'],reverse=True)
    add('chart',title,'Share of revenue · two food/beverage issuers per country · weighted by revenue',
        categories=order,series=[dict(name='FY2024',values=[glookup[c,2024][metric+'_pct_revenue']/100 for c in order],fill='#B6C2C7'),dict(name='FY2025',values=[glookup[c,2025][metric+'_pct_revenue']/100 for c in order],fill='#087F73')],
        maximum=maxv,note=note,source='Source: FY2025 issuer filings; calculation = summed cost / summed revenue, n = 2 per country',
        notes=sources_for([c['key'] for c in companies if c['sector']=='Food and beverages'])+'\nCountries denote issuer domicile. Exact values are in Commercial/food_country_comparison.csv. Chart values are fractions with percent formatting.')

COUNTRY_NOTES={
 'Indonesia':'2025 group SG&A is 13.62%; cash CapEx is 4.20%. Both firms have consolidated international businesses.',
 'Malaysia':'F&N’s CapEx includes a dairy-farm expansion. F&N closes in September; USD uses calendar-year average FX.',
 'Thailand':'Use net sales rather than total revenue with other income. Thai President’s sales fell in THB despite a stable USD display.',
 'Vietnam':'Vinamilk is on an IFRS basis; Masan Consumer on VAS. Promotion netting and broader CapEx lines reduce comparability.',
 'Philippines':'Monde includes global meat alternatives. Century Pacific reports combined OpEx; selling and G&A are not split here.',
 'USA':'Global groups, not US factories only. Cocoa, derivative and LIFO effects influence 2025 COGS; SG&A is not split here.'}
def numeric_table(keys, mixed=False):
    values=[]
    for key in keys:
        for y in [2024,2025]:
            r=rowlookup[key,y]
            issuer=f'{SHORT[key]}\n{y}'
            if mixed: issuer+=f" · {'Rp tn' if r['currency']=='IDR' else '$m'}"
            val=[]
            for metric in METRICS:
                t=amount_cell(r,metric)
                t=t.replace(' (','\n(')
                val.append(t)
            values.append([issuer]+val)
    return values
HEAD=['Issuer / FY','Revenue','Sales cost\n(COGS)','Selling /\ndistribution','G&A','SG&A /\nOpEx','Cash\nCapEx']
for country in COUNTRIES:
    keys=[c['key'] for c in companies if c['sector']=='Food and beverages' and c['country']==country]
    unit='Rp trillions' if country=='Indonesia' else 'USD millions'
    add('numbers',country+' | food and beverages',f'{unit} · cost ratios shown below amounts · FY2024 and FY2025',
        headers=HEAD,widths=[220,144,164,164,144,168,164],values=numeric_table(keys),note=COUNTRY_NOTES[country],
        source='Source: '+', '.join(lookup[k]['company'] for k in keys)+' — FY2025 consolidated annual filings',notes=sources_for(keys)+'\nUnits and FX: '+REPO+'/METHODOLOGY.md')
for title,keys,note in [
 ('Tyres | investment cycles cut across geography',['GJTL','GT'],'2025 cash CapEx / sales: Gajah Tunggal 12.85%, Goodyear 4.52%. Goodyear disposals change its perimeter.'),
 ('Electronics | production cost dominates the accounts',['VS','IMI'],'V.S. includes new Philippines capacity; FY2024 CapEx perimeter differs from continuing P&L. IMI uses restated comparatives.'),
 ('Textiles | sales models change the cost comparison',['TRIS','TCM'],'2025 SG&A: Trisula 18.50%, Thanh Cong 7.80%. Branded retail and export manufacturing are not equivalent business models.')]:
    add('numbers',title,'Rp trillions for IDR reporters; USD millions otherwise · percentages of revenue',
        headers=HEAD,widths=[220,144,164,164,144,168,164],values=numeric_table(keys,True),note=note,
        source='Source: '+', '.join(lookup[k]['company'] for k in keys)+' — FY2025 annual filings',notes=sources_for(keys))

def detail_cell(key,metric,year):
    r=next(r for r in details if r['key']==key and r['metric']==metric and r['fiscal_year']==year)
    n=3 if r['currency']=='IDR' else 1
    return f"{r['amount_display']:,.{n}f}\n({r['pct_revenue']:.2f}%)"
def detail_table(items):
    return [[SHORT[k]+(' · Rp tn' if lookup[k]['currency']=='IDR' else ' · $m'),label,detail_cell(k,m,2024),detail_cell(k,m,2025),scope] for k,m,label,scope in items]
marketing=[('MYOR','Advertising and promotions','Advertising / promotion','Selling expense; not total marketing'),('FN','Marketing expenses','Marketing expense','Includes advertising; do not add twice'),('MCH','Advertising, promotion and sale support','Ads / promotion / sale support','Selling and distribution'),('HSY','Advertising expense','Advertising','Within SM&A; narrower than marketing')]
add('detail','Marketing can be a large budget, with different definitions','Memorandum lines already included in SG&A · amounts and % of revenue',
    headers=['Issuer / unit','Disclosed line','FY2024','FY2025','Scope'],widths=[210,260,170,170,358],values=detail_table(marketing),
    note='Trade promotion can also reduce reported revenue. Use campaign/customer outcomes; a large budget alone does not prove addressable AI savings.',
    source='Source: issuer expense notes; full 72 component observations and scopes in Commercial/expense_detail.csv',notes=sources_for([x[0] for x in marketing]))
payroll=[('NESTLE','Employee benefits expense','Employee benefits','All functions, including production'),('TFMAMA','Salaries, wages and employee benefits','Wages / employee benefits','All functions, including production'),('TRIS','Salaries and allowances','Salaries / allowances','Selling + administration only'),('TCM','Staff costs','Staff costs','Selling + administration only')]
add('detail','Payroll needs a scope label before it becomes comparable','Production labour may already be in COGS; other payroll is in SG&A',
    headers=['Issuer / unit','Disclosed line','FY2024','FY2025','Scope'],widths=[210,260,170,170,358],values=detail_table(payroll),
    note='All-function employee costs cannot be compared directly with SG&A-only payroll. These amounts overlap the main cost tables.',
    source='Source: issuer expense notes; no uniform labour-cost estimate is imposed',notes=sources_for([x[0] for x in payroll]))
office=[('MYOR','Rent','Rent','Selling + G&A; not office-only'),('MCH','Office rent','Office rent','G&A office rent only'),('GJTL','Office expenses','Office expenses','Selling + G&A narrow office line'),('MONDE','Rent','Rent','G&A only; not all overhead')]
add('detail','Office-only overhead is rarely a complete reported subtotal','Use G&A as a broad proxy and narrow disclosed lines as examples',
    headers=['Issuer / unit','Disclosed line','FY2024','FY2025','Scope'],widths=[210,260,170,170,358],values=detail_table(office),
    note='Rent, office expenses and G&A are different measures. NR means not separately reported or extracted; it never means zero cost.',
    source='Source: issuer expense notes; no arbitrary allocation of G&A to office costs',notes=sources_for([x[0] for x in office]))
add('table','A sale needs measured payback at one operating bottleneck','Illustrative pilot assumptions only — not reported company data or a savings forecast',
    headers=['Hypothetical line','Calculation','Value'],widths=[475,420,273],
    values=[['Annual revenue and defined reject/rework loss','$20m revenue × 1% loss','$200k loss / year'],['Verified reduction in that loss','$200k × 25%','$50k gross benefit / year'],['Software / support and one-time integration','$10k / year; $30k once','$40k recurring net benefit'],['Simple integration payback','$30k ÷ $40k × 12','9 months']],
    note='Everyware can demonstrate classification, control states and exception visibility virtually. Actual plant benefits require a buyer baseline and pilot.',
    source='Everyware illustrative economics; excludes taxes, finance, ramp-up and discounting',notes='Illustration, not source-derived company facts. Do not assume all revenue, COGS or payroll is addressable. Confirm defect cost, capacity, safety, integration, adoption and maintenance. Annual net recurring benefit = 50000 - 10000 = 40000 USD. Simple payback = 30000/40000*12 = 9 months. Current project is a virtual workbench, not production control or validated AI.')
add('table','Keep the evidence trail with the competitiveness pitch','Annual-average FX display estimates; company ratios use original currency',
    headers=['Currency / USD','FY2024','FY2025','Source'],widths=[260,200,200,508],
    values=[['MYR','4.5764','4.2844','DOSM'],['THB','35.267','32.870','IRS yearly average rates'],['PHP','57.2907','57.5051','Bangko Sentral ng Pilipinas'],['VND','24,170.4','24,976.91','Vietnam NSO central-rate average'],['IDR','Original Rp','Original Rp','No USD conversion']],
    note='Next evidence: matched sectors, plant-location CapEx, output per worker, energy/logistics cost and utilisation. Headquarters alone cannot establish competitiveness.',
    source='Full report links, page locators, inputs, formulas and CSVs: github.com/wilisail/everyware → Commercial',
    notes='Sources: '+REPO+'/SOURCES.md\nMethodology: '+REPO+'/METHODOLOGY.md\nF&N FY ends September and V.S. July; calendar-year FX is a display proxy. Central-rate VND is not a transaction rate. National rankings and causal country conclusions are not justified by this sample.\n'+ '\n'.join(sources[-15:]))

assert len(slides)==20
(ROOT/'slide_spec.json').write_text(json.dumps(slides,ensure_ascii=False,indent=2))
outline=['# Commercial slide deck','',f'[Open / download the 20-slide PDF](Everyware-Commercial-FY2024-FY2025.pdf) · [Open the editable slides]({DECK_URL})','',
         'The PDF is a visual copy of all 20 slides with navigation bookmarks. Tables and charts remain editable in the linked native deck. Source URLs and extraction page locators accompany the relevant slides in its speaker notes; PDF source footers link to SOURCES.md. Full exact data is in the CSV/JSON files.','']
for i,s in enumerate(slides,1):
    outline += [f"## {i}. {s['title']}",'',s['subtitle'],'']
    if s.get('note'): outline += [s['note'],'']
    if s.get('values'):
        outline += ['| '+' | '.join(x.replace('\n',' ') for x in s['headers'])+' |','| '+' | '.join(['---']*len(s['headers']))+' |']
        for vals in s['values']: outline.append('| '+' | '.join(str(x).replace('\n',' ') for x in vals)+' |')
        outline += ['']
    if s.get('series'):
        outline += ['| Country | FY2024 | FY2025 |','| --- | ---: | ---: |']
        for j,country in enumerate(s['categories']):
            outline.append(f"| {country} | {s['series'][0]['values'][j]*100:.2f}% | {s['series'][1]['values'][j]*100:.2f}% |")
        outline += ['']
    if s.get('source'): outline += ['Source: '+s['source'],'']
(ROOT/'SLIDES.md').write_text('\n'.join(outline))
print('Wrote Commercial narrative, methodology, source register and 20-slide data specification.')
