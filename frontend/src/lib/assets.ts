/**
 * Static asset paths (public/). Single source for mascot art so components
 * never hardcode filenames.
 *
 * Real brand art supplied by the user (assets/images/) and copied into public/.
 */
export const MASCOT = {
  men: "/home_men.png",
  alphabet: "/home_alphabet.png",
} as const;

/** Brand mark shown in nav + footer. */
export const BRAND = {
  icon: "/SsenbAI_icon.png",
} as const;
