# Fraud and operational leakage — 2025–2026 cases

[Commercial overview](README.md) · [Technical workbench](../README.md)

Prepared **9 December 2026** for Everyware's commercial research.

**Commercial proposition: protect margin by making physical goods, documents and money match.** These cases illustrate losses that can arise at production, warehouse, distribution, procurement, payment and return handovers.

The summaries below describe reported allegations, police investigations and arrests at the time of publication. They do not establish final convictions, the prevalence of fraud across a sector, or fault by a company as a whole. Amounts are reported losses, not independent valuations. Control suggestions are Everyware's analysis; the articles do not establish that these technologies were implemented or would certainly have prevented each event.

## Reported cases

| Area | Article date and source | Reported mechanism and loss | Commercial question |
| --- | --- | --- | --- |
| Warehouse / finished goods | **3 Dec 2026 — detik** [1] | Police alleged that a warehouse custodian and driver removed **97 carpet rolls** outside company procedures. Reported loss: approximately **Rp1.7bn**. A mismatch between system stock and physical stock prompted a stocktake. | Can every goods movement be matched to an approved dispatch and an independent receiving record? |
| Production materials | **18 Jun 2026 — RRI** [2] | Police reported the arrest of a garment-workshop employee over alleged repeated theft of production fabric. No loss amount is quoted in this note. | Do material issues reconcile with finished output, approved scrap, returns and remaining stock? |
| Distribution / customer credit | **15 Oct 2026 — Polda Lampung** [3] | An employee allegedly sold **613 empty water containers**, kept the cash, and recorded fictitious credit transactions using stores that had not bought them. Reported loss: **Rp18.39m**. | Does the customer acknowledge the sale recorded as its debt? |
| Procurement / internal payment diversion | **9 Mar 2025 — ANTARA** [4] | Police alleged that a purchasing manager forged AC invoices and directed payments to his wife's account. Reported diversion: **Rp362.45m**. **The underlying police report dates to September 2024; the arrest/reporting update is from 2025.** | Do ordered goods, actual receipts, supplier identity and the beneficiary account agree? |
| Delivery / false loss reports | **3 Mar 2026 — detik** [5] | Police reported a fabricated robbery account after a driver allegedly transferred **285 cartons of milk** to another vehicle for resale. Reported loss: approximately **Rp50m**. This is a reported false incident, not evidence that an insurance claim was filed. | What independent records support a reported shortage or loss in transit? |
| Returns / claims between trading partners | **19 Jun 2025 — Polda Babel** [6] | Police described COD orders with fictitious addresses and returned electronics allegedly replaced by masonry and light-steel pieces. The courier reportedly bore **Rp311,556,400** in losses after the recipient platform complained. | Can the identity and condition of a return be traced across each handover? |
| External payment diversion | **31 Aug 2026 — Pusiknas Polri** [7] | An account of business email compromise described a US victim losing **US$350,325**, transferred to an Indonesian company account after business communications were manipulated. | Can a changed payment instruction bypass independent verification of the intended supplier? |

IDR figures remain in rupiah. The US-dollar amount is reported in USD; no new currency conversion is applied.

## Proposed controls and the role of technology

| Area | Digital control to establish first | Where AI / physical automation may help | Limit to keep visible |
| --- | --- | --- | --- |
| Warehouse dispatch | Give rolls, cartons or pallets an identifier; match dispatch authorization, gate exit and recipient acknowledgement. Separate issuing and approving authority. | Barcode/RFID scans, camera-assisted counts and automated checkpoint measurements can provide another observation of movements. | A scan proves a tag was read, not necessarily that all expected contents were present. |
| Production materials | Reconcile material received and issued against output, approved scrap, returns and stock. Define tolerances and record exceptions. | Scales and counters reduce manual entry; AI can prioritize unusual yield, scrap or adjustment patterns. | Product mix, moisture, process loss, recording delays and measurement error can explain differences. |
| Distribution credit | Reconcile container movements, store acknowledgements, credit balances and bank receipts. Confirm disputed balances through a known customer contact. | AI can compare invoices, customer histories and payment records to identify inconsistencies for review. | An overdue receivable alone does not establish a fictitious sale or fraud. |
| Procurement | Match **purchase order → goods received → invoice**. Independently verify supplier banking details and separately approve changes. | Document extraction can compare quantities, prices, duplicates and beneficiary details across records. | Deterministic checks and approvals remain necessary; plausible invoice text is not verification. |
| Delivery | Link loading counts, seal IDs, route events, carrier handovers and receiver counts to one shipment ID. | Sensors or cameras can record selected checkpoints; AI can assemble the event timeline and flag contradictory accounts. | GPS establishes a device's reported location, not the cargo's contents or a person's intent. |
| Returns / claims | Record serial numbers, seals, receipt inspection, authorized unpacking and the resolution of each claim. | Image comparison can assist inspection; automated counting/weighing can support high-volume checking. | Similar-weight substitutions can evade weighing. Images may be incomplete; human inspection may be needed. |
| Payments | Use independently verified beneficiary records, separate approvals and confirmation through an existing trusted contact when details change. | Flag account changes, lookalike domains and inconsistencies between invoices and approved vendor data. | AI cannot authenticate a payment request merely because it looks or sounds convincing. |

Pusiknas explicitly recommends confirming account changes through a separate, previously known communication channel; replying to the same compromised email thread is insufficient verification. [7]

