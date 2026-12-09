"""Experimental wrapper for the real S3 indexed evaluator schema and prompt."""
import sys
from pathlib import Path
root=Path.home()/'Desktop/financial-analysis-agent';sys.path.insert(0,str(root/'scripts'))
import run_s3_mvp as mvp

def schema(count):
 base=mvp.schema(count)
 return mvp.span.create_model('BasisRecognitionWithScopeNames',__base__=base,
                               scope_names=(list[str],...))

PROMPT=mvp.span.PROMPT+'\nList explicit financial scope names appearing in passages or section paths in scope_names; do not infer unstated names. Use [] if none.'
