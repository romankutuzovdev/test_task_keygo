from __future__ import annotations

try:
    import sentry_sdk  # type: ignore
except ModuleNotFoundError:  # pragma: no cover
    sentry_sdk = None  # type: ignore


from typing import Optional


def init_sentry(dsn: Optional[str]) -> None:
    if not dsn:
        return
    if sentry_sdk is None:  # pragma: no cover
        return
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=0.1,
        profiles_sample_rate=0.1,
    )