Robotic handling may help standardize repetitive, high-volume handovers. Its value depends on the operation; physical measurement, sound transaction controls and independent checks are usually the immediate requirements.

## Anticipate, detect and support an investigation

- **Reduce opportunities:** separate requesting, approving, receiving and paying; verify counterparties; require documented handovers.
- **Detect discrepancies earlier:** compare independently generated records and send exceptions to an authorized reviewer.
- **Preserve evidence:** retain original documents and media, transaction IDs, timestamps, actor identities, approval records and change history. Restrict alteration and retain corrections as subsequent events.
- **Support human findings:** assemble shipment-by-shipment records for investigation, recovery or a commercial dispute. An anomaly or AI alert does not itself prove dishonest intent.

Records that all originate from the same unverified entry can repeat the same error. The useful control is reconciliation against independent observations or confirmations. Access controls and preserved originals also matter; a timestamp or file hash alone cannot establish that the original event was truthful.

GS1's **EPCIS** is an established reference for recording what happened to an item, when, where and in which business context, including certain sensor information. It provides a useful design model for connecting warehouse, delivery and customer events. This note does not claim EPCIS implementation or certification. [8]

## Relevance to Everyware

A **future demonstration** could add an item leaving the virtual conveyor without an approved dispatch, or a return whose identity differs from the original shipment. The dashboard would identify the mismatch and show the supporting event records.

Those scenarios and fraud controls are proposals, not delivered features. Technical implementation, Modbus/MQTT connectivity and QNX validation retain the status in the [main README](../README.md). The virtual workbench is not a deployed fraud-prevention or industrial safety product.

The water-container case is particularly relevant to a distributor relationship system: a physical diversion was allegedly represented as customer credit. It motivates customer-confirmed balances and movement-to-payment reconciliation, without presuming that ordinary late payment indicates fraud.

Possible original commercial copy:

- **Warehouse:** “Stok di sistem belum tentu stok di gudang. Cocokkan barang, izin keluar, dan penerima.”
- **Distribution:** “Penjualan tercatat. Barang terkirim. Apakah toko mengakui transaksinya?”
- **Executive:** “Saat biaya naik, pastikan margin tidak ikut bocor.”

Measure a pilot using confirmed discrepancies, time to detect and resolve them, recovery or avoided loss, false alerts, integration cost and ongoing support. These cases provide no defensible universal savings percentage.

## Sources

All source summaries are paraphrased. Article dates are publication dates unless otherwise stated; case status above reflects the cited report.

1. **detikNews, 3 December 2026.** [Curi 97 Rol Karpet Senilai Rp 1,7 M, 2 Karyawan Pabrik di Banten Ditangkap](https://news.detik.com/berita/d-8781920/curi-97-rol-karpet-senilai-rp-1-7-m-2-karyawan-pabrik-di-banten-ditangkap). Police account of warehouse removal, inventory reconciliation and reported loss.
2. **RRI, 18 June 2026.** [Karyawan Konveksi di Tambora Ditangkap Usai Curi Kain, Uangnya Dipakai Judi Online](https://rri.co.id/jakarta/regional/2502834/karyawan-konveksi-di-tambora-ditangkap-usai-curi-kain-uangnya-dipakai-judi-online). Police account of alleged production-fabric theft.
3. **Tribratanews Polda Lampung, 15 October 2026.** [Gelapkan 613 Galon Kosong Perusahaan, Karyawan Swasta di Bandar Lampung Ditangkap](https://tribratanews.lampung.polri.go.id/detail-post/gelapkan-613-galon-kosong-perusahaan-karyawan-swasta-di-bandar-lampung-ditangkap). Official account of alleged container diversion and fictitious credit notes.
4. **ANTARA, 9 March 2025.** [Sempat buron, Polisi tangkap manajer gelapkan ratusan juta di Bogor](https://www.antaranews.com/berita/4698477/sempat-buron-polisi-tangkap-manajer-gelapkan-ratusan-juta-di-bogor). Arrest update concerning an underlying September 2024 police report.
5. **detikNews, 3 March 2026.** [Sopir Ekspedisi di Bogor Pura-pura Dibegal, Ternyata Gasak 285 Dus Susu](https://news.detik.com/berita/d-8381685/sopir-ekspedisi-di-bogor-pura-pura-dibegal-ternyata-gasak-285-dus-susu). Police account of alleged cargo diversion and a fabricated robbery report.
6. **Tribratanews Polda Babel, 19 June 2025.** [Aksi Pencurian Di Kantor JNE Terungkap, Buser Naga Tangkap Pelaku](https://tribratanews.babel.polri.go.id/2025/06/19/aksi-pencurian-di-kantor-jne-terungkap-buser-naga-tangkap-pelaku/). Official account of COD orders, return substitution and reported loss.
7. **Pusiknas Bareskrim Polri, 31 August 2026.** [Waspada Penipuan Email Bisnis, Jangan Lengah hingga Salah Transfer Uang](https://pusiknas.polri.go.id/detail_artikel/waspada_penipuan_email_bisnis,_jangan_lengah_hingga_salah_transfer_uang). Official BEC case summary and payment-verification guidance.
8. **GS1, updated 30 May 2025.** [What is Electronic Product Code Information Services (EPCIS)?](https://support.gs1.org/support/solutions/articles/43000755325-what-is-electronic-product-code-information-services-epcis-). Primary reference for supply-chain event records; not a fraud case.
