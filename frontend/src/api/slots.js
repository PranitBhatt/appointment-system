import client from "./client";

export const getAvailableSlots = () => client.get("/slots");

export const getAdminSlots = () => client.get("/admin/slots");

export const createSlot = (startsAt, endsAt) =>
  client.post("/slots", { starts_at: startsAt, ends_at: endsAt });

export const bulkCreateSlots = (slots) =>
  client.post("/admin/slots/bulk", { slots });

export const deactivateSlot = (slotId) =>
  client.delete(`/admin/slots/${slotId}`);