# FINAI V1.0 | Azure Deployment Plan (v2, updated after read-only checks; no resources created yet)

> English translation of the [original Traditional Chinese record](../../docs/zh-TW/deploy/azure/AZURE-PLAN.zh-TW.md). If the two differ, the original applies. This is the plan as written on 2026-12-10. The deployment later moved to Japan East; see the [V1.0.2 acceptance record](V1.0.2-ACCEPTANCE.md).

2026-12-10, prepared by Claude. The image and its acceptance follow [DOCKER.md](../DOCKER.md). The frozen core `382dd147` and app `e28996c0836c` are not modified, and Live Analysis stays off.

## 1. Results of the read-only checks (Azure CLI 2.94.1, signed in by the Project Developer)

| Item | Result | Status |
| --- | --- | --- |
| Subscription | Azure for Students, `Enabled`, quotaId `AzureForStudents_2018-01-01` | Verified |
| Spending limit | `spendingLimit: On`: services stop when the credit runs out, and no credit card is billed | Verified |
| Allowed regions | `eastasia`, `centralindia`, `malaysiawest`, `uaenorth`, `japaneast`. **Southeast Asia is not allowed** | Verified (policy "Allowed resource deployment regions") |
| Container Apps / Log Analytics in East Asia | Both available | Verified (provider metadata) |
| Resource providers | On 2026-12-11, with the Project Developer's approval, `Microsoft.App`, `Microsoft.OperationalInsights` and `Microsoft.Storage` were registered (all were NotRegistered); `Consumption` and `CostManagement` were already registered | Verified |
| Container Apps quota | After provider registration, `ManagedEnvironmentCount` is **0/1** in both East Asia and Japan East (1 environment can be created). It showed 0 earlier because the provider was not yet registered | Verified |
| Existing resources | 0 resource groups; the budget list is readable and currently has 0 entries | Verified |
| Cost this month | The Cost Management query returned empty, meaning 0 | Verified |
| Remaining credit (USD 100, expires 2027-11-09) | The CLI cannot read it | As provided by the Project Developer; can be viewed on the Microsoft Azure Sponsorships page |
| Budget creation | The API is accessible, but no budget has been created | Assumed to work; to be confirmed at deployment |
| Permissions | The Project Developer is the subscription **Owner** | Verified |
| Entra app registration | `allowedToCreateApps = false` in the NTU tenant | Verified: **the built-in Entra sign-in cannot be used** without help from NTU IT |

## 2. Recommended architecture (updated)

| Component | Choice |
| --- | --- |
| Region | **East Asia (Hong Kong)**, the closest allowed region to Taiwan |
| Hosting | Container Apps (Consumption), 0.5 vCPU / 1 GiB, `minReplicas=0`, `maxReplicas=1`, single revision |
| Registry | GHCR private (currently free); Container Apps pulls with a read-only token |
| Persistence | Azure Files 1 GiB (Standard LRS), mounted at `/data` with the `nobrl` option; take a snapshot before each deployment |
| Access control | **Ingress IP allow list** with the Project Developer's home IP and the NTU range. Entra is not available; see section 1 |
| Secrets | Only the GHCR read-only token, stored as a Container Apps secret; no LLM key |
| Monitoring | Log Analytics, 0.1 GB daily cap, 30-day retention; the health probe calls `/_stcore/health` |
| Cost control | Spending limit (verified as on), plus a USD 10/month budget with notifications at 50%, 80% and 100% |

## 3. Estimated monthly cost (USD, East Asia; based on public pricing pages, not verified against a bill)

| Item | Estimate |
| --- | --- |
| Container Apps: the free grant covers about 100 hours; 0 when idle | 0–3 |
| GHCR | 0 |
| Azure Files 1 GiB plus transactions | 0.1–0.5 |
| Log Analytics (capped) | 0–0.5 |
| Outbound traffic | About 0 |
| **Total** | **About 0.2–4**, below the USD 10 target |

## 4. Blockers for the Project Developer to handle or approve

1. The providers are registered and the quota allows 1 environment. **This blocker is resolved.**
2. (No longer needed)
3. **Provide the IP allow list**: home IP and the NTU range. I will not guess or look up your IP.
4. **Provide the email for budget notifications**: it is only placed in an environment variable at deployment and is not written to Git.
5. **Create a GHCR read-only token** (fine-grained PAT, `read:packages` only), used only in the deployment shell through the environment variable `GHCR_READ_TOKEN`.

## 5. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| SQLite has locking problems on SMB | Use `nobrl`, at most 1 replica and a single revision; Live Analysis is off, so there is only one writer; stop the old revision and take a snapshot before deploying. If locking errors still appear during acceptance, stop and report |
| The IP allow list blocks the developer when the home IP changes or on a mobile network | Update the rule in the CLI; switching to Entra sign-in requires NTU IT to allow app registration |
| Cold start (after scaling to 0) | Expected to take tens of seconds; record the actual time during acceptance |
| Only 1 Container Apps environment is allowed | This plan needs only 1 |
| Reviewer names are self-entered | The documentation states that they are not verified identities; the audit is tamper-evident |

## 6. Cloud acceptance criteria

1. All resources are in `eastasia`, with no policy errors.
2. HTTPS opens and `/_stcore/health` returns 200; a cold start after scaling to 0 succeeds and its time is recorded.
3. The header shows `382dd147: verified`, the default is MSFT, the four pages have no errors, and Live Analysis shows as off.
4. Run `container_check.py image` inside the cloud container; after `write`, restart the revision and run `read`; the decision and the audit chain are still there.
5. Access from an IP outside the allow list is refused (403).
6. No key or token in the image, environment variables, logs or Git.
7. The budget has been created (or recorded as unsupported), and the cost on the day of acceptance appears in Cost Management.
