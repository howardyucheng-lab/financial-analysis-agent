"""Add the /data Azure Files volume (mountOptions nobrl) and health probes to an app YAML."""

import sys

import yaml  # PyYAML

path = sys.argv[1]
app = yaml.safe_load(open(path, encoding="utf-8"))
template = app["properties"]["template"]
template["volumes"] = [
    {"name": "s3data", "storageName": "s3data", "storageType": "AzureFile", "mountOptions": "nobrl"}
]
container = template["containers"][0]
container["volumeMounts"] = [{"volumeName": "s3data", "mountPath": "/data"}]
probe = {"httpGet": {"path": "/_stcore/health", "port": 8501}}
container["probes"] = [
    {
        "type": "Startup",
        **probe,
        "initialDelaySeconds": 10,
        "periodSeconds": 10,
        "failureThreshold": 12,
    },
    {"type": "Liveness", **probe, "periodSeconds": 30},
    {"type": "Readiness", **probe, "periodSeconds": 10},
]
yaml.safe_dump(app, open(path, "w", encoding="utf-8"), sort_keys=False)
