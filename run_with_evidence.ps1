$projectRoot = $PSScriptRoot

& "$projectRoot\.venv\Scripts\python.exe" `
  "$projectRoot\scripts\run_investigation.py" `
  --evidence-cache "$projectRoot\notebooks\agent_development\sbux_2025_embeddings.npz"
