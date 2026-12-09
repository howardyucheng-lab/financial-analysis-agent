# 02｜Citation Quality Evaluation

三個 runtime 共 16 條主張，逐主張、逐引用、逐原子主張評分。評分時核對原始財報，不依賴模型的自評結果。所有數字都附分子、分母、runtime 與輸出位置，詳見 [04-benchmark.json](04-benchmark.json)。樣本小，每家公司只跑一次，**不代表系統整體準確率**。

**錨點說明**：原表列的引用有 iXBRL 錨點（`#f-NNN`）。MD&A 段落沒有原生錨點，以段落 ID（`{accession}-live-pNNNN`）加上 section_path 定位，可以用保存的 `*-passages.json` 或解析器重現。

| Runtime | 主張 | 原子主張（原文支持） | 原子主張（要求口徑） | Validity | Entailment（句子） | Entailment（口徑） | 口徑一致 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ddeed15d | 6 | 20/20 | 20/20 | 8/8 | 8/8 | 8/8 | 6/6 |
| ac22c780 | 5 | 20/20 | 20/20 | 8/8 | 8/8 | 8/8 | 5/5 |
| bb9bd377 | 5 | 21/21 | 19/21 | 5/5 | 5/5 | 4/5 | 4/5 |

### ddeed15d/MDLZ/Q_OPM_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said consolidated operating income margin decreased from 17.4% in fiscal 2024 to 9.2% in fiscal 2025, a decline of about 8.2 percentage points.
- 原子主張：FY2024 operating margin 17.4%（Fully）；FY2025 operating margin 9.2%（Fully）；Decline about 8.2pp（Fully）
- 引用 `0001628280-26-005345-live-p0352`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Imp
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- 引用 `0001628280-26-005345-t0086-r003`｜section_path：income statement, table 86, row 3｜Python 授權：structured_row（R1 original statement row verified by Python）
  - 原文：Net revenues: 2024-12-31 USD 36441000000 (visible 36,441); 2025-12-31 USD 38537000000 (visible 38,537)
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-76 https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-75
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- 引用 `0001628280-26-005345-t0086-r011`｜section_path：income statement, table 86, row 11｜Python 授權：structured_row（R1 original statement row verified by Python）
  - 原文：Operating income: 2024-12-31 USD 6345000000 (visible 6,345); 2025-12-31 USD 3548000000 (visible 3,548)
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-97 https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-96
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ddeed15d/MDLZ/Q_OPM_001/C2

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management explained that the fiscal 2025 versus fiscal 2024 decline in consolidated operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items, and higher costs incurred for the ERP System Implementation program.
- 原子主張：Driver: mark-to-market derivatives（Fully）；Driver: lower Adjusted OI margin（Fully）；Driver: acquisition-related items（Fully）；Driver: ERP implementation costs（Fully）
- 引用 `0001628280-26-005345-live-p0352`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Imp
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ddeed15d/MDLZ/Q_OPM_001/C3

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said the fiscal 2025 margin decline was partially offset by lower restructuring charges and lower intangible asset impairment charges.
- 原子主張：Offset: lower restructuring charges（Fully）；Offset: lower impairment charges（Fully）
- 引用 `0001628280-26-005345-live-p0352`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Imp
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ddeed15d/MDLZ/Q_REV_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management reported that net revenues increased by $2,096 million, or 5.8%, to $38,537 million in fiscal year 2025 from fiscal year 2024, and noted that Organic Net Revenue increased by $1,571 million, or 4.3%, to $37,946 million.
- 原子主張：Net revenues +$2,096M（Fully）；+5.8%（Fully）；FY2025 $38,537M（Fully）；Organic +$1,571M（Fully）；Organic +4.3%（Fully）；Organic $37,946M（Fully）
- 引用 `0001628280-26-005345-live-p0343`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Net Revenues – Net revenues increased $2,096 million (5.8%) to $38,537 million in 2025, and Organic Net Revenue increased $1,571 million (4.3%) to $37,946 million (1). Emerging markets net revenues increased 8.5% and emerging markets Organic Net Revenue increased 7.2% (1). Developed markets net revenues increased 4.0% and developed markets Organic Net Revenue increased 2.5% (1). The underlying cha
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ddeed15d/MDLZ/Q_REV_001/C2

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said emerging markets net revenues increased 8.5% and developed markets net revenues increased 4.0% in fiscal year 2025, with Organic Net Revenue increasing 7.2% in emerging markets and 2.5% in developed markets.
- 原子主張：Emerging markets +8.5%（Fully）；Developed markets +4.0%（Fully）；EM Organic +7.2%（Fully）；DM Organic +2.5%（Fully）
- 引用 `0001628280-26-005345-live-p0343`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Net Revenues – Net revenues increased $2,096 million (5.8%) to $38,537 million in 2025, and Organic Net Revenue increased $1,571 million (4.3%) to $37,946 million (1). Emerging markets net revenues increased 8.5% and emerging markets Organic Net Revenue increased 7.2% (1). Developed markets net revenues increased 4.0% and developed markets Organic Net Revenue increased 2.5% (1). The underlying cha
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：Market subsets are named as such, not presented as company-wide.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ddeed15d/MDLZ/Q_REV_001/C3

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management stated that the underlying changes in net revenues and Organic Net Revenue are detailed below, but the provided passage does not itself specify the detailed drivers or offsets behind the revenue change.
- 原子主張：Management says changes are detailed below（Fully）
- 引用 `0001628280-26-005345-live-p0343`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Net Revenues – Net revenues increased $2,096 million (5.8%) to $38,537 million in 2025, and Organic Net Revenue increased $1,571 million (4.3%) to $37,946 million (1). Emerging markets net revenues increased 8.5% and emerging markets Organic Net Revenue increased 7.2% (1). Developed markets net revenues increased 4.0% and developed markets Organic Net Revenue increased 2.5% (1). The underlying cha
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：Meta-statement that the passage gives no drivers is excluded from atoms; drivers exist in p0338 (question-level gap).
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ac22c780/MDLZ/Q_OPM_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said consolidated operating margin decreased from 17.4% in fiscal 2024 to 9.2% in fiscal 2025, a decline of about 8.2 percentage points.
- 原子主張：FY2024 operating margin 17.4%（Fully）；FY2025 operating margin 9.2%（Fully）；Decline about 8.2pp（Fully）
- 引用 `0001628280-26-005345-live-p0352`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Imp
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- 引用 `0001628280-26-005345-t0086-r003`｜section_path：income statement, table 86, row 3｜Python 授權：structured_row（R1 original statement row verified by Python）
  - 原文：Net revenues: 2024-12-31 USD 36441000000 (visible 36,441); 2025-12-31 USD 38537000000 (visible 38,537)
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-76 https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-75
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- 引用 `0001628280-26-005345-t0086-r011`｜section_path：income statement, table 86, row 11｜Python 授權：structured_row（R1 original statement row verified by Python）
  - 原文：Operating income: 2024-12-31 USD 6345000000 (visible 6,345); 2025-12-31 USD 3548000000 (visible 3,548)
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-97 https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-96
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ac22c780/MDLZ/Q_OPM_001/C2

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management explained that the fiscal 2025 decrease in consolidated operating margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items, and higher costs incurred for the ERP System Implementation program, partially offset by lower restructuring charges and lower intangible asset impairment charges.
- 原子主張：Driver: mark-to-market derivatives（Fully）；Driver: lower Adjusted OI margin（Fully）；Driver: acquisition-related items（Fully）；Driver: ERP implementation costs（Fully）；Offset: lower restructuring charges（Fully）；Offset: lower impairment charges（Fully）
- 引用 `0001628280-26-005345-live-p0352`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Imp
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ac22c780/MDLZ/Q_REV_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said net revenues increased in 2025, driven by higher net pricing, incremental net revenue from the November 1, 2024 acquisition of Evirth, and favorable currency-related items, partially offset by unfavorable volume/mix and lapping prior-year net revenue from a short-term distributor agreement related to the sale of the developed market gum business.
- 原子主張：Driver: higher net pricing（Fully）；Driver: Evirth acquisition（Fully）；Driver: favorable currency（Fully）；Offset: unfavorable volume/mix（Fully）；Offset: lapping distributor agreement（Fully）
- 引用 `0001628280-26-005345-live-p0338`｜section_path：Item 7. MD&A > Summary of Results｜Python 授權：direct（company_level_section）
  - 原文：Net Revenues – Net revenues were approximately $38.5 billion in 2025 and $36.4 billion in 2024, an increase of 5.8% in 2025. Net revenues increased in 2025, driven by higher net pricing, incremental net revenue from our November 1, 2024 acquisition of Evirth and favorable currency-related items, as several currencies we operate in strengthened relative to the U.S. dollar compared to exchange rates
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ac22c780/MDLZ/Q_REV_001/C2

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management reported that net revenues increased by $2,096 million, or 5.8%, to $38,537 million in fiscal 2025.
- 原子主張：Net revenues +$2,096M（Fully）；+5.8%（Fully）；FY2025 $38,537M（Fully）
- 引用 `0001628280-26-005345-live-p0343`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：partial（explicit_consolidated）
  - 原文：Net Revenues – Net revenues increased $2,096 million (5.8%) to $38,537 million in 2025, and Organic Net Revenue increased $1,571 million (4.3%) to $37,946 million (1). Emerging markets net revenues increased 8.5% and emerging markets Organic Net Revenue increased 7.2% (1). Developed markets net revenues increased 4.0% and developed markets Organic Net Revenue increased 2.5% (1). The underlying cha
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- 引用 `0001628280-26-005345-t0086-r003`｜section_path：income statement, table 86, row 3｜Python 授權：structured_row（R1 original statement row verified by Python）
  - 原文：Net revenues: 2024-12-31 USD 36441000000 (visible 36,441); 2025-12-31 USD 38537000000 (visible 38,537)
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-76 https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm#f-75
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### ac22c780/UNP/Q_OCF_001/C1

