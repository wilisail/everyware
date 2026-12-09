"""Rebuild the Everyware Commercial comparison using only Python's standard library.

Inputs are transcribed issuer figures, not estimates. USD translation is an
estimate using the documented annual-average FX convention. Missing components
remain blank; they are never treated as zero.
"""
from pathlib import Path
from collections import defaultdict
import csv
import json
import math

ROOT = Path(__file__).resolve().parent
FX = {
    'USD': {'2024': 1, '2025': 1},
    'IDR': {'2024': None, '2025': None},
    'MYR': {'2024': 4.5764, '2025': 4.2844},
    'THB': {'2024': 35.267, '2025': 32.870},
    'PHP': {'2024': 57.2907, '2025': 57.5051},
    'VND': {'2024': 24170.4, '2025': 24976.91},
}
COUNTRIES = ['Indonesia', 'Malaysia', 'Thailand', 'Vietnam', 'Philippines', 'USA']
METRICS = ['revenue', 'cogs', 'selling', 'administration', 'sga', 'capex']
DECK_URL = 'https://chatgpt.com/space/page_5acf99539fd481918e1d3f6da739db20'

def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def display_amount(amount, currency, year):
    if amount is None:
        return None
    return amount / (1e12 if currency == 'IDR' else FX[currency][year] * 1e6)

def amount_cell(row, metric, ratio=True):
    value = row[metric + '_display']
    if value is None:
        return 'NR'
    digits = 3 if row['currency'] == 'IDR' else 1
    text = f'{value:,.{digits}f}'
    if ratio and metric != 'revenue':
        text += f" ({row[metric + '_pct_revenue']:.1f}%)"
    return text

