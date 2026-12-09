# Stage 6 架構圖與資料流

## A15 對照組

```mermaid
flowchart LR
 F["固定 10-K"] --> P["Python 敘述分段及表格列序列化"]
 P --> V["Embedding 索引：文字、向量、來源"]
 Q["Question Bank：原始問句與 R1/R2"] --> E["原始問句向量"]
 E --> R["Python cosine 全域排序及去重"]
 V --> R
 R --> A["A15：敘述與表格共用 15 位"]
 A --> L["LLM 逐項評估"]
 Q --> L
 L --> K["Python 欄位及引用檢查"]
 A --> G["LLM 產生答案"]
 K --> G
 G --> C["Python 將引用 ID 對回候選"]
```

A15 定義來自同池的全域 cosine 排名。這個對照臂沒有 Cross-Encoder。原始 S3 的其他實驗曾測重排、補查和數值上下文，不能把那些階段一起算成這組 A15。[對照檢索程式](../s3-stage6c-integration/e2e/stage6c_retrieve.py) · [配對回答入口](../s3-stage6c-integration/final/stage6c_final.py)

## Stage 6C 固定案例的實際執行順序

```mermaid
flowchart TD
 Q["固定題庫及 R1/R2"] --> M["Canonical Mapping：報表、科目、期間"]
 F["固定 10-K 與 SEC 快照"] --> IV["從原表定位 iXBRL fact"]
 M --> IV
 S["Company Facts：同 accession/context 有唯一值"] --> V["原表比對與數值驗證"]
 IV --> V
 P["HTML Parser 備援：正規化單位與日期"] --> V
 V -->|"無法確認"| U["Unresolved"]
 V -->|"Verified"| A["6C Adapter：財務列、來源及 Python 指標"]
 Q --> E["原始 Question Embedding"]
 E --> R["Paragraph 候選前 30"]
 R --> X["固定 Cross-Encoder：原始問句與原文"]
 X --> B["Python Merger：先保護 R1，再補語意段落"]
 A --> B
 B -->|"容量不足"| O["Overflow：列出 IDs 及缺少的 Requirement"]
 B --> L["LLM 逐項 Evidence Evaluation"]
 A --> L
 L --> K["Python 口徑限制及 Gap Registry"]
 K --> G["LLM 答案：引用還原及不相容主張攔截"]
 A --> Y["離線 Python 固定組裝已驗證數值"]
 G --> Y
 Y --> H["保存答案／缺口，再逐項原文覆核及定稿"]
```

6B 先在封存文件上執行驗證，再由 6C Adapter 讀取保存結果。定稿是對已保存答案做離線組裝與覆核，尚未成為正式 Graph 的單一執行入口。[6B 原型](../s3-stage6b-cross-company/stage6b_prototype.py) · [Adapter](../s3-stage6c-integration/stage6c_adapter.py) · [重排](../s3-stage6c-integration/e2e/stage6c_rerank.py) · [組裝重播](../s3-stage6c-integration/final/assembly/replay.py)

## 差異對照

```mermaid
flowchart LR
 subgraph A["A15"]
  A1["原始問句 cosine"] --> A2["全域 15 段競爭"] --> A3["依入選內容讓 LLM 作答"]
 end
 subgraph B["Stage 6C"]
  B1["已驗證數值列"] --> B3["保護條件與 15 段合併"]
  B2["語意候選重排"] --> B3
  B3 --> B4["逐項評估與口徑檢查"]
  B4 --> B5["保存生成主張與缺口"]
  B1 --> B6["Python 確定性財務輸出"]
  B5 --> B7["原文覆核後定稿"]
  B6 --> B7
 end
```
