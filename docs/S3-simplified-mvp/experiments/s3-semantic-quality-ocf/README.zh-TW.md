# Q_OCF_001 R2｜Semantic Candidate Quality 檢查

## 標題 Metadata 可行性

目前 Paragraph Cache 只有 ticker、filing_date、accession、source_url、id、locator、text，沒有 Heading／Body 欄位。原始 10-K 此批候選以 div／span 與 font-weight、italic 等樣式表示，沒有可直接作為所有標題的語義標籤。格式線索與前後文可供人工核對，但單靠樣式無法保證全文件的標題辨識正確；因此本次未建立可靠自動標題排除規則，也未依字數或 Evidence ID 排除候選。標題排除後的補位 Top 10／Top 15、品質改善幅度與新增／流失清單均未執行，不能宣稱有改善。

## 現有候選人工核對

| 候選 | 總數 | 直接解釋 | 背景 | 無關 | 標題 | 已核對目標 p0487 |
|---|---:|---:|---:|---:|---:|---|
| Original Top 10 | 10 | 1 | 2 | 3 | 4 | 1/1，第 4 |
| Requirement Top 10 | 10 | 0 | 5 | 0 | 5 | 0/1 |
| 雙 Query 去重合併 | 14 | 1 | 5 | 3 | 5 | 1/1，第 6 |

p0487 說明淨利、存貨與其他抵銷項目對營業現金流變動的影響。p0486、p0568、p0631、p0473、p0375 依原始 HTML 外觀及上下文人工判為標題。p0956、p0771、p0755、p0474、p0608 是現金流敏感度、避險、現金用途或現金管理背景。p0420、p0488、p0414 分別為營業利益率、投資現金流及門市費用，對本題原因解釋無直接支持。

這份分類只評估保存的 14 段。已核對證據 Recall 以目前指定的 p0487 為分母，不能擴大為整份財報的召回率。候選大量為背景或標題，顯示值得研究第二階段 reranking，但是否改善、成本與其他題目影響均未驗證。

## 下一步可行性

可從原始 HTML 建立保留 DOM 元素、樣式及上下文的候選標題標註，再以多份財報人工標註比較 false positive／false negative。需要可靠結果後才能重建排除標題的完整排名與比較，尤其 Requirement Query 目前僅保存前 15，完整 Query Embedding 未保存，無法離線補足所有過濾後候選。

本次未呼叫 Embedding 或 LLM，未修改正式 Pipeline、Parser、Question Bank、Golden Cases 或 Vector Cache。來源與排名見 ../s3-semantic-ablation-ocf/result.json。
