import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getAdminSlots, bulkCreateSlots, deactivateSlot } from "../api/slots";
import { getAdminBookings } from "../api/bookings";

// ─── Helpers ────────────────────────────────────────────────────────────────

function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString("en-GB", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}

function StatusBadge({ status }) {
 const colours = {
  confirmed:  { background: "#dcfce7", color: "#16a34a" },
  cancelled:  { background: "#fee2e2", color: "#dc2626" },
  available:  { background: "#dcfce7", color: "#16a34a" },
  booked:     { background: "#fef9c3", color: "#ca8a04" },
  inactive:   { background: "#f3f4f6", color: "#9ca3af" },
};
  const style = colours[status] || { background: "#f3f4f6", color: "#666" };
  return (
    <span style={{ ...style, padding: "2px 10px", borderRadius: 99, fontSize: 12, fontWeight: 600 }}>
      {status}
    </span>
  );
}

// ─── Bulk Slot Form ──────────────────────────────────────────────────────────

function BulkSlotForm({ onSuccess }) {
  const [rows, setRows] = useState([{ starts_at: "", ends_at: "" }]);
  const [result, setResult] = useState(null);
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (slots) => bulkCreateSlots(slots),
    onSuccess: (data) => {
      setResult(data);
      queryClient.invalidateQueries({ queryKey: ["admin-slots"] });
      if (onSuccess) onSuccess();
    },
    onError: (err) => {
      const errMsg = Array.isArray(err) ? JSON.stringify(err) : (err.message || JSON.stringify(err));
        setResult({ error: errMsg });
    }
  });

  function addRow() {
    setRows([...rows, { starts_at: "", ends_at: "" }]);
  }

  function removeRow(i) {
    setRows(rows.filter((_, idx) => idx !== i));
  }

  function updateRow(i, field, value) {
    const updated = [...rows];
    updated[i][field] = value;
    setRows(updated);
  }

  function handleSubmit(e) {
    e.preventDefault();
    setResult(null);
    const slots = rows
        .filter(r => r.starts_at && r.ends_at)
        .map(r => ({
            starts_at: r.starts_at + ":00+00:00",
            ends_at: r.ends_at + ":00+00:00",
        }));

    if (slots.length === 0) {
      setResult({ error: "Fill in at least one slot." });
      return;
    }
    mutation.mutate(slots);
  }

  return (
    <div className="admin-card">
      <h3>Create Slots</h3>
      <form onSubmit={handleSubmit}>
        <div className="bulk-rows">
          {rows.map((row, i) => (
            <div key={i} className="bulk-row">
              <div className="bulk-row-inputs">
                <label>
                  Start
                  <input
                    type="datetime-local"
                    value={row.starts_at}
                    onChange={e => updateRow(i, "starts_at", e.target.value)}
                    required
                  />
                </label>
                <label>
                  End
                  <input
                    type="datetime-local"
                    value={row.ends_at}
                    onChange={e => updateRow(i, "ends_at", e.target.value)}
                    required
                  />
                </label>
              </div>
              {rows.length > 1 && (
                <button type="button" className="remove-row-btn" onClick={() => removeRow(i)}>✕</button>
              )}
            </div>
          ))}
        </div>

        <div className="bulk-actions">
          <button type="button" className="add-row-btn" onClick={addRow}>+ Add another slot</button>
          <button type="submit" disabled={mutation.isPending}>
            {mutation.isPending ? "Creating..." : `Create ${rows.length} slot${rows.length > 1 ? "s" : ""}`}
          </button>
        </div>
      </form>

    {result && !result.error && (
    <div>
        {result.created > 0 && (
        <div className="result-box success">
            ✓ Created {result.created} slot{result.created !== 1 ? "s" : ""}
        </div>
        )}
        {result.errors?.length > 0 && (
        <div className="result-box error-box">
            {result.errors.map((e, i) => (
            <div key={i}>
                Slot {e.index + 1} failed: {e.error} (was: {new Date(e.starts_at).toLocaleString('en-GB', {day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit'})})
            </div>
            ))}
        </div>
        )}
    </div>
    )}
    {result?.error && <div className="result-box error-box">{result.error}</div>}
    </div>
  );
}

// ─── Slots Table ─────────────────────────────────────────────────────────────

function SlotsTable() {
  const queryClient = useQueryClient();
  const { data: slots, isLoading, isError } = useQuery({
    queryKey: ["admin-slots"],
    queryFn: getAdminSlots,
  });

  const deactivate = useMutation({
    mutationFn: (slotId) => deactivateSlot(slotId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-slots"] }),
  });

  if (isLoading) return <p className="loading">Loading slots...</p>;
  if (isError) return <p className="error">Failed to load slots.</p>;
  if (!slots?.length) return <p className="empty">No slots yet. Create some above.</p>;

  return (
    <div className="admin-table-wrap">
      <table className="admin-table">
        <thead>
          <tr>
            <th>Start</th>
            <th>End</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {slots.map(slot => (
            <tr key={slot.id}>
              <td>{formatDate(slot.starts_at)}</td>
              <td>{formatDate(slot.ends_at)}</td>
             <td>
                {!slot.is_active
                    ? <StatusBadge status="inactive" />
                    : slot.is_available
                    ? <StatusBadge status="available" />
                    : <StatusBadge status="booked" />}
                </td>
              <td>
                {slot.is_active && slot.is_available && (
                  <button
                    className="deactivate-btn"
                    onClick={() => deactivate.mutate(slot.id)}
                    disabled={deactivate.isPending}
                  >
                    Deactivate
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// ─── Bookings Table ───────────────────────────────────────────────────────────

function BookingsTable() {
  const { data: bookings, isLoading, isError } = useQuery({
    queryKey: ["admin-bookings"],
    queryFn: getAdminBookings,
  });

  if (isLoading) return <p className="loading">Loading bookings...</p>;
  if (isError) return <p className="error">Failed to load bookings.</p>;
  if (!bookings?.length) return <p className="empty">No bookings yet.</p>;

  return (
    <div className="admin-table-wrap">
      <table className="admin-table">
        <thead>
          <tr>
            <th>Client</th>
            <th>Email</th>
            <th>Status</th>
            <th>Booked At</th>
            <th>Token</th>
          </tr>
        </thead>
        <tbody>
          {bookings.map(b => (
            <tr key={b.id}>
              <td>{b.client_name}</td>
              <td>{b.client_email}</td>
              <td><StatusBadge status={b.status} /></td>
              <td>{formatDate(b.created_at)}</td>
              <td><code style={{ fontSize: 11 }}>{b.confirm_token.slice(0, 8)}…</code></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// ─── Main Dashboard ───────────────────────────────────────────────────────────

export default function AdminDashboard() {
  const [tab, setTab] = useState("slots");

  return (
    <div className="admin-page">
      <header className="admin-header">
        <div>
          <h1>Operator Dashboard</h1>
          <p className="admin-subtitle">Manage slots and view bookings</p>
        </div>
      </header>

      <BulkSlotForm />

      <div className="admin-tabs">
        <button
          className={`tab-btn ${tab === "slots" ? "active" : ""}`}
          onClick={() => setTab("slots")}
        >
          All Slots
        </button>
        <button
          className={`tab-btn ${tab === "bookings" ? "active" : ""}`}
          onClick={() => setTab("bookings")}
        >
          All Bookings
        </button>
      </div>

      {tab === "slots" && <SlotsTable />}
      {tab === "bookings" && <BookingsTable />}
    </div>
  );
}