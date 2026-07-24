import type { NextConfig } from "next";
import { PHASE_DEVELOPMENT_SERVER } from "next/constants";

export default function nextConfig(phase: string): NextConfig {
  return {
    // A running dev server and `next build` otherwise overwrite the same
    // manifests, leaving client navigation with missing server chunks.
    // NEXT_DIST_DIR lets a second dev server (e.g. mock-mode QA on another
    // port) run from the same checkout without clobbering this one's cache.
    distDir:
      process.env.NEXT_DIST_DIR ??
      (phase === PHASE_DEVELOPMENT_SERVER ? ".next-dev" : ".next"),
  };
}
