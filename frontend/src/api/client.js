import axios from "axios";

const client = axios.create({
  baseURL: "http://localhost:5000/api/v1",
  headers: { "Content-Type": "application/json" },
});

// Every response comes back as { data, error }
// Unwrap it here so components get clean data or a thrown error
client.interceptors.response.use(
  (response) => {
    if (response.data.error) {
      return Promise.reject(response.data.error);
    }
    return response.data.data;
  },
  (error) => {
    const apiError = error.response?.data?.error;
    return Promise.reject(apiError || { code: "NETWORK_ERROR", message: "Network error" });
  }
);

export default client;