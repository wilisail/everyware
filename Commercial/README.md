# Commercial — Everyware: Garbage Collector

[Fraud cases and controls](FRAUD_CASES.md) · [PDF slides](Everyware-Commercial-FY2024-FY2025.pdf) · [Editable slides](https://chatgpt.com/space/page_5acf99539fd481918e1d3f6da739db20) · [Full company comparison](COMPARISON.md) · [Expense details](EXPENSE_DETAILS.md) · [Methodology](METHODOLOGY.md) · [Sources](SOURCES.md)

[![Open the 20-slide Commercial PDF](slides-preview.png)](Everyware-Commercial-FY2024-FY2025.pdf)

**Commercial question:** Where can connected equipment and AI create measurable operating value, and how should we sell it? This is a separate commercial research section of the virtual conveyor workbench.

## Article note: the budget becomes the workflow

In [“Sarah’s Wager” by Dom Cooke, Colossus, July 2026](https://colossus.com/article/sarah-guo-conviction/), Mike Vernal recalls Jensen Huang expanding the technology opportunity from corporate software budgets toward “essentially all of OpEx and all of CapEx.” The article also follows Sarah Guo’s argument that builders still have to place agents inside actual clinical, legal, support, finance and manufacturing workflows. Her mother’s advice emphasises people and sales management.

Our reading: sell a result that a factory, warehouse or shop already wants—fewer mis-sorts, less rework, faster exception response, reliable throughput—then make the technology fit its equipment and operating practices. AI, controllers, HMI and messaging are tools for delivering that result. Distribution, implementation, trust and operator adoption determine whether it is bought and used.

**The spending base is not AI vendor revenue.** Most materials, wages and plant investment cannot simply become software revenue, and no savings percentage follows automatically from the article. A buyer needs a bounded use case, measured benefit, integration cost, accountable support and a payback case.

## What the FY2024–FY2025 comparison actually shows

The six-country food/beverage core has two listed issuers per country. Figures below are revenue-weighted company-group ratios, not national industry averages.

| Issuer domicile (2 firms each) | SG&A / sales 2024 | SG&A / sales 2025 | Cash CapEx / sales 2024 | Cash CapEx / sales 2025 |
| --- | ---: | ---: | ---: | ---: |
| Indonesia | 13.89% | 13.62% | 3.65% | 4.20% |
| Malaysia | 18.32% | 18.12% | 4.71% | 6.94% |
| Thailand | 15.36% | 16.51% | 5.24% | 5.21% |
| Vietnam | 14.85% | 14.64% | 2.70% | 3.48% |
| Philippines | 17.48% | 17.00% | 4.58% | 5.33% |
| USA | 20.60% | 19.18% | 4.18% | 3.45% |

**Hypothesis 1 — Indonesia has higher OpEx/revenue:** not supported by this food sample. Indonesia’s SG&A ratio is lower than the other five groups in both years. A textile contrast does show Trisula above Thanh Cong, but branded retail versus export manufacturing is a major confounder.

**Hypothesis 2 — Vietnam and Malaysia have stronger CapEx:** Malaysia’s food sample has higher cash CapEx/sales than Indonesia in both years, led by F&N’s expansion; Vietnam’s is lower in both years. The evidence does not support the combined claim. Gajah Tunggal’s 2025 cash CapEx/sales is 12.85%, above Goodyear’s 4.52%: sector and investment cycle matter.

**Geography matters:** V.S. Industry is Malaysian-listed, but its FY2025 expansion includes the Philippines. These group accounts cannot identify destination-country industrial investment.

## Fraud and operational leakage

[Read the 2025–2026 fraud cases and proposed controls](FRAUD_CASES.md): seven reported cases covering production materials, warehouse stock, distribution credit, procurement, delivery, returns and external payment diversion.

The commercial question is whether goods, documents and money reconcile across independent handovers. The note separates reported allegations and losses from our proposed digital, AI and hardware controls. It does not infer fraud from company margins or claim that these controls are already implemented in Everyware.

## How to use this in a pitch

| Buyer budget / problem | Everyware direction | What must be verified before pricing |
| --- | --- | --- |
| Production COGS: rejects, rework, stoppages | Sensor/camera-assisted classification, visible jams and exception records | Baseline rejects, defect cost, uptime and throughput; safe controller behaviour |
| Selling/admin: slow follow-up, stock and order exceptions | Workflow assistance and traceable hand-offs across warehouse/shop systems | Time saved per task, accuracy, adoption and permission boundaries |
| CapEx: expensive replacement or delayed capacity | Test controls virtually; consider a bounded retrofit before replacing a line | Actual installed cost, integration effort, capacity bottleneck and payback |
| Implementation and distribution | Work with factory operators, machine integrators and maintenance partners | Procurement lead time, support responsibility, commissioning and training |

The current conveyor is a **virtual learning/demo tool**, not a production industrial control or safety system. Real Modbus/MQTT and QNX evidence retain the status stated in the main project README. Commercial research does not change those technical claims. Later camera/AI functionality requires its own testing; no AI accuracy, factory savings or production deployment is claimed here.

## Illustrative pilot economics — assumptions, not a forecast

A hypothetical line with $20m annual sales loses 1% of sales to a defined reject/rework problem ($200k). If a pilot verifies a 25% reduction in that loss, annual gross benefit is $50k. Subtract $10k annual software/support for $40k recurring net benefit; $30k one-time integration/sensors gives **9 months simple payback**. This ignores taxes, financing, ramp-up and discounting. Every input needs buyer validation. The revenue-sized illustration is not derived from a claim that all COGS or payroll is addressable.

## Coverage and files

- **Food/beverage:** Mayora, Indofood CBP; Nestlé Malaysia, F&N Holdings; Thai President Foods, Srinanaporn; Vinamilk, Masan Consumer; Monde Nissin, Century Pacific; Hershey, Mondelēz.
- **Tyres:** Gajah Tunggal and Goodyear. **Electronics/EMS:** V.S. Industry and IMI. **Textiles/garments:** Trisula and Thanh Cong.
- [comparison.csv](comparison.csv): all 36 issuer-years, exact original amounts, USD/Rp displays and revenue ratios.
- [expense_detail.csv](expense_detail.csv): 72 non-additive component observations, with payroll/marketing/office scope.
- [food_country_comparison.csv](food_country_comparison.csv): transparent two-issuer weighted comparisons.
- [raw_data.json](raw_data.json), [fx_rates.json](fx_rates.json), [analyze.py](analyze.py): reproducible inputs and calculations.
- [20-slide PDF](Everyware-Commercial-FY2024-FY2025.pdf), [slide outline and data](SLIDES.md), [editable slide deck](https://chatgpt.com/space/page_5acf99539fd481918e1d3f6da739db20).

IDR stays in rupiah; other currencies are translated to USD using documented annual averages. Public reports do not consistently isolate office-only overhead or all-company marketing/payroll. NR means not separately disclosed/extracted, not zero. See the methodology before citing a country comparison.

Prepared 9 December 2026. [Return to the technical workbench](../README.md).