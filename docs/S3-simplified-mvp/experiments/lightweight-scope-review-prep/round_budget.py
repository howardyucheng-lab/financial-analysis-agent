"""Round cap for the existing shared acceptance ledger; no API calls."""
import sqlite3,sys
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
from s3_acceptance_budget import Ledger,LIMIT
ROUND_CAP=150_000_000
def round_ledger(path):
    # The existing gate atomically counts charged plus in-flight/unknown reservations.
    ledger=Ledger(path)
    with sqlite3.connect(path) as db:
        baseline=db.execute('select coalesce(sum(coalesce(charged,reserved)),0) from calls').fetchone()[0]
    ceiling=min(LIMIT,baseline+ROUND_CAP)
    return Ledger(path,limit=ceiling),{'baseline_nanodollars':baseline,'round_cap_nanodollars':ROUND_CAP,'shared_cap_nanodollars':LIMIT,'effective_ceiling_nanodollars':ceiling}
