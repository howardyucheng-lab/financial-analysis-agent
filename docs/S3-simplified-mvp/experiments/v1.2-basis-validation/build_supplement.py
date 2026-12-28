"""LABELLING-2.zh-TW.md: the ten added passages (evidence only: no model answer, no suggestion). Never touches labels.json or LABELLING.zh-TW.md.   python build_supplement.py"""
import json
from pathlib import Path
from build_labelling import QUESTION, passages_of
from concurrent.futures import ProcessPoolExecutor
from cases import ADDED, CASES, FILINGS
HERE = Path(__file__).resolve().parent
GIST = {"SHW-revenue p0249": "合併營收增加到創紀錄的 230.99 億。", "SHW-revenue p0255": "2024 年業績強勁，總體經濟仍不穩定；全年營收達到新高，毛利率上升，每股盈餘成長兩位數百分比。後面說明現金用途、2025 年的展望和策略。",
        "KO-operating-margin p0461": "說明營業利益率的算法（營業利益除以營收），以及管理階層怎麼使用這個指標。", "NOC-cash-flow p0382": "說明「調整後自由現金流」的定義：營業現金流減資本支出，再加上出售設備給客戶的收入等。",
        "PEP-operating-income p0406": "SodaStream 的估計公允價值只比帳面價值高一點；如果之後的營收、營業利益不如預測，或經濟惡化，商譽可能進一步減損。", "RCL-revenue p0409": "預期 2025 年運力增加 5.4%，並列出新船和新景點；預期新船、部署、載客率和船上消費會帶動總營收成長。",
        "ORCL-cash-flow p0424": "營業現金流的最大來源是客戶購買和續約的收款；主要用途是人事、材料、製造、稅、利息和租金。", "PEP-revenue p0274": "2024 年有 44% 營收來自美國以外，因此有匯率風險。2024 年不利的匯率使營收表現減少 1.5 個百分點。",
        "RCL-interest p0429": "表格附註：2024 年包含 1.19 億的可轉債誘導費用，列在「扣除資本化利息後的利息費用」。", "UNP-operating-income p0172": "核心價格上漲、生產力和 3% 的運量成長，對財務結果有正面影響。營業利益 97 億，比 2023 年增加 7%；另列營業比率、淨利和每股盈餘。"}
EXTRA = {"PEP-revenue p0274": "原文在這裡跨頁，程式保存的這一段到此為止。"}
HEAD = """# 請你標記：補充的 10 段證據

日期：2026-12-28。這 10 段是第一批 66 段之後補充的，編號從 67 開始。標記方式和 A～D 的定義與[第一批](LABELLING.zh-TW.md)相同，**不含模型答案和 Claude 的建議**。英文由程式從保存的前一年度年報逐字複製；大意由 Claude 整理，如果和原文不一致，以原文為準。

請回覆「67A 68B …」這樣的格式。不確定的寫「？」。
"""


def main():
    labels = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))["labels"]; tickers = sorted({c.split("-")[0] for c in ADDED}); out = []
    with ProcessPoolExecutor(6) as ex: by = dict(ex.map(passages_of, tickers))
    for case, ps in ADDED.items():
        t = case.split("-")[0]; qid, _, figures = CASES[case]; _, company, year, (end, before) = FILINGS[t]; short, target = QUESTION[qid]; url = next(iter(by[t].values()))["source_url"]
        if qid == "Q_INT_001": target = "利息費用（損益表列出的那一列；這一列是否符合題目的定義，見結果文件第 4 節）"
        out += [(labels[f"{case} p{ps[0]:04d}"]["number"], f"## {company}（{year} 會計年度）：{short}\n\n- **問題**：管理階層如何說明{short}的變動？\n- **目標指標**：{target}\n- **數字**：{figures}{'' if qid == 'Q_OPM_001' else '，單位百萬美元'}\n- **期間**：{end} 結束的年度，和 {before} 結束的年度比較\n- **來源**：[年報原文]({url})\n\n" + "\n".join(
            f"### 第 {labels[(k := f'{case} p{p:04d}')]['number']} 段（p{p:04d}）\n\n章節：{' → '.join(x.strip() for x in by[t][f'p{p:04d}']['section_path'][-3:])}\n\n> {' '.join(by[t][f'p{p:04d}']['text'].split())}\n\n**大意**：{GIST[k]}\n" + (f"\n**前後文**：{EXTRA[k]}\n" if k in EXTRA else "") + f"\n**你的判斷（{labels[k]['number']}）**：＿＿＿\n" for p in ps))]
    (HERE / "LABELLING-2.zh-TW.md").write_text(HEAD + "\n" + "\n".join(x for _, x in sorted(out)), encoding="utf-8", newline="\n"); print(len(GIST), "passages")


if __name__ == "__main__": main()
