import { useQuery } from "@tanstack/react-query";
import { getAvailableSlots } from "../api/slots";

function formatSlot(slot) {
  const start = new Date(slot.starts_at);
  const end = new Date(slot.ends_at);
  const dateStr = start.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' });
  const startTime = start.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  const endTime = end.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  return `${dateStr} ${startTime} – ${endTime}`;
}

export default function SlotPicker({ onSelect, selectedSlotId }) {
  const { data: slots, isLoading, isError, error } = useQuery({
    queryKey: ["slots"],
    queryFn: getAvailableSlots,
  });

  if (isLoading) return <p className="loading">Loading available slots...</p>;
  if (isError) return <p className="error">Failed to load slots: {error.message}</p>;
  if (!slots || slots.length === 0) return <p className="empty">No slots available right now.</p>;

  return (
    <div className="slot-picker">
      <h2>Pick a time</h2>
      <ul>
        {slots.map((slot) => (
          <li key={slot.id}>
            <button
              className={`slot-btn ${selectedSlotId === slot.id ? "selected" : ""}`}
              onClick={() => onSelect(slot)}
            >
              {formatSlot(slot)}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}