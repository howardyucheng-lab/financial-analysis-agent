"""Reviewer identity: who a review workspace belongs to.

Each identity has its own review workspace: decisions, notes, report decisions and audit trail
are stored and read per (run, user). One reviewer never sees or changes another reviewer's
review.

Providers
- SelfEnteredIdentity (V1 default): the name typed in the Review Center. It is NOT verified;
  anyone can type any name. user_id = "self:" + the name in lower case, so typing a different name
  opens a different workspace.
- AzureEasyAuthIdentity (reserved for deployment, not used or validated in V1): reads the
  X-MS-CLIENT-PRINCIPAL-* headers that Azure Container Apps / App Service authentication (Easy
  Auth with Microsoft Entra ID) adds after sign-in. Those headers can only be trusted when the
  platform strips client-supplied copies, so the provider is enabled only by the operator
  (S3_IDENTITY_PROVIDER=azure_easy_auth) and must be validated in the Azure deployment phase.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Identity:
    user_id: str
    display_name: str
    provider: str  # "self_entered" | "azure_easy_auth" | "local"
    verified: bool

    @property
    def key(self) -> str:
        """Short, non-reversible key for file names (no names in paths)."""
        return hashlib.sha256(self.user_id.encode("utf-8")).hexdigest()[:16]

    @property
    def label(self) -> str:
        how = "signed in via Azure Easy Auth" if self.verified else "self-entered, not verified"
        return f"{self.display_name} ({how})"


LOCAL = Identity("local:default", "Local workspace", "local", False)


class IdentityProvider(Protocol):
    name: str

    def current(self, typed_name: str | None, headers: Mapping[str, str]) -> Identity | None: ...


class SelfEnteredIdentity:
    name = "self_entered"

    def current(self, typed_name: str | None, headers: Mapping[str, str]) -> Identity | None:
        name = " ".join((typed_name or "").split())
        if not name:
            return None
        return Identity(f"self:{name.casefold()}", name, self.name, False)


class AzureEasyAuthIdentity:
    """Interface for Microsoft Entra ID through Azure Easy Auth. Not validated in V1."""

    name = "azure_easy_auth"

    def current(self, typed_name: str | None, headers: Mapping[str, str]) -> Identity | None:
        h = {k.lower(): v for k, v in headers.items()}
        user_id = h.get("x-ms-client-principal-id")
        name = h.get("x-ms-client-principal-name")
        if not user_id:
            return None
        if not name and h.get("x-ms-client-principal"):
            try:
                claims = json.loads(base64.b64decode(h["x-ms-client-principal"]))
                name = next(
                    (c.get("val") for c in claims.get("claims", []) if c.get("typ") == "name"),
                    None,
                )
            except (ValueError, TypeError):
                name = None
        return Identity(f"entra:{user_id}", name or user_id, self.name, True)


PROVIDERS = {p.name: p for p in (SelfEnteredIdentity(), AzureEasyAuthIdentity())}


def provider() -> IdentityProvider:
    return PROVIDERS.get(os.environ.get("S3_IDENTITY_PROVIDER", ""), PROVIDERS["self_entered"])
