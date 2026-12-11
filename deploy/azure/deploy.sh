#!/usr/bin/env bash
# S3 Workbench V1.0 on Azure Container Apps. NOT RUN until the project developer approves.
# Prerequisites: az login (interactive, by the developer); az extension add --name containerapp.
# No secret is written to this file, to the shell history or to Git: the GHCR read token is read
# from the environment variable GHCR_READ_TOKEN at run time and stored only as a Container Apps secret.
set -euo pipefail

: "${LOCATION:=eastasia}"               # verified allowed: eastasia centralindia malaysiawest uaenorth japaneast
: "${RG:=rg-s3-workbench}"
: "${ENV_NAME:=cae-s3-workbench}"
: "${APP:=s3-workbench}"
: "${LAW:=law-s3-workbench}"
: "${STORAGE:?set STORAGE to a globally unique storage account name (3-24 lowercase letters/digits)}"
: "${SHARE:=s3data}"
: "${IMAGE:?set IMAGE, e.g. ghcr.io/howardyucheng-lab/financial-analysis-agent/s3-workbench:<sha>}"
: "${GHCR_USER:?set GHCR_USER}"
: "${GHCR_READ_TOKEN:?export GHCR_READ_TOKEN (read:packages) in this shell only}"
: "${BUDGET_EMAIL:?set BUDGET_EMAIL for budget alerts}"
: "${ALLOW_CIDRS:?set ALLOW_CIDRS, e.g. \"203.0.113.10/32 140.112.0.0/16\" (ingress allowlist)}"

# 0. Read-only checks (no charge)
az policy assignment list --query "[?displayName=='Allowed resource deployment regions'].parameters" -o json
for ns in Microsoft.App Microsoft.OperationalInsights Microsoft.Storage; do
  az provider register --namespace "$ns" --wait
done

# 1. Resource group and Log Analytics with a daily cap
az group create -n "$RG" -l "$LOCATION" -o none
az monitor log-analytics workspace create -g "$RG" -n "$LAW" -l "$LOCATION" \
  --retention-time 30 --quota 0.1 -o none
LAW_ID=$(az monitor log-analytics workspace show -g "$RG" -n "$LAW" --query customerId -o tsv)
LAW_KEY=$(az monitor log-analytics workspace get-shared-keys -g "$RG" -n "$LAW" --query primarySharedKey -o tsv)

# 2. Storage for /data (Azure Files, 1 GiB)
az storage account create -g "$RG" -n "$STORAGE" -l "$LOCATION" --sku Standard_LRS --kind StorageV2 \
  --min-tls-version TLS1_2 --allow-blob-public-access false -o none
STORAGE_KEY=$(az storage account keys list -g "$RG" -n "$STORAGE" --query [0].value -o tsv)
az storage share-rm create -g "$RG" --storage-account "$STORAGE" -n "$SHARE" --quota 1 -o none

# 3. Container Apps environment (Consumption) and the Azure Files mount
az containerapp env create -g "$RG" -n "$ENV_NAME" -l "$LOCATION" \
  --logs-workspace-id "$LAW_ID" --logs-workspace-key "$LAW_KEY" -o none
az containerapp env storage set -g "$RG" -n "$ENV_NAME" --storage-name s3data \
  --azure-file-account-name "$STORAGE" --azure-file-account-key "$STORAGE_KEY" \
  --azure-file-share-name "$SHARE" --access-mode ReadWrite -o none

# 4. Container app: 0..1 replica, single revision, Live Analysis off (no S3_LIVE_ENABLED)
az containerapp create -g "$RG" -n "$APP" --environment "$ENV_NAME" --image "$IMAGE" \
  --registry-server ghcr.io --registry-username "$GHCR_USER" --registry-password "$GHCR_READ_TOKEN" \
  --target-port 8501 --ingress external --cpu 0.5 --memory 1.0Gi \
  --min-replicas 0 --max-replicas 1 --revisions-mode single \
  --env-vars S3_VAR_DIR=/data -o none
# Volume with nobrl and health probes: applied from YAML (CLI flags do not cover mountOptions)
az containerapp show -g "$RG" -n "$APP" -o yaml > app.yaml
python3 deploy/azure/patch_app_yaml.py app.yaml
az containerapp update -g "$RG" -n "$APP" --yaml app.yaml -o none
rm -f app.yaml

# 5. Budget: USD 10/month, alerts at 50/80/100 % (may be unsupported for Azure for Students)
az consumption budget create --budget-name s3-workbench-monthly --amount 10 --category cost \
  --time-grain monthly --start-date "$(date +%Y-%m-01)" --end-date 2027-11-01 \
  --notifications "{\"a50\":{\"enabled\":true,\"operator\":\"GreaterThan\",\"threshold\":50,\"contactEmails\":[\"$BUDGET_EMAIL\"]},\"a80\":{\"enabled\":true,\"operator\":\"GreaterThan\",\"threshold\":80,\"contactEmails\":[\"$BUDGET_EMAIL\"]},\"a100\":{\"enabled\":true,\"operator\":\"GreaterThan\",\"threshold\":100,\"contactEmails\":[\"$BUDGET_EMAIL\"]}}" \
  || echo "Budget not supported for this offer: rely on the Azure for Students credit limit"

# 4b. Access control: ingress IP allowlist (Entra app registration is disabled for this tenant's users)
i=0; for cidr in $ALLOW_CIDRS; do i=$((i+1))
  az containerapp ingress access-restriction set -g "$RG" -n "$APP" --rule-name "allow$i" \
    --ip-address "$cidr" --action Allow -o none
done

az containerapp show -g "$RG" -n "$APP" --query properties.configuration.ingress.fqdn -o tsv
