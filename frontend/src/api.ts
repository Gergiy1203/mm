import axios from "axios";

const TOKEN_KEY = "ocr_dashboard_token";

export const api = axios.create({
  baseURL: "/api",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export interface Product {
  id: number;
  serial_number: string;
  name: string;
  check_code: string | null;
  asin: string | null;
}

export interface Invoice {
  id: number;
  product_id: number;
  purchase_date: string;
  price: number;
  currency: string;
  notes: string | null;
  pdf_path: string | null;
}

export interface EmailItem {
  uid: string;
  subject: string | null;
  from_addr: string | null;
  received_at: string | null;
  processed: boolean;
}

export interface PricePoint {
  date: string;
  retail: number | null;
  msrp: number | null;
  source: string | null;
}