- 公司／期間：UNP｜FY2024→FY2025 (2025-12-31)
- 主張：Management said cash provided by operating activities decreased in fiscal 2025 compared to fiscal 2024 due to the timing of payments to taxing authorities and purchased tax credits.
- 原子主張：OCF decreased FY2025 vs FY2024（Fully）；Cause: timing of tax payments（Fully）；Cause: purchased tax credits（Fully）
- 引用 `0000100885-26-000037-live-p0265`｜section_path：Item 7. MD&A > LIQUIDITY AND CAPITAL RESOURCES > Operating activities｜Python 授權：direct（company_level_section）
  - 原文：Cash provided by operating activities decreased in 2025 compared to 2024 due to timing of payments to taxing authorities and purchased tax credits.
  - 來源：https://www.sec.gov/Archives/edgar/data/100885/000010088526000037/unp-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：Faithful; the p0212 offset (bonus depreciation, about $300M) is a question-level gap.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### bb9bd377/MDLZ/Q_OPM_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said consolidated operating income margin decreased from 17.4% in fiscal 2024 to 9.2% in fiscal 2025, and explained that the decline was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items, and higher costs incurred for the ERP System Implementation program, partially offset by lower restructuring charges and lower intangible asset impairment charges.
- 原子主張：FY2024 operating margin 17.4%（Fully）；FY2025 operating margin 9.2%（Fully）；Driver: mark-to-market derivatives（Fully）；Driver: lower Adjusted OI margin（Fully）；Driver: acquisition-related items（Fully）；Driver: ERP implementation costs（Fully）；Offset: lower restructuring charges（Fully）；Offset: lower impairment charges（Fully）
- 引用 `0001628280-26-005345-live-p0352`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：direct（explicit_consolidated）
  - 原文：Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Imp
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### bb9bd377/MDLZ/Q_REV_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said net revenues increased in fiscal 2025, driven by higher net pricing, incremental net revenue from the November 1, 2024 acquisition of Evirth, and favorable currency-related items, partially offset by unfavorable volume/mix and lapping prior-year net revenue from a short-term distributor agreement related to the sale of the developed market gum business.
- 原子主張：Driver: higher net pricing（Fully）；Driver: Evirth acquisition（Fully）；Driver: favorable currency（Fully）；Offset: unfavorable volume/mix（Fully）；Offset: lapping distributor agreement（Fully）
- 引用 `0001628280-26-005345-live-p0338`｜section_path：Item 7. MD&A > Summary of Results｜Python 授權：direct（company_level_section）
  - 原文：Net Revenues – Net revenues were approximately $38.5 billion in 2025 and $36.4 billion in 2024, an increase of 5.8% in 2025. Net revenues increased in 2025, driven by higher net pricing, incremental net revenue from our November 1, 2024 acquisition of Evirth and favorable currency-related items, as several currencies we operate in strengthened relative to the U.S. dollar compared to exchange rates
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：All atoms supported verbatim or by direct arithmetic.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### bb9bd377/MDLZ/Q_OPI_001/C1

