import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";
import BookingPage from "./pages/BookingPage";
import AdminDashboard from "./pages/AdminDashboard";

const queryClient = new QueryClient();

export default function App() {
  const [page, setPage] = useState<"client" | "admin">("client");

  return (
    <QueryClientProvider client={queryClient}>
      <nav className="app-nav">
        <button
          className={`nav-btn ${page === "client" ? "active" : ""}`}
          onClick={() => setPage("client")}
        >
          Book Appointment
        </button>
        <button
          className={`nav-btn ${page === "admin" ? "active" : ""}`}
          onClick={() => setPage("admin")}
        >
          Operator Dashboard
        </button>
      </nav>

      {page === "client" ? <BookingPage /> : <AdminDashboard />}
    </QueryClientProvider>
  );
}