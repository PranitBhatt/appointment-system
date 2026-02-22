import { useState } from "react";
import { cancelBooking } from "../api/bookings";

export default function Confirmation({ booking, onCancel }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [cancelled, setCancelled] = useState(booking.status === "cancelled");

  async function handleCancel() {
    if (!window.confirm("Are you sure you want to cancel this booking?")) return;
    setLoading(true);
    setError(null);

    try {
      await cancelBooking(booking.confirm_token);
      setCancelled(true);
      onCancel();
    } catch (err) {
      setError(err.message || "Could not cancel booking.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="confirmation">
      {cancelled ? (
        <>
          <h2>Booking Cancelled</h2>
          <p>Your booking has been cancelled successfully.</p>
          <button className="back-btn" onClick={onCancel}>
            ← Book another slot
          </button>
        </>
      ) : (
        <>
          <h2>Booking Confirmed! ✓</h2>
          <p>Hi <strong>{booking.client_name}</strong>, you're booked in.</p>
          <p>
         Time: <strong>
  {booking.created_at
    ? new Date(booking.created_at).toLocaleString("en-GB", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "numeric",
        minute: "2-digit",
        hour12: true,
      })
    : "See confirmation token"}
</strong>
          </p>
          <p className="token">
            Confirmation: <code>{booking.confirm_token}</code>
          </p>

          {error && <p className="error">{error}</p>}

          <div className="confirmation-actions">
            <button className="back-btn" onClick={onCancel}>
              ← Book another slot
            </button>
            <button
              className="cancel-btn"
              onClick={handleCancel}
              disabled={loading}
            >
              {loading ? "Cancelling..." : "Cancel Booking"}
            </button>
          </div>
        </>
      )}
    </div>
  );
}