- 公司／期間：MDLZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said that, for fiscal 2025 versus fiscal 2024, currency-related items—specifically favorable currency translation rate changes and the impact of extreme pricing in Argentina—increased consolidated operating income by $94 million.
- 原子主張：Currency items increased operating income by $94M（Fully）；Cause: favorable currency translation（Fully）；Cause: extreme pricing in Argentina（Fully）
- 引用 `0001628280-26-005345-live-p0351`｜section_path：Item 7. MD&A > Consolidated Results of Operations｜Python 授權：partial（explicit_consolidated）
  - 原文：Currency-related items, due to favorable currency translation rate changes and the impact of extreme pricing in Argentina increased operating income by $94 million. Favorable currency translation rate changes were primarily due to the strength of several currencies relative to the U.S. dollar, including the euro, Russian ruble and British pound sterling, partially offset by the strength of the U.S
  - 來源：https://www.sec.gov/Archives/edgar/data/1103982/000162828026005345/mdlz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：Faithful, but it is an offset to a $2,797M decline; the main drivers (p0349, p0350) are missing. Gap marked partial.
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### bb9bd377/UNP/Q_OCF_001/C1

- 公司／期間：UNP｜FY2024→FY2025 (2025-12-31)
- 主張：Management said cash provided by operating activities decreased in fiscal 2025 compared with fiscal 2024 due to the timing of payments to taxing authorities and purchased tax credits.
- 原子主張：OCF decreased FY2025 vs FY2024（Fully）；Cause: timing of tax payments（Fully）；Cause: purchased tax credits（Fully）
- 引用 `0000100885-26-000037-live-p0265`｜section_path：Item 7. MD&A > LIQUIDITY AND CAPITAL RESOURCES > Operating activities｜Python 授權：direct（company_level_section）
  - 原文：Cash provided by operating activities decreased in 2025 compared to 2024 due to timing of payments to taxing authorities and purchased tax credits.
  - 來源：https://www.sec.gov/Archives/edgar/data/100885/000010088526000037/unp-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✓
