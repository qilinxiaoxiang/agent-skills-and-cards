from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RemoteVectorPolicy:
    enabled: bool = False
    endpoint: str | None = None
    data_egress_consent: bool = False

    def validate(self) -> None:
        if not self.enabled:
            return
        if not self.data_egress_consent:
            raise ValueError("remote vectors require explicit data-egress consent")
        if not self.endpoint or not self.endpoint.startswith("https://"):
            raise ValueError("remote vectors require an HTTPS endpoint")
