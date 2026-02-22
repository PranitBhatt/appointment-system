import client from "./client";

export const createBooking = (slotId, clientName, clientEmail) =>
  client.post("/bookings", {
    slot_id: slotId,
    client_name: clientName,
    client_email: clientEmail,
  });

export const getBooking = (token) => client.get(`/bookings/${token}`);

export const cancelBooking = (token) => client.delete(`/bookings/${token}`);

export const getAdminBookings = () => client.get("/admin/bookings");