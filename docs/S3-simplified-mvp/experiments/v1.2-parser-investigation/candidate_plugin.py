"""pytest plugin: run the repository's own section and scope tests against the full candidate (S3)."""
import candidate as K
import run_s3_mvp, s3_scope

run_s3_mvp.paragraphs = lambda html, filing: K.paths(html, filing, True, True, True)
s3_scope.authorization_role = run_s3_mvp.authorization_role = lambda *a, **k: K.candidate_role(*a, names={}, target_year=2025, **k)