- Completeness：✓｜Faithfulness：✓｜口徑一致：✓｜錯誤授權：否
- 理由：p0212 offset still missing (Known Limitation).
- 狀態：Human-approved 2026-12-09 (approval package A/B)

### bb9bd377/VZ/Q_NET_001/C1

- 公司／期間：VZ｜FY2024→FY2025 (2025-12-31)
- 主張：Management said the change in consolidated net income during fiscal year 2025 compared with fiscal year 2024 was primarily due to the factors discussed above in connection with consolidated operating revenues and consolidated operating expenses.
- 原子主張：Consolidated net income change attributed to revenue factors（Fully）；Consolidated net income change attributed to operating-expense factors（Fully）
- 引用 `0000732712-26-000007-live-p0263`｜section_path：FORM 10-K > Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA｜Python 授權：direct（explicit_consolidated）
  - 原文：The changes in Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA in the table above during 2025 compared to 2024 were primarily a result of the factors described above in connection with consolidated operating revenues and consolidated operating expenses.
  - 來源：https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm
  - Validity：✓｜Entailment（句子）：✓｜Entailment（要求口徑）：✗
- Completeness：✓｜Faithfulness：✓｜口徑一致：✗｜錯誤授權：是
- 理由：The claim itself names consolidated net income, as the source does. The answer shows attributable-to-Verizon values without noting that Consolidated Net Income includes noncontrolling interests (P4a). Golden: Partial; system authorized as direct.
- 狀態：Human-approved 2026-12-09 (approval package A/B)
