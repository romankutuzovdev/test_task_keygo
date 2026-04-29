export type InternalTaskStatus = "active" | "resolved";

export type InternalTask = {
  id: string;
  booking_id: string;
  reason: string;
  status: InternalTaskStatus;
  created_at: string;
  updated_at: string;
};

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:8000";

function getErrorDetail(payload: unknown): string {
  if (payload && typeof payload === "object" && "detail" in payload) {
    const detail = (payload as any).detail;
    if (typeof detail === "string") return detail;
  }
  if (payload && typeof payload === "object" && "message" in payload) {
    const message = (payload as any).message;
    if (typeof message === "string") return message;
  }
  return "Unknown API error";
}

async function apiFetch<T>(
  path: string,
  init: RequestInit
): Promise<T> {
  const res = await fetch(`${BACKEND_URL}${path}`, init);
  if (res.ok) {
    return (await res.json()) as T;
  }

  let payload: unknown = null;
  try {
    payload = await res.json();
  } catch {
    // ignore
  }
  const detail = getErrorDetail(payload);
  throw new Error(detail);
}

export async function getInternalTasks(bookingId: string): Promise<
  InternalTask[]
> {
  const data = await apiFetch<{ tasks: InternalTask[] }>(
    `/bookings/${encodeURIComponent(bookingId)}/internal-tasks`,
    { method: "GET" }
  );
  return data.tasks;
}

export async function createInternalTask(params: {
  bookingId: string;
  reason: string;
  createdBy?: string;
}): Promise<InternalTask> {
  return apiFetch<InternalTask>(`/internal-tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      booking_id: params.bookingId,
      reason: params.reason,
      created_by: params.createdBy ?? "tech_ops",
    }),
  });
}

export async function changeInternalTaskStatus(params: {
  taskId: string;
  status: InternalTaskStatus;
}): Promise<InternalTask> {
  return apiFetch<InternalTask>(`/internal-tasks/${params.taskId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      status: params.status,
    }),
  });
}

