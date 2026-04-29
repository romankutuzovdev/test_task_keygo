"use client";

import type { FormEvent } from "react";
import { useEffect, useState } from "react";
import { z } from "zod";

import styles from "@/components/InternalTasksPanel.module.css";

import {
  changeInternalTaskStatus,
  createInternalTask,
  getInternalTasks,
  InternalTask,
  InternalTaskStatus,
} from "@/lib/internalTasksClient";

const reasonSchema = z
  .string()
  .trim()
  .min(3, "Reason must be at least 3 characters")
  .max(2000, "Reason must be at most 2000 characters");

export default function InternalTasksPanel({ bookingId }: { bookingId: string }) {
  const [tasks, setTasks] = useState<InternalTask[]>([]);
  const [loading, setLoading] = useState(true);

  const [reason, setReason] = useState("");
  const [createError, setCreateError] = useState<string | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [createLoading, setCreateLoading] = useState(false);

  const [statusUpdatingTaskId, setStatusUpdatingTaskId] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        setApiError(null);
        setLoading(true);
        const list = await getInternalTasks(bookingId);
        if (!cancelled) setTasks(list);
      } catch (e: any) {
        if (!cancelled) setApiError(e?.message ?? "Failed to load internal tasks");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [bookingId]);

  async function refresh() {
    const list = await getInternalTasks(bookingId);
    setTasks(list);
  }

  async function onCreate(e: FormEvent) {
    e.preventDefault();
    setCreateError(null);
    setApiError(null);

    const parsed = reasonSchema.safeParse(reason);
    if (!parsed.success) {
      setCreateError(parsed.error.issues[0]?.message ?? "Invalid input");
      return;
    }

    setCreateLoading(true);
    try {
      await createInternalTask({
        bookingId,
        reason: parsed.data,
        createdBy: "tech_ops",
      });
      setReason("");
      await refresh();
    } catch (err: any) {
      setApiError(err?.message ?? "Failed to create internal task");
    } finally {
      setCreateLoading(false);
    }
  }

  async function onChangeStatus(taskId: string, status: InternalTaskStatus) {
    setApiError(null);
    setStatusUpdatingTaskId(taskId);
    try {
      await changeInternalTaskStatus({ taskId, status });
      await refresh();
    } catch (err: any) {
      setApiError(err?.message ?? "Failed to change status");
    } finally {
      setStatusUpdatingTaskId(null);
    }
  }

  return (
    <section className={styles.wrap}>
      <div className={styles.top}>
        <div className={styles.titleRow}>
          <h2 className={styles.title}>Internal Tasks</h2>
          <div className={styles.meta}>booking_id: {bookingId}</div>
        </div>
        <p className={styles.sub}>
          Задачи создаются по проблемам бронирования и обновляют статус без дублей.
        </p>
      </div>

      <div className={styles.body}>
        <div className={styles.card}>
          <div className={styles.sectionTitle}>Create internal task</div>

          {apiError ? (
            <div role="alert" className={styles.alert}>
              {apiError}
            </div>
          ) : null}

          <form onSubmit={onCreate}>
            <label className={styles.fieldLabel} htmlFor="reason-input">
              Reason
            </label>
            <input
              id="reason-input"
              className={styles.input}
              data-testid="reason-input"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
            />

            {createError ? (
              <div style={{ marginTop: 10 }} className={styles.alert} role="alert">
                {createError}
              </div>
            ) : null}

            <div style={{ marginTop: 12 }}>
              <button
                className={`${styles.btn} ${styles.btnPrimary}`}
                data-testid="create-button"
                type="submit"
                disabled={createLoading}
              >
                {createLoading ? "Creating..." : "Create internal task"}
              </button>
            </div>
          </form>
        </div>

        <div className={styles.card}>
          <div className={styles.sectionTitle}>Tasks</div>

          {loading ? <div>Loading...</div> : null}

          {tasks.length === 0 && !loading ? (
            <div className={styles.okAlert} role="status">
              No internal tasks yet.
            </div>
          ) : null}

          <ul className={styles.taskList}>
            {tasks.map((t) => {
              const badgeClass =
                t.status === "active" ? styles.badgeActive : styles.badgeResolved;
              return (
                <li key={t.id} className={styles.taskItem}>
                  <div>
                    <div className={styles.reason}>{t.reason}</div>
                    <div className={styles.meta}>status: {t.status}</div>
                  </div>
                  <div>
                    <div style={{ fontWeight: 800, fontSize: 13, marginBottom: 6 }}>
                      Status
                    </div>
                    <select
                      className={styles.select}
                      aria-label={`Status for task ${t.id}`}
                      value={t.status}
                      disabled={statusUpdatingTaskId === t.id}
                      onChange={(e) =>
                        onChangeStatus(t.id, e.target.value as InternalTaskStatus)
                      }
                    >
                      <option value="active">active</option>
                      <option value="resolved">resolved</option>
                    </select>
                    <div style={{ marginTop: 10 }}>
                      <span className={`${styles.badge} ${badgeClass}`}>
                        {t.status}
                      </span>
                    </div>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      </div>
    </section>
  );
}

