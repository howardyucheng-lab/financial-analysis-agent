"""Values copied by hand from the printed primary statements (USD millions), before the fallback reader existed.
None = not reported on the face; a string starting with '?' = printed, but whether it meets the metric definition is undecided."""
import hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent
T = {
 "CF-2025": {"revenue": ["7084", "5936"], "operating_income": ["2300", "1746"], "net_income": ["1455", "1218"], "interest_expense": ["155", "121"], "operating_cash_flow": ["2752", "2271"], "accounts_receivable": ["?488", "?404", "Accounts receivable-net (BC-73)"],
             "inventory": ["383", "314"], "current_assets": ["2985", "2520"], "current_liabilities": ["887", "818"], "current_long_term_debt": None, "noncurrent_long_term_debt": ["3215", "2971"]},
 "DVN-2025": {"revenue": ["17188", "15940"], "operating_income": None, "net_income": ["2642", "2891"], "interest_expense": ["?455", "?363", "Financing costs, net: not a standalone interest expense"], "operating_cash_flow": ["6711", "6600"], "accounts_receivable": ["1792", "1972"],
              "inventory": ["336", "294"], "current_assets": ["4006", "3427"], "current_liabilities": ["4086", "3309"], "current_long_term_debt": ["?998", "?485", "Short-term debt"], "noncurrent_long_term_debt": ["7391", "8398"]},
 "SHW-2025": {"revenue": ["23574.3", "23098.5"], "operating_income": None, "net_income": ["2568.5", "2681.4"], "interest_expense": ["465.0", "415.7"], "operating_cash_flow": ["3451.6", "3153.2"], "accounts_receivable": ["2791.2", "2388.8"],
              "inventory": ["2318.2", "2288.1"], "current_assets": ["6007.4", "5400.8"], "current_liabilities": ["6920.3", "6808.7"], "current_long_term_debt": ["350.1", "1049.2"], "noncurrent_long_term_debt": ["9320.7", "8176.8"]}}
if __name__ == "__main__":
    b = json.dumps(T, indent=1).encode(); (H / "truth.json").write_bytes(b); (H / "TRUTH.sha256").write_text(hashlib.sha256(b).hexdigest() + "\n"); print((H / "TRUTH.sha256").read_text())