def main():
    companies = json.loads((ROOT/'raw_data.json').read_text())
    rows = []
    detail_rows = []
    for company in companies:
        assert company['currency'] in FX
        for year, raw in company['years'].items():
            normalized = {k: None if v is None else v * company['reported_unit_scale'] for k, v in raw.items()}
            assert normalized['revenue'] > 0
            assert all(v is None or v >= 0 for v in normalized.values())
            if normalized['selling'] is not None and normalized['administration'] is not None:
                assert normalized['sga'] == normalized['selling'] + normalized['administration']
            r = {
                'key': company['key'], 'company': company['company'], 'country': company['country'],
                'sector': company['sector'], 'ticker': company['ticker'], 'fiscal_year': int(year),
                'fiscal_year_end': company['fiscal_year_end'], 'currency': company['currency'],
                'reported_unit_scale': company['reported_unit_scale'],
                'display_unit': 'IDR trillion' if company['currency']=='IDR' else 'USD million',
                'lcu_per_usd_annual_average': FX[company['currency']][year],
            }
            for metric in METRICS:
                r[metric + '_original_currency'] = normalized[metric]
                r[metric + '_display'] = display_amount(normalized[metric], company['currency'], year)
                r[metric + '_pct_revenue'] = (None if normalized[metric] is None else 100 * normalized[metric] / normalized['revenue'])
            r['cogs_plus_sga_pct_revenue'] = 100 * (normalized['cogs']+normalized['sga'])/normalized['revenue']
            r['source_url'] = company['source_url']
            r['source_locator'] = company['source_locator']
            r['scope_notes'] = company['scope_notes']
            rows.append(r)
            for detail in company['expense_details']:
                v = detail['values'][int(year)-2024] * company['reported_unit_scale']
                detail_rows.append(dict(key=company['key'], company=company['company'],country=company['country'],
                    fiscal_year=int(year), metric=detail['metric'], scope=detail['scope'], currency=company['currency'],
                    original_currency=v, display_unit=r['display_unit'], amount_display=display_amount(v,company['currency'],year),
                    pct_revenue=100*v/normalized['revenue'], nonadditive=True,
                    source_url=company['source_url'],source_locator=company['source_locator']))
    assert len(rows) == 36 and len({r['key'] for r in rows}) == 18
    assert {r['country'] for r in rows} == set(COUNTRIES)
    for r in rows:
        if r['currency'] == 'IDR':
            assert r['revenue_display'] * 1e12 == r['revenue_original_currency'] or math.isclose(r['revenue_display'] * 1e12,r['revenue_original_currency'])

    groups = []
    for country in COUNTRIES:
        for year in [2024, 2025]:
            members = [r for r in rows if r['sector']=='Food and beverages' and r['country']==country and r['fiscal_year']==year]
            assert len(members) == 2 and len({r['currency'] for r in members}) == 1
            revenue = sum(r['revenue_original_currency'] for r in members)
            g = dict(country=country,fiscal_year=year,companies='; '.join(r['company'] for r in members),n=2,
                     currency=members[0]['currency'],display_unit=members[0]['display_unit'])
            for metric in ['revenue','cogs','sga','capex']:
                value = sum(r[metric+'_original_currency'] for r in members)
                g[metric+'_original_currency']=value
                g[metric+'_display']=display_amount(value,g['currency'],str(year))
                g[metric+'_pct_revenue']=100*value/revenue
            g['cogs_plus_sga_pct_revenue']=g['cogs_pct_revenue']+g['sga_pct_revenue']
            g['sga_pct_min']=min(r['sga_pct_revenue'] for r in members)
            g['sga_pct_max']=max(r['sga_pct_revenue'] for r in members)
            groups.append(g)

    write_csv(ROOT/'comparison.csv',rows)
    write_csv(ROOT/'expense_detail.csv',detail_rows)
    write_csv(ROOT/'food_country_comparison.csv',groups)
    (ROOT/'fx_rates.json').write_text(json.dumps(FX,indent=2))
    payload=dict(as_of='2026-12-09',deck_url=DECK_URL,companies=companies,observations=rows,food_country=groups,expense_details=detail_rows,fx=FX)
    (ROOT/'analysis.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2))

    lines = ['# Company comparison — FY2024 and FY2025','',
        '**Amounts:** IDR trillions for Indonesian reporters; USD millions for all other reporters. Percentages in parentheses are of the same year’s revenue. NR means not separately reported/extracted, not zero.', '',
        '**OpEx proxy = reported selling/distribution/marketing + administration (SG&A).** COGS is separate. Cash CapEx is separate from expenses and includes maintenance/replacement as well as expansion. See [methodology](METHODOLOGY.md) before comparing companies.','',
        'Source figures: FY2025 annual reports/audited statements with FY2024 comparatives. Ratios use original currency; non-IDR absolute amounts use annual-average USD translations.','']
    for sector in ['Food and beverages','Tyres','Electronics / EMS','Textiles / garments']:
        lines += [f'## {sector}','']
        countries = COUNTRIES if sector=='Food and beverages' else [None]
        for country in countries:
            subset = [r for r in rows if r['sector']==sector and (country is None or r['country']==country)]
            if country: lines += [f'### {country}','']
            lines += ['| Issuer / FY | Unit | Revenue | COGS | Selling / distribution | G&A | SG&A / OpEx proxy | Cash CapEx |',
                      '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
            for r in subset:
                cells=[f"{r['company']} {r['fiscal_year']}", 'Rp tn' if r['currency']=='IDR' else '$m']+[amount_cell(r,k) for k in METRICS]
                lines.append('| '+' | '.join(cells)+' |')
            lines += ['']
            for key in dict.fromkeys(r['key'] for r in subset):
                c=next(c for c in companies if c['key']==key)
                lines += [f"- **{c['company']}** — {c['scope_notes']} [Report]({c['source_url']}); {c['source_locator']}."]
            lines += ['']
    (ROOT/'COMPARISON.md').write_text('\n'.join(lines),encoding='utf-8')
    lines=['# Expense components — non-additive memorandum disclosures','',
           'These amounts are already included in COGS and/or SG&A. Payroll scope differs: all functions, selling + administration, or administration only. Do not add these rows to the company comparison. Advertising is not always total marketing. G&A is a broad overhead proxy, not office costs alone.','',
           'Only disclosed/extracted lines are listed. An absent line means NR, not zero. Amounts: Rp tn for IDR; USD m for other currencies.','']
    for c in companies:
        lines += [f"## {c['company']} ({c['country']})",'']
        details=c['expense_details']
        if not details:
            lines += ['No comparable stand-alone marketing, payroll or office-cost line extracted from the selected report. G&A remains available in the main comparison where reported.','']
            continue
        lines += ['| Disclosed line | Scope | 2024 amount (% revenue) | 2025 amount (% revenue) |','| --- | --- | ---: | ---: |']
        for d in details:
            dr=[r for r in detail_rows if r['key']==c['key'] and r['metric']==d['metric']]
            cells=[]
            for r in dr:
                digits=3 if c['currency']=='IDR' else 1
                cells.append(f"{r['amount_display']:,.{digits}f} ({r['pct_revenue']:.2f}%)")
            lines.append('| '+' | '.join([d['metric'],d['scope']]+cells)+' |')
        lines += ['',f"[Report]({c['source_url']}); {c['source_locator']}.",'']
    (ROOT/'EXPENSE_DETAILS.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Validated 18 issuers / 36 observations / 12 food-country observations.')
    print(f'{len(detail_rows)} expense-component observations; all are memorandum-only.')
    for country in COUNTRIES:
        gg=[g for g in groups if g['country']==country]
        print(country, ' | '.join(f"{g['fiscal_year']}: COGS {g['cogs_pct_revenue']:.2f}%, SG&A {g['sga_pct_revenue']:.2f}%, CapEx {g['capex_pct_revenue']:.2f}%" for g in gg))

if __name__ == '__main__':
    main()
