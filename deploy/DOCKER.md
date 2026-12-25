# FINAI V1.0 | Docker

> English translation of the [original Traditional Chinese record](../docs/zh-TW/deploy/DOCKER.zh-TW.md). If the two differ, the original applies.

2026-12-10, prepared by Claude. Branch `deploy/docker-v1.0`, created from release commit `1a55b80` (tag `s3-workbench-v1.0`). The frozen core `382dd147` and app `e28996c0836c` were not modified.

## 1. Contents

| File | Purpose |
| --- | --- |
| `Dockerfile` | `python:3.13-slim`, runs Streamlit as a non-root user (uid 10001), exposes 8501, sets a `HEALTHCHECK` that calls `/_stcore/health`, sets `S3_VAR_DIR=/data` and declares `/data` as a `VOLUME` |
| `.dockerignore` | Allow list, following section 4 of [REPOSITORY-SCOPE](../docs/S3-simplified-mvp/release-app-v1/REPOSITORY-SCOPE.zh-TW.md): 71 core files, 2 freeze records, `app/s3_ui`, `streamlit_app.py`, `metadata`, `demo-data`, `.streamlit/config.toml`; everything else is excluded |
| `deploy/requirements-runtime.txt` | Packages needed at run time, same versions as CI, without pytest and playwright |
| `deploy/container_check.py` | Acceptance checks run inside the container: `image`, `write`, `read` |
| `.github/workflows/docker.yml` | Builds and checks the image on `deploy/**` branches; does not push to a registry and uses no secrets |

## 2. Secrets and persistence

- **Secrets are provided only through environment variables**: `OPENAI_API_KEY`, `SEC_USER_AGENT`, `S3_LIVE_ACCESS_CODE_SHA256`. The image contains no `.env`. The engine's `load_dotenv` does not override environment variables that already exist.
- **Live Analysis is off by default**: it is enabled only when `S3_LIVE_ENABLED=1` and the budget variables (`S3_LIVE_PER_RUN_USD`, `S3_LIVE_DAILY_USD`) are set.
- **All persistent data is under `/data`**:
  - Review records: `reviews.sqlite`
  - Audit trail: `*.jsonl`
  - Budget ledger: `budget.sqlite`
  - Live run results: `runs/`
- A persistent volume must be mounted at `/data` when deploying. Without it, the data is lost when the container is recreated.

## 3. Verification

| Item | Result |
| --- | --- |
| Allow-list simulation (221 files, 3.14 MB, copied according to `.dockerignore` to match the image; `container_check.py` run locally on Python 3.13) | **Passed**: runtime `382dd147` ok (71 files); catalog has 9 entries, default MSFT; no errors on the main page or the Investigation, Review and Reports pages; none of the excluded paths exist; no API key set; after a decision was written, another process could read it and the audit chain verified |
| Docker acceptance (GitHub Actions `docker.yml` run #1, ubuntu-24.04, commit `38011b8`, 1 min 11 s) | **Passed**:<br>• Build succeeded, image **662 MB**<br>• `user=s3` (non-root), volume is `/data`<br>• HEALTHCHECK went from starting to **healthy**, `/_stcore/health` returned 200<br>• `image` check inside the container: runtime `382dd147` ok (71 files), catalog has 9 entries, default MSFT, no errors on the four pages, excluded paths do not exist, no API key, `var_dir=/data`<br>• No `.env`, `.git`, `tests` or `notebooks` in the image<br>• **Persistence**: after writing a decision, deleting the container and creating a new one with the same volume, the decision (`further_investigation`) and the audit chain were still there, and `/data` contained `budget.sqlite`, `reviews.sqlite` and the audit `.jsonl` |
| Local Docker | Not run because this computer has no Docker; with the Project Developer's approval, Docker acceptance on GitHub Actions was used instead |
| Paid API | 0 calls |

## 4. Remaining risks

- The image is 662 MB, mostly Python dependencies (langchain, numpy, pandas, streamlit). It has not been reduced; this is deferred.
- Docker acceptance ran on Linux in GitHub Actions, not on the Project Developer's computer.
- Streamlit user sessions are held in memory, so only a single replica can run. Scaling to several replicas needs sticky sessions or shared storage.
- Review data uses SQLite. SQLite file locking has known limitations on an Azure Files (SMB) mount, so a single replica is recommended, to be tested during deployment acceptance.
- Reviewer names are entered by users and do not represent verified identity. Formal identity depends on Azure identity integration (`S3_IDENTITY_PROVIDER`).
- This branch does not address the Node.js 20 deprecation warning in Workbench CI (deferred to V1.1).

## 5. Prerequisites for Azure deployment (to be decided or provided by the Project Developer)

1. Azure subscription, resource group and deployment region.
2. Hosting platform: Azure Container Apps with a single replica is recommended.
3. Container registry: ACR or GitHub Container Registry.
4. Persistent storage: Azure Files mounted at `/data`, or another option, plus a backup policy.
5. Secret management: Key Vault or Container Apps secrets, providing `OPENAI_API_KEY`, `SEC_USER_AGENT` and `S3_LIVE_ACCESS_CODE_SHA256`.
6. Access control: Entra ID authentication (Easy Auth) or network restrictions. Reviewer names in V1 are not verified identities.
7. Whether to enable Live Analysis in the cloud, and the per-run and daily limits.
8. CD: use GitHub Actions to push the image and deploy, with an OIDC federated credential instead of long-lived keys.
9. Monitoring: Log Analytics and health probes.
