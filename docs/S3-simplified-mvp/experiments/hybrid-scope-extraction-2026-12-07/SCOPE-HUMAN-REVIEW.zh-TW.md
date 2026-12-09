# 七項財務範圍定義｜待人工核對

以下預期值由 AI 初步整理，尚未經專案開發者核准；清單不是完整 Golden Set。空的涵蓋／排除欄代表片段未確認，不能視為不存在。

## CAT｜consolidated

- 原文：The consolidated financial statements include the accounts of Caterpillar Inc. and its subsidiaries where we have a controlling financial interest.
- 預期名稱：Caterpillar consolidated
- 預期類型：`consolidated`
- 明示涵蓋：Caterpillar Inc., subsidiaries where there is a controlling financial interest
- 明示排除：未確認
- 來源：`0000018230-26-000008`、`id:f-476-2/event:10`、`us-gaap:OrganizationConsolidationAndPresentationOfFinancialStatementsDisclosureAndSignificantAccountingPoliciesTextBlock`
- 狀態：待人工核准

## CAT｜exclusion

- 原文：Machinery, Power & Energy (MP&E) – We define MP&E as Caterpillar Inc. and its subsidiaries, excluding Financial Products. MP&E's information relates to the design, manufacturing and marketing of our products.
- 預期名稱：Machinery, Power & Energy (MP&E)
- 預期類型：`non_consolidated`
- 明示涵蓋：Caterpillar Inc., its subsidiaries
- 明示排除：Financial Products
- 來源：`0000018230-26-000008`、`id:f-476-1/event:3`、`us-gaap:OrganizationConsolidationAndPresentationOfFinancialStatementsDisclosureAndSignificantAccountingPoliciesTextBlock`
- 狀態：待人工核准

## CAT｜segments

- 原文：We have five operating segments, of which four are reportable segments. Following is a brief description of our reportable segments and the business activities included in the All Other Segment:
- 預期名稱：CAT reportable segments
- 預期類型：`unknown`
- 明示涵蓋：未確認
- 明示排除：未確認
- 來源：`0000018230-26-000008`、`id:f-3311-2/event:10`、`us-gaap:SegmentReportingDisclosureTextBlock`
- 狀態：待人工核准

## AAPL｜consolidated

- 原文：The consolidated financial statements include the accounts of Apple Inc. and its wholly owned subsidiaries. The preparation of these consolidated financial statements and accompanying notes in conformity with GAAP requires the use of management estimates. Certain prior period amounts in the notes to consolidated financial statements have been reclassified to conform to the current period’s presentation.
- 預期名稱：Apple consolidated
- 預期類型：`consolidated`
- 明示涵蓋：Apple Inc., wholly owned subsidiaries
- 明示排除：未確認
- 來源：`0000320193-25-000079`、`id:f-361-1/event:2`、`us-gaap:BasisOfPresentationAndSignificantAccountingPoliciesTextBlock`
- 狀態：待人工核准

## AAPL｜segments

- 原文：The Company’s reportable segments consist of the Americas, Europe, Greater China, Japan and Rest of Asia Pacific. Americas includes both North and South America. Europe includes European countries, as well as India, the Middle East and Africa. Greater China includes China mainland, Hong Kong and Taiwan. Rest of Asia Pacific includes Australia, New Zealand and those Asian countries not included in the Company’s other reportable segments. Although the reportable segments provide similar hardware and software products and similar services, each one is managed separately to better align with the location of the Company’s customers and distribution partners and the unique market dynamics of each geographic region.
- 預期名稱：Apple reportable segments
- 預期類型：`unknown`
- 明示涵蓋：Americas, Europe, Greater China, Japan, Rest of Asia Pacific
- 明示排除：未確認
- 來源：`0000320193-25-000079`、`id:f-1013-1/event:2`、`us-gaap:SegmentReportingDisclosureTextBlock`
- 狀態：待人工核准

## WMT｜consolidated

- 原文：The Consolidated Financial Statements include the accounts of Walmart and its subsidiaries as of and for the fiscal years ended January 31, 2025 ("fiscal 2025"), January 31, 2024 ("fiscal 2024") and January 31, 2023 ("fiscal 2023"). Intercompany accounts and transactions have been eliminated in consolidation. The Company consolidates variable interest entities where it has been determined that the Company is the primary beneficiary of those entities' operations. Investments in common stock or in-substance common stock for which the Company exercises significant influence but does not have control are accounted for under the equity method. These variable interest entities and equity method investments are immaterial to the Company's Consolidated Financial Statements.
- 預期名稱：Walmart consolidated
- 預期類型：`consolidated`
- 明示涵蓋：Walmart, its subsidiaries
- 明示排除：未確認
- 來源：`0000104169-25-000021`、`id:f-476-1/event:5`、`us-gaap:OrganizationConsolidationAndPresentationOfFinancialStatementsDisclosureTextBlock`
- 狀態：待人工核准

## WMT｜segments

- 原文：The Company's operations comprise three reportable segments: Walmart U.S., Walmart International and Sam's Club U.S.
- 預期名稱：Walmart reportable segments
- 預期類型：`unknown`
- 明示涵蓋：Walmart U.S., Walmart International, Sam's Club U.S.
- 明示排除：未確認
- 來源：`0000104169-25-000021`、`id:f-476-1/event:3`、`us-gaap:OrganizationConsolidationAndPresentationOfFinancialStatementsDisclosureTextBlock`
- 狀態：待人工核准
