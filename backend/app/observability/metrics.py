from __future__ import annotations

from starlette.responses import Response

try:
    from prometheus_client import Counter, Gauge, generate_latest  # type: ignore
except ModuleNotFoundError:  # pragma: no cover
    Counter = None  # type: ignore
    Gauge = None  # type: ignore
    generate_latest = None  # type: ignore


class _DummyMetric:
    def inc(self) -> None:  # pragma: no cover
        return

    def set(self, _: int) -> None:  # pragma: no cover
        return


if Gauge and Counter:  # pragma: no cover
    internal_task_active_count = Gauge(
        "Internal_task_active_count",
        "Количество активных задач",
    )

    internal_task_create_failed_total = Counter(
        "internal_task_create_failed_total",
        "Количество неуспешных попыток создания internal task",
    )

    internal_task_status_change_failed_total = Counter(
        "internal_task_status_change_failed_total",
        "Количество неуспешных попыток смены статуса internal task",
    )
else:
    internal_task_active_count = _DummyMetric()
    internal_task_create_failed_total = _DummyMetric()
    internal_task_status_change_failed_total = _DummyMetric()


def set_internal_task_active_count(count: int) -> None:
    internal_task_active_count.set(count)


def metrics_endpoint() -> Response:
    if not generate_latest:  # pragma: no cover
        return Response("metrics disabled (prometheus_client not installed)", media_type="text/plain")
    # Default collector registry is used.
    return Response(generate_latest(), media_type="text/plain; version=0.0.4")

