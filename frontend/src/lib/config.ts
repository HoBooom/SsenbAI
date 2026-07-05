/**
 * Data-source switch for the one-layer seam (lib/api.ts + lib/auth.ts).
 *
 *   NEXT_PUBLIC_DATA_SOURCE = "mock" (default) | "api"
 *   NEXT_PUBLIC_API_BASE_URL = Core API origin (default http://localhost:8000)
 *
 * NEXT_PUBLIC_* values are inlined at build time, so DATA_SOURCE is a
 * build-time constant on both server and client.
 */
export type DataSource = "mock" | "api";

export const DATA_SOURCE: DataSource =
  process.env.NEXT_PUBLIC_DATA_SOURCE === "api" ? "api" : "mock";

export const API_BASE_URL: string =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
