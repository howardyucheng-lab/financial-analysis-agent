"""pytest plugin: the repository's section and scope tests with P1 only; the authorization rule is unchanged."""
import candidate as K, run_s3_mvp
run_s3_mvp.paragraphs = lambda html, filing: K.paths(html, filing, True, False, False)
