"""Build the 382dd147 differential review package (run by the implementer, not the reviewer).

Usage (repo root, clean tree): python docs/S3-simplified-mvp/review-package-382dd147/tools/build_package.py
Writes S3_382DD147_DIFF_REVIEW/ and S3_382DD147_DIFF_REVIEW.zip at the repo root (both gitignored).
Saved data = gitignored files under docs/S3-simplified-mvp/experiments (E2E outputs, raw model replies, ledgers).
Refuses to build if any saved file contains a value from .env other than the model name.
"""
import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path.cwd()
PKG = ROOT / "docs/S3-simplified-mvp/review-package-382dd147"
OUT = ROOT / "S3_382DD147_DIFF_REVIEW"
BASE, FREEZE_OLD = "736e156", "331364b"  # previous review package HEAD; 60da5a12 freeze commit


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def env_secrets():
    values = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if k.strip() != "OPENAI_MODEL" and len(v) > 6:
                values[k.strip()] = v.encode()
    return values


def main():
    if git("status", "--porcelain", "--", "scripts", "tests", "docs/S3-simplified-mvp/experiments", str(PKG.relative_to(ROOT))).strip():
        sys.exit("working tree not clean in scripts/tests/experiments/package; commit first")
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "diff").mkdir(parents=True)
    head = git("rev-parse", "--short", "HEAD").decode().strip()
    git("bundle", "create", str(OUT / "s3-382dd147.bundle"), "main", "s3/bc53-freeze")
    (OUT / "diff/runtime-60da5a12-to-382dd147.diff").write_bytes(git("diff", FREEZE_OLD, "HEAD", "--", "scripts"))
    (OUT / "diff/tests.diff").write_bytes(git("diff", FREEZE_OLD, "HEAD", "--", "tests"))
    (OUT / "diff/deliverables-06-07.diff").write_bytes(git("diff", BASE, "HEAD", "--", "docs/S3-simplified-mvp/mvp-v1-deliverables"))
    (OUT / "diff/commits.txt").write_bytes(git("log", "--reverse", "--format=%h %ad %s", "--date=iso", f"{BASE}..HEAD"))
    (OUT / "diff/stat.txt").write_bytes(git("diff", "--stat", BASE, "HEAD"))

    saved = [p for p in git("ls-files", "--others", "--ignored", "--exclude-standard", "docs/S3-simplified-mvp/experiments")
             .decode().splitlines() if "__pycache__" not in p and not p.endswith(".pyc")]
    secrets, leaks = env_secrets(), []
    for rel in saved:
        data = (ROOT / rel).read_bytes()
        leaks += [f"{rel}: {k}" for k, v in secrets.items() if v in data]
        if b"sk-proj-" in data or b"Bearer sk-" in data:
            leaks.append(f"{rel}: key pattern")
        dst = OUT / "saved-data" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    if leaks:
        shutil.rmtree(OUT)
        sys.exit("secret found, package removed:\n" + "\n".join(leaks))

    lock = subprocess.run([sys.executable, "-m", "pip", "freeze", "--exclude-editable"], capture_output=True, check=True, text=True).stdout
    (OUT / "requirements-lock.txt").write_text(lock, encoding="utf-8")
    shutil.copy(PKG / "README-REVIEW.zh-TW.md", OUT)
    shutil.copytree(PKG / "tools", OUT / "tools", ignore=shutil.ignore_patterns("__pycache__", "build_package.py"))
    (OUT / "PACKAGE-INFO.txt").write_text(
        f"bundle HEAD: {head} (branch s3/bc53-freeze)\nreview range: {BASE}..{head}\nruntime: 382dd147 (s3-components-refactor/candidate-fingerprint.json)\n"
        f"saved-data files: {len(saved)}\npython: {sys.version.split()[0]}\n", encoding="utf-8")

    files = sorted(p for p in OUT.rglob("*") if p.is_file())
    (OUT / "MANIFEST.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(OUT).as_posix()}\n"
                                                for p in files), encoding="utf-8")
    zpath = OUT.with_suffix(".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, Path(OUT.name) / p.relative_to(OUT))
    print(f"HEAD {head}; saved-data {len(saved)} files; {len(files) + 1} files; zip {zpath.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
