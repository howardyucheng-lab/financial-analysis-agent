"""LABELLING.zh-TW.md (evidence only: no model answer, no earlier decision, no suggestion) and an empty labels.json.   python build_labelling.py"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from cases import CASES, FILINGS
HERE = Path(__file__).resolve().parent; EXP = HERE.parent
QUESTION = {"Q_REV_001": ("營收", "全公司總營收"), "Q_OPI_001": ("營業利益", "全公司營業利益（金額，不是比率）"), "Q_OPM_001": ("營業利益率", "全公司營業利益率（比率，不是金額）"), "Q_NET_001": ("淨利", "歸屬母公司股東的淨利"), "Q_INT_001": ("利息費用", "利息費用（總額，不是扣除利息收入或資本化利息後的淨額）"), "Q_OCF_001": ("營業現金流", "營業活動淨現金流入")}
GIST = {  # what the passage says, in short; written before any label exists, without a judgement
    "KO": {451: "毛利率從 59.5% 升到 61.1%，主要因為漲價和裝瓶業務轉為特許經營，部分被匯率和原物料成本抵銷。", 453: "銷售及管理費用增加 6.10 億（4%），主要因為廣告、股份薪酬和其他營業費用增加，部分被銷售及配送費用減少抵銷。", 463: "營業利益減少 13.19 億（12%），主要因為原物料成本、銷售及管理費用、其他營業支出增加，裝瓶業務轉為特許經營，以及匯率不利影響 11%；部分被濃縮液銷量成長和漲價抵銷。",
           464: "合併營業利益率下降，主要因為原物料成本、銷售及管理費用、其他營業支出增加和匯率不利；部分被漲價和裝瓶業務轉為特許經營抵銷。", 465: "2024 年匯率波動使合併營業利益受到 11% 的不利影響，原因是美元對多種貨幣升值；部分被美元對歐元、英鎊貶值抵銷。", 466: "歐洲、中東及非洲部門的營業利益是 41.25 億，前一年 42.02 億；減少的原因是銷量下降、成本和行銷費用增加、匯率不利，部分被漲價抵銷。", 498: "營業現金流減少 47.94 億（41%），主要因為 60 億的國稅局訴訟保證金、匯率、其他稅款、捐款和裝瓶業務轉為特許經營；部分被營運現金表現等項目抵銷。"},
    "CF": {343: "歸屬普通股股東的淨利是 12.2 億，前一年 15.3 億，減少 3.07 億（20%）；主要反映毛利減少，部分被所得稅減少和歸屬非控制權益的淨利減少抵銷。", 344: "毛利減少 4.89 億（19%），主要因為平均售價下降 10% 和銷量下降；部分被天然氣成本下降和收購 Waggaman 抵銷。", 345: "毛利減少，部分被所得稅減少 1.25 億和歸屬非控制權益的淨利減少 5,400 萬抵銷。", 397: "歸屬非控制權益的淨利減少 5,400 萬（17%），因為 CFN 的獲利下降，原因是平均售價下降，部分被天然氣成本下降抵銷。", 399: "每股盈餘下降 14%，主要因為毛利減少，部分被所得稅和歸屬非控制權益的淨利減少抵銷；流通股數也因買回股票減少 7%。",
           372: "總營收減少 6.95 億（10%）：收購 Waggaman 增加 2.49 億；其餘減少 9.44 億，因為平均售價下降 10%、銷量下降 4%。", 373: "平均售價每噸 313 美元，下降 10%，因為全球能源成本下降。售價下降使營收減少約 7.16 億（不含 Waggaman）。", 374: "總銷量下降 1%，主要因為 UAN、AN 和其他部門銷量下降，部分被氨部門增加抵銷。銷量下降使營收減少約 2.28 億（不含 Waggaman）。", 408: "氨部門營收增加 5,700 萬（3%），因為銷量增加 15%，部分被平均售價下降 10% 抵銷。", 390: "利息費用是 1.21 億，前一年 1.50 億；減少 2,900 萬，主要因為加拿大稅務機關給予利息減免 3,600 萬。", 392: "利息收入是 1.23 億，前一年 1.58 億；減少 3,500 萬，主要因為短期投資的利息收入減少。"},
    "MDLZ": {341: "銷售及管理費用減少 5.63 億，並列出多項影響因素；排除這些因素後增加 2.15 億，主要因為廣告及促銷和間接費用增加。", 342: "不利的匯率項目使營業利益減少 1.91 億，主要因為美元對多數貨幣升值。", 343: "營業利益率從 15.3% 升到 17.4%，主要因為收購整合成本、避險損益等項目的有利變動；部分被無形資產減損等項目抵銷。調整後的營業利益率另外說明。", 389: "部門營業利益增加 300 萬（0.6%），主要因為淨價格上漲、製造成本下降等；大部分被原物料成本、匯率、銷量組合等項目抵銷。", 411: "2024 年營業現金流增加，主要因為現金基礎的淨利增加，部分被營運資金變動抵銷，包括支付歐盟委員會案件款項。"},
    "NOC": {322: "營業利益增加 18 億（72%），主要因為航空系統部門前一年有 15.6 億的 B-21 損失，以及太空和國防系統部門增加；另有退休金調整和總部費用的影響。營業利益率升到 10.6%，反映上述項目。", 343: "各部門營業利益合計增加 18 億（65%），主要因為航空系統部門前一年的 B-21 損失，以及太空和國防系統部門增加。部門利益率升到 11.1%。", 347: "營業利益增加 17 億，主要因為前一年的 15.6 億 B-21 損失和營收增加。（這一節是航空系統部門）", 331: "淨利增加 21 億（103%），主要因為營業利益增加 18 億、退休金按市價評價利益增加 8.65 億等；部分被所得稅增加 5.52 億等項目抵銷。", 336: "稀釋每股盈餘增加 14.81 美元（109%），反映淨利增加 103% 和流通股數減少 3%。", 381: "營業現金流增加 5.13 億（13%），主要因為營運資金改善（主要來自淨稅款減少），以及淨利增加。", 385: "調整後自由現金流增加 5.21 億（25%），主要因為營業現金流增加。"},
    "ORCL": {422: "營運資金在 2024 年 5 月底比前一年減少，主要因為 100 億長期票據轉列流動負債、股利、資本支出等；部分被淨利抵銷。", 425: "營業現金流增加，主要因為淨利增加，部分被營運資金的不利變動抵銷。"},
    "PEP": {285: "營業利益成長 8%，營業利益率上升 0.9 個百分點。營業利益成長主要因為淨價格、生產力節省和前一年 SodaStream 減損；部分被成本增加、銷量下降等抵銷。", 305: "營業利益下降 38%，主要反映銷量下降、成本增加和桂格召回費用；部分被生產力節省、保險理賠等抵銷。（這一節是桂格北美部門）", 316: "營業利益增加 163%，主要反映前一年 SodaStream 減損、營收成長等；部分被成本增加等抵銷。（這一節是歐洲部門）", 287: "「淨利息費用及其他」增加 1 億，主要因為債務利率和平均債務餘額上升；部分被平均現金餘額和現金利率上升抵銷。"},
    "SBUX": {343: "合併營收成長 1% 到 362 億，主要因為新開的直營店；部分被同店銷售下降和匯率抵銷。", 356: "總營收增加 2.01 億（1%），主要因為直營店營收增加 3.04 億；直營店成長來自新開店，部分被同店銷售下降和匯率抵銷。", 357: "授權店營收減少 800 萬，主要因為國際部門的設備銷售和權利金減少、匯率；部分被北美部門增加抵銷。", 358: "其他營收減少 9,500 萬，主要因為出售 Seattle’s Best Coffee 品牌後，全球咖啡聯盟營收減少。", 371: "國際部門營收減少 1.49 億（2%），主要因為匯率、同店銷售下降；部分被新開店抵銷。",
             350: "合併營業利益降到 54 億，前一年 59 億。營業利益率是 15.0%，前一年 16.3%；下降 130 個基點，主要因為門市薪資、去槓桿和促銷，部分被漲價和營運效率抵銷。", 351: "稀釋每股盈餘降到 3.31 美元，前一年 3.58；主要因為營業利益率下降。", 370: "北美部門營業利益下降 3% 到 54 億。部門利益率下降 90 個基點，主要因為門市薪資、去槓桿和促銷；部分被漲價和營運效率抵銷。"},
    "SHW": {260: "合併營收增加 0.2%，主要因為 Paint Stores 部門增加；部分被 Consumer Brands 和 Performance Coatings 部門減少抵銷。另列出海外子公司的營收。", 262: "Consumer Brands 部門營收減少 7.7%，主要因為銷量下降、匯率不利和前一年的業務出售。", 263: "Performance Coatings 部門營收減少 0.7%，主要因為售價下降和匯率不利；部分被銷量成長（含收購）抵銷。", 273: "利息費用減少 180 萬，主要因為長期債務減少；部分被短期借款增加的利息抵銷。"},
    "UNP": {173: "營業現金流是 93 億。營業現金流和自由現金流都增加 3.84 億，因為 2023 年支付了工會協議的補發工資。", 225: "2024 年營業現金流增加，主要因為 2023 年有 3.84 億的補發工資，以及淨利增加。"},
    "WST": {230: "Proprietary Products 部門營業利益減少 1.323 億（18.6%），因為上述因素，最主要是銷量下降和產品組合不利使毛利減少。", 231: "Contract-Manufactured Products 部門營業利益增加 20 萬（0.3%），因為上述因素，最主要是售價上漲。", 235: "「利息費用淨額」減少 600 萬（66.7%），主要因為資本化利息增加。", 244: "營業現金流減少 1.231 億，主要因為營運結果下滑。", 245: "投資活動現金流出增加 1,000 萬，因為擴充產能的資本支出增加。"},
    "RCL": {407: "總營收 165 億，前一年 139 億，由船票和船上消費的強勁表現帶動，包含運力成長。另提到毛利收益率、淨收益率和償還債務。", 412: "總營收增加 26 億，主要因為運力、票價和船上消費增加。", 468: "「扣除資本化利息後的利息費用淨額」增加 1.88 億，因為償債損失 3.44 億和可轉債誘導費用 1.19 億；部分被再融資節省的利息 1.46 億抵銷。", 473: "營業現金流增加 8 億到 53 億，主要由營業利益增加帶動。"},
    "DVN": {266: "2023 到 2024 年，產量變動使獲利增加 11 億；產量增加主要因為德拉瓦盆地和 Eagle Ford 的活動增加，以及收購 Grayson Mill。", 268: "2023 到 2024 年，實現價格使獲利減少約 7 億，因為油、氣和天然氣液體價格下降；避險部分抵銷。"}}
EXTRA = {("NOC", 331): "原文在這裡跨頁，程式保存的這一段到此為止。下一段接著寫：\n\n  > recognized in the prior year upon the sale of our minority investment in an Australian business, and $76 million of higher interest expense on our long-term debt.", ("WST", 230): "同一節的前一段寫全公司的數字：\n\n  > Consolidated operating profit decreased by $106.1 million, or 15.7%, in 2024, including an unfavorable foreign currency translation impact of $1.6 million, due to the factors described above.",
         ("DVN", 266): "同一節開頭說明，這些數字是在扣除歸屬非控制權益的獲利**之前**：\n\n  > {264}"}


def passages_of(ticker):
    import run_validation as R
    docs = R.filing(ticker).docs; return ticker, {R.short(d["id"]): {k: d[k] for k in ("text", "section_path", "source_url")} for d in docs}


def main():
    with ProcessPoolExecutor(6) as ex: filings = dict(ex.map(passages_of, FILINGS))
    done = json.loads((HERE / "check.json").read_text(encoding="utf-8")); out, blank, number = [], {}, 0; first = (HERE / "LABELLING-INTRO.zh-TW.md").read_text(encoding="utf-8")
    for c, (name, (qid, passages, figures)) in enumerate(CASES.items(), 1):
        t = name.split("-")[0]; folder, company, year, (end, before) = FILINGS[t]; by = filings[t]; url = next(iter(by.values()))["source_url"]; short, target = QUESTION[qid]
        out += [f"## 題目 {c}｜{company}（{year} 會計年度）：{short}\n", f"- **問題**：管理階層如何說明{short}的變動？\n- **目標指標**：{target}\n- **數字**：{figures}" + ("" if "%）" in figures and qid == "Q_OPM_001" or qid == "Q_OPM_001" else "，單位百萬美元") + f"\n- **期間**：{end} 結束的年度，和 {before} 結束的年度比較\n- **來源**：[年報原文]({url})\n"]
        for p in passages:
            number += 1; key = f"p{p:04d}"; d = by[key]; path = " → ".join(x.strip() for x in d["section_path"][-3:]); extra = EXTRA.get((t, p)); blank[f"{name} {key}"] = {"number": number, "label": None, "status": "unconfirmed", "by": None, "date": None, "kind": None, "history": []}
            out += [f"### 第 {number} 段（{key}）\n", f"章節：{path}\n", "> " + " ".join(d["text"].split()) + "\n", f"**大意**：{GIST[t][p]}\n"] + ([f"**前後文**：{extra.replace('{264}', ' '.join(by['p0264']['text'].split())) if '{264}' in extra else extra}\n"] if extra else []) + [f"**你的判斷（{number}）**：＿＿＿\n"]
    assert number == done["passages"]; (HERE / "LABELLING.zh-TW.md").write_text(first.replace("{count}", str(number)).replace("{questions}", str(len(CASES))) + "\n" + "\n".join(out), encoding="utf-8", newline="\n")
    path = HERE / "labels.json"; old = json.loads(path.read_text(encoding="utf-8"))["labels"] if path.exists() else {}; assert not any(x["label"] for x in old.values()), "labels exist already: they are never overwritten"
    path.write_text(json.dumps({"status": "'confirmed' = decided by the Project Developer; 'provisional' = read by Claude, not confirmed; 'unconfirmed' = no label yet", "labels": blank}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(number, "passages,", len(CASES), "questions")


if __name__ == "__main__": main()
