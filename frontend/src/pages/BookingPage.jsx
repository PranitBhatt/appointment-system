import { useState } from "react";
import SlotPicker from "../components/SlotPicker";
import BookingForm from "../components/BookingForm";
import Confirmation from "../components/Confirmation";

// Three steps in the booking flow
const STEPS = { SELECT_SLOT: "SELECT_SLOT", FILL_FORM: "FILL_FORM", CONFIRMED: "CONFIRMED" };

export default function BookingPage() {
  const [step, setStep] = useState(STEPS.SELECT_SLOT);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [booking, setBooking] = useState(null);

  function handleSlotSelect(slot) {
    setSelectedSlot(slot);
    setStep(STEPS.FILL_FORM);
  }

  function handleBookingSuccess(newBooking) {
    setBooking(newBooking);
    setStep(STEPS.CONFIRMED);
  }

  function handleCancel() {
    // Reset to start after cancellation
    setSelectedSlot(null);
    setBooking(null);
    setStep(STEPS.SELECT_SLOT);
  }

  return (
    <div className="booking-page">
      <header>
        <h1>Book an Appointment</h1>
      </header>

      <main>
        {/* Step indicator */}
        <div className="steps">
          <span className={step === STEPS.SELECT_SLOT ? "active" : ""}>1. Choose Slot</span>
          <span className={step === STEPS.FILL_FORM ? "active" : ""}>2. Your Details</span>
          <span className={step === STEPS.CONFIRMED ? "active" : ""}>3. Confirmed</span>
        </div>

        {step === STEPS.SELECT_SLOT && (
          <SlotPicker onSelect={handleSlotSelect} selectedSlotId={selectedSlot?.id} />
        )}

        {step === STEPS.FILL_FORM && (
          <>
            <button className="back-btn" onClick={() => setStep(STEPS.SELECT_SLOT)}>
              ← Back
            </button>
            <BookingForm slot={selectedSlot} onSuccess={handleBookingSuccess} />
          </>
        )}

        {step === STEPS.CONFIRMED && (
          <Confirmation booking={booking} onCancel={handleCancel} />
        )}
      </main>
    </div>
  );
}