"use client";

import { useMemo, useState } from "react";

import InternalTasksPanel from "@/components/InternalTasksPanel";

export default function HomePage() {
  const [bookingId, setBookingId] = useState("B1");

  const normalized = useMemo(() => bookingId.trim(), [bookingId]);

  return (
    <main style={{ maxWidth: 980, margin: "0 auto", padding: 24 }}>
      <header style={{ marginBottom: 18 }}>
        <h1 style={{ margin: 0, fontSize: 22 }}>Internal Tasks Demo</h1>
        <p style={{ margin: "8px 0 0", color: "#5b6472" }}>
          Введите `booking_id` и создавайте internal tasks.
        </p>
      </header>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          // InternalTasksPanel сам перезагрузит данные при смене props.
        }}
        style={{
          display: "flex",
          gap: 8,
          alignItems: "center",
          marginBottom: 16,
          flexWrap: "wrap",
        }}
      >
        <label style={{ fontWeight: 600 }} htmlFor="booking-id-input">
          Booking ID
        </label>
        <input
          id="booking-id-input"
          value={bookingId}
          onChange={(e) => setBookingId(e.target.value)}
          placeholder="e.g. B1"
          style={{
            padding: "10px 12px",
            borderRadius: 8,
            border: "1px solid #d0d7e2",
            minWidth: 220,
          }}
        />
        <button
          type="submit"
          style={{
            padding: "10px 14px",
            borderRadius: 8,
            border: "1px solid #0b5cff",
            background: "#0b5cff",
            color: "white",
            fontWeight: 700,
            cursor: "pointer",
          }}
        >
          Load
        </button>
      </form>

      <InternalTasksPanel bookingId={normalized || "B1"} />
    </main>
  );
}

