"""Isolated acceptance wrapper: original MVP entry and a shared USD 0.20 cap."""
import argparse,json,sqlite3,sys
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import s3_acceptance_budget as budget
ROUND_CAP=200_000_000

def load_or_create_session(path,ledger_path):
    path=Path(path);ledger_path=Path(ledger_path).resolve()
    real=budget.Ledger(ledger_path)
    if path.exists():
        session=json.loads(path.read_text(encoding='utf8'))
        if session['ledger_path']!=str(ledger_path) or session['round_cap_nanodollars']!=ROUND_CAP:
            raise ValueError('Session does not match ledger/cap')
        return session
    with sqlite3.connect(ledger_path) as db:
        initial=db.execute('select coalesce(sum(coalesce(charged,reserved)),0) from calls').fetchone()[0]
    state={'ledger_path':str(ledger_path),'initial_nanodollars':initial,'round_cap_nanodollars':ROUND_CAP,
           'effective_limit_nanodollars':min(budget.LIMIT,initial+ROUND_CAP)}
    # Exclusive creation prevents concurrent runs resetting the cap.
    with path.open('x',encoding='utf8') as f:json.dump(state,f,indent=2)
    return state

def bounded_ledger(path,state):
    if str(Path(path).resolve())!=state['ledger_path']:raise ValueError('Wrong shared ledger')
    return budget.Ledger(path,limit=state['effective_limit_nanodollars'])

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ledger',type=Path,required=True);parser.add_argument('--session',type=Path,required=True)
    parser.add_argument('--stage',required=True);parser.add_argument('mvp_args',nargs=argparse.REMAINDER)
    args=parser.parse_args();argv=args.mvp_args
    if argv and argv[0]=='--':argv=argv[1:]
    if '--ticker' not in argv or argv[argv.index('--ticker')+1] not in ('PEP','JNJ'):
        raise SystemExit('Only PEP or JNJ original MVP entry is supported.')
    state=load_or_create_session(args.session,args.ledger)
    original=budget.Ledger
    budget.Ledger=lambda path: original(path,limit=state['effective_limit_nanodollars'])
    sys.argv=[str(Path(budget.__file__)),'--ledger',str(args.ledger),'--stage',args.stage,'mvp',*argv]
    budget.main()
if __name__=='__main__':main()
