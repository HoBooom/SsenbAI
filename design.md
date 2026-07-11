---
name: paper-and-ink
title: "Paper & Ink — a classic-Notion design language"
description: >
  A clean, explicit, slightly-angular design system synthesized from the classic
  Notion marketing site, the Notion Tasks & Issues board UI, and Hellotime's
  marketing pages. Monochrome ink on paper, hairline-defined surfaces, tight
  radii (3–8px, never pills), one coral accent for actions, and color reserved
  for small tinted tag chips and saturated headline highlight chips.
colors:
  primary: "#EB5757"            # coral red — the single marketing action color
  primary-active: "#D64545"     # pressed coral
  on-primary: "#FFFFFF"
  app-accent: "#2EAADC"         # classic Notion app blue — in-app actions only
  app-accent-active: "#2795C2"
  ink-solid: "#191919"          # solid black button fill (Hellotime-style CTA)
  canvas: "#FFFFFF"             # default page canvas
  canvas-soft: "#F7F6F3"        # warm cream — app/board surfaces, featured tiers
  surface: "#FFFFFF"            # cards, panels, nav, fields
  hairline: "#E9E9E7"           # 1px borders and dividers (rgba(15,15,15,0.09))
  border-input: "#D3D1CB"       # slightly darker field border
  ink: "#37352F"                # primary text — Notion's warm near-black
  ink-secondary: "#787774"      # secondary copy (rgba(55,53,47,0.65))
  ink-muted: "#9B9A97"          # supporting / muted copy
  ink-faint: "#C4C3C0"          # placeholders, disabled, metadata
  # --- tinted tag-chip pairs (background / text) — data & metadata only ---
  tag-gray-bg: "#EBECED"
  tag-gray-text: "#64645F"
  tag-brown-bg: "#E9E5E3"
  tag-brown-text: "#64473A"
  tag-orange-bg: "#FAEBDD"
  tag-orange-text: "#D9730D"
  tag-yellow-bg: "#FBF3DB"
  tag-yellow-text: "#DFAB01"
  tag-green-bg: "#DDEDEA"
  tag-green-text: "#0F7B6C"
  tag-blue-bg: "#DDEBF1"
  tag-blue-text: "#0B6E99"
  tag-purple-bg: "#EAE4F2"
  tag-purple-text: "#6940A5"
  tag-pink-bg: "#F4DFEB"
  tag-pink-text: "#AD1A72"
  tag-red-bg: "#FBE4E4"
  tag-red-text: "#E03E3E"
  # --- saturated highlight-chip / data-bar palette (decorative) ---
  chip-blue: "#2F80ED"
  chip-green: "#219653"
  chip-orange: "#F2994A"
  chip-red: "#EB5757"
  chip-purple: "#9B51E0"
  # --- semantic (derived from the tag palette) ---
  success: "#0F7B6C"
  warning: "#D9730D"
  danger: "#E03E3E"
typography:
  font-family: "Inter, Pretendard, 'Noto Sans KR', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
  font-family-korean-primary: "Pretendard"          # 한글 1순위 — Inter와 골격이 맞는 페어
  font-family-korean-fallback: "'Noto Sans KR'"     # Pretendard 미로드 시 폴백
  display-1: { size: 56px, weight: 700, lineHeight: 1.05, letterSpacing: -1.25px }
  display-2: { size: 44px, weight: 700, lineHeight: 1.08, letterSpacing: -0.875px }
  heading-1: { size: 36px, weight: 700, lineHeight: 1.15, letterSpacing: -0.5px }
  heading-2: { size: 28px, weight: 700, lineHeight: 1.2, letterSpacing: -0.25px }
  heading-3: { size: 20px, weight: 600, lineHeight: 1.3, letterSpacing: -0.1px }
  title: { size: 17px, weight: 600, lineHeight: 1.4, letterSpacing: 0px }
  body-md: { size: 16px, weight: 400, lineHeight: 1.55, letterSpacing: 0px }
  body-sm: { size: 14px, weight: 400, lineHeight: 1.5, letterSpacing: 0px }
  button: { size: 14px, weight: 500, lineHeight: 1, letterSpacing: 0px }
  caption: { size: 13px, weight: 400, lineHeight: 1.45, letterSpacing: 0px }
  tag: { size: 12px, weight: 500, lineHeight: 1.2, letterSpacing: 0px }
  eyebrow: { size: 12px, weight: 600, lineHeight: 1.3, letterSpacing: 1px, transform: uppercase }
spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 32px
  xxl: 48px
rounded:
  xs: 3px      # tag chips, kanban cards, tooltips, in-app buttons
  sm: 4px      # marketing buttons, inputs, small tiles
  md: 6px      # menus, popovers, headline highlight chips
  lg: 8px      # marketing cards, screenshot frames, image wells
  xl: 12px     # large media wells only (rare)
  full: 9999px # avatars and traffic-light dots ONLY — never buttons or cards
shadows:
  card: "rgba(15,15,15,0.06) 0px 0px 0px 1px, rgba(15,15,15,0.06) 0px 2px 4px"
  raised: "rgba(15,15,15,0.05) 0px 0px 0px 1px, rgba(15,15,15,0.08) 0px 3px 6px, rgba(15,15,15,0.06) 0px 9px 24px"
  modal: "rgba(15,15,15,0.05) 0px 0px 0px 1px, rgba(15,15,15,0.1) 0px 3px 6px, rgba(15,15,15,0.2) 0px 9px 24px"
components:
  nav-bar: { background: "{colors.canvas}", text: "{colors.ink}", typography: "{typography.body-sm}", padding: "{spacing.md} {spacing.lg}", border-bottom: "none" }
  button-primary: { background: "{colors.primary}", text: "{colors.on-primary}", typography: "{typography.button}", rounded: "{rounded.sm}", padding: "8px 16px" }
  button-primary-pressed: { background: "{colors.primary-active}", text: "{colors.on-primary}", rounded: "{rounded.sm}" }
  button-ink: { background: "{colors.ink-solid}", text: "{colors.on-primary}", typography: "{typography.button}", rounded: "{rounded.lg}", padding: "10px 20px" }
  button-secondary: { background: "{colors.surface}", text: "{colors.ink}", typography: "{typography.button}", rounded: "{rounded.sm}", border: "1px solid {colors.border-input}", padding: "8px 16px" }
  button-app-accent: { background: "{colors.app-accent}", text: "{colors.on-primary}", typography: "{typography.button}", rounded: "{rounded.xs}", padding: "4px 10px" }
  tag-chip: { background: "{colors.tag-*-bg}", text: "{colors.tag-*-text}", typography: "{typography.tag}", rounded: "{rounded.xs}", padding: "2px 6px" }
  status-chip: { background: "{colors.tag-*-bg}", text: "{colors.tag-*-text}", typography: "{typography.tag}", rounded: "{rounded.xs}", padding: "2px 8px" }
  kanban-card: { background: "{colors.surface}", text: "{colors.ink}", typography: "{typography.body-sm}", rounded: "{rounded.xs}", shadow: "{shadows.card}", padding: "{spacing.xs} 10px" }
  board-column: { background: "transparent", header-typography: "{typography.body-sm}", count-color: "{colors.ink-muted}", gap: "{spacing.xs}" }
  feature-card: { background: "{colors.surface}", text: "{colors.ink}", typography: "{typography.body-md}", rounded: "{rounded.lg}", border: "1px solid {colors.hairline}", padding: "{spacing.lg}" }
  blog-card: { background: "{colors.surface}", rounded: "{rounded.lg}", border: "1px solid {colors.hairline}", title-typography: "{typography.title}", byline-typography: "{typography.caption}", byline-color: "{colors.ink-muted}" }
  pricing-plan-card: { background: "{colors.surface}", text: "{colors.ink}", rounded: "{rounded.lg}", border: "1px solid {colors.hairline}", padding: "{spacing.lg}" }
  pricing-plan-card-featured: { background: "{colors.canvas-soft}", text: "{colors.ink}", rounded: "{rounded.lg}", border: "1.5px solid {colors.primary}", padding: "{spacing.lg}" }
  text-input: { background: "{colors.surface}", text: "{colors.ink}", typography: "{typography.body-sm}", rounded: "{rounded.sm}", border: "1px solid {colors.border-input}", padding: "6px 10px" }
  screenshot-frame: { background: "{colors.surface}", rounded: "{rounded.lg}", shadow: "{shadows.raised}", chrome: "mac traffic-light bar" }
  headline-highlight-chip: { background: "{colors.chip-*}", text: "{colors.on-primary}", rounded: "{rounded.md}", padding: "0.05em 0.35em", rotation: "-1deg to 1.5deg" }
  faq-row: { background: "transparent", border-bottom: "1px solid {colors.hairline}", typography: "{typography.title}", padding: "{spacing.md} 0" }
  footer: { background: "{colors.canvas}", text: "{colors.ink-secondary}", typography: "{typography.caption}", border-top: "1px solid {colors.hairline}", padding: "{spacing.xxl} {spacing.lg}" }
  # --- kit-mirror example surfaces ---
  ex-pricing-tier: { backgroundColor: "{colors.surface}", textColor: "{colors.ink}", borderColor: "{colors.hairline}", rounded: "{rounded.lg}", padding: "{spacing.lg}" }
  ex-pricing-tier-featured: { backgroundColor: "{colors.canvas-soft}", textColor: "{colors.ink}", borderColor: "{colors.primary}", rounded: "{rounded.lg}", padding: "{spacing.lg}" }
  ex-product-selector: { backgroundColor: "{colors.surface}", rounded: "{rounded.lg}", padding: "{spacing.lg}" }
  ex-cart-drawer: { backgroundColor: "{colors.surface}", rounded: "{rounded.lg}", padding: "{spacing.lg}", item-divider: "1px solid {colors.hairline}" }
  ex-app-shell-row: { backgroundColor: "{colors.canvas-soft}", activeIndicator: "{colors.ink} text + {colors.hairline} fill", rounded: "{rounded.xs}", padding: "{spacing.xxs} {spacing.xs}" }
  ex-data-table-cell: { headerBackground: "{colors.canvas-soft}", headerTypography: "{typography.eyebrow}", bodyTypography: "{typography.body-sm}", cellPadding: "{spacing.xs} {spacing.sm}", rowBorder: "1px solid {colors.hairline}" }
  ex-auth-form-card: { backgroundColor: "{colors.surface}", rounded: "{rounded.lg}", padding: "{spacing.xl}" }
  ex-modal-card: { backgroundColor: "{colors.surface}", rounded: "{rounded.lg}", padding: "{spacing.lg}", shadow: "{shadows.modal}" }
  ex-empty-state-card: { backgroundColor: "{colors.canvas-soft}", rounded: "{rounded.lg}", padding: "{spacing.xl}", captionTypography: "{typography.caption}" }
  ex-toast: { backgroundColor: "{colors.surface}", rounded: "{rounded.md}", padding: "{spacing.sm} {spacing.md}", typography: "{typography.body-sm}", shadow: "{shadows.raised}" }
---

## Overview

Paper & Ink is the classic Notion look: black ink on white paper, organized by hairlines, warmed by one cream surface, and punctuated by exactly one red button. The default canvas is pure white `{colors.canvas}` (#ffffff) — not the tinted wash of later Notion eras — and the application surfaces (kanban boards, sidebars, tables) sit on the warm cream `{colors.canvas-soft}` (#f7f6f3), so marketing pages read as printed paper while product surfaces read as a well-worn desk. Type is warm near-black `{colors.ink}` (#37352f) set in Inter, heavy and tightly tracked at display sizes (`{typography.display-1}` pulls −1.25px at 56px), calm and book-like at body sizes.

The geometry is the defining trait, and it is **slightly angular by intention**. Nothing in this system is a pill. Tag chips and kanban cards round at a crisp 3px (`{rounded.xs}`), buttons and inputs at 4px (`{rounded.sm}`), cards and screenshot frames at 8px (`{rounded.lg}`). The corners are softened just enough to feel friendly, but every surface still reads as a rectangle — a card you could pick up, a button you could press. This is what separates the look from generic SaaS softness: radii stay small, borders stay visible, and structure is always explicit.

Color follows a strict two-tier discipline. **Structural color** is a single coral red, `{colors.primary}` (#eb5757), spent almost entirely on the primary CTA ("Try it free") and rarely anywhere else; inside product UI the action color is the classic app blue `{colors.app-accent}` (#2eaadc, the "New Item" button). **Decorative color** lives in two small systems: tinted tag chips (soft pastel backgrounds with deep matching text — `{colors.tag-pink-bg}`/`{colors.tag-pink-text}`, `{colors.tag-green-bg}`/`{colors.tag-green-text}`, and so on) that label and categorize content, and saturated headline highlight chips (`{colors.chip-blue}`, `{colors.chip-orange}`, `{colors.chip-green}`, `{colors.chip-red}`) that wrap a single word inside a big black headline, often with an emoji, slightly rotated — the one moment of play in an otherwise disciplined page. Everything else is grayscale. Illustration is exclusively black-and-white hand-drawn line art, which keeps personality high and chroma low.

**Key Characteristics:**

- Pure white `{colors.canvas}` marketing canvas; warm cream `{colors.canvas-soft}` reserved for app/board surfaces and featured emphasis
- Warm near-black `{colors.ink}` (#37352f) Inter type — heavy 700 headlines with tight negative tracking, calm 400 body
- Slightly angular geometry: 3px chips, 4px buttons, 8px cards — **no pill shapes anywhere** except avatars
- One coral action color `{colors.primary}` for marketing CTAs; classic app blue `{colors.app-accent}` for in-app actions
- Tinted tag-chip pairs (pastel background + deep text) carry all categorical color in content and UI
- Saturated headline highlight chips — a colored, slightly-rotated word-block inside a black display headline — as the signature playful gesture
- Surfaces defined by explicit 1px hairlines `{colors.hairline}` and the compact classic card shadow, never by large soft glows
- Black-and-white hand-drawn line illustrations; product screenshots framed in mac-window chrome with traffic-light dots

## Colors

> Source surfaces analysed: the classic Notion homepage ("One workspace. Every team."), the Notion Tasks & Issues kanban board, and Hellotime's About, Blog, Features and Pricing pages. All resolve to one shared system: monochrome structure, one action color, tag-chip categorical color.

### Brand & Accent

- **Coral Red** (`{colors.primary}` — #EB5757): the single marketing action color. Primary CTA fill ("Try it free"), featured-plan border, occasional inline emphasis. If a page shows one colored structural element, it is this.
- **Pressed Coral** (`{colors.primary-active}` — #D64545): the darker press state of the primary CTA.
- **App Blue** (`{colors.app-accent}` — #2EAADC): the classic in-product action color ("New Item", links inside app UI). Product context only — never on marketing CTAs alongside coral.
- **Solid Ink** (`{colors.ink-solid}` — #191919): the black-button fill for secondary marketing CTAs ("Get started for free" in Hellotime style) — a monochrome alternative that never competes with coral.

The categorical color lives in **tinted tag-chip pairs** — a soft pastel background with a deep same-hue text color. These label content (statuses, categories, assignees' tags) and never paint actions or layout:

- **Gray** `{colors.tag-gray-bg}` / `{colors.tag-gray-text}` — #EBECED / #64645F
- **Brown** `{colors.tag-brown-bg}` / `{colors.tag-brown-text}` — #E9E5E3 / #64473A
- **Orange** `{colors.tag-orange-bg}` / `{colors.tag-orange-text}` — #FAEBDD / #D9730D
- **Yellow** `{colors.tag-yellow-bg}` / `{colors.tag-yellow-text}` — #FBF3DB / #DFAB01
- **Green** `{colors.tag-green-bg}` / `{colors.tag-green-text}` — #DDEDEA / #0F7B6C
- **Blue** `{colors.tag-blue-bg}` / `{colors.tag-blue-text}` — #DDEBF1 / #0B6E99
- **Purple** `{colors.tag-purple-bg}` / `{colors.tag-purple-text}` — #EAE4F2 / #6940A5
- **Pink** `{colors.tag-pink-bg}` / `{colors.tag-pink-text}` — #F4DFEB / #AD1A72
- **Red** `{colors.tag-red-bg}` / `{colors.tag-red-text}` — #FBE4E4 / #E03E3E

A second, **saturated chip palette** exists solely for headline highlight chips and data bars/charts: `{colors.chip-blue}` #2F80ED, `{colors.chip-green}` #219653, `{colors.chip-orange}` #F2994A, `{colors.chip-red}` #EB5757, `{colors.chip-purple}` #9B51E0. These carry white text, appear at most a few per page, and are decorative — never buttons, never links.

### Surface

- **Paper White** (`{colors.canvas}` / `{colors.surface}` — #FFFFFF): the default marketing canvas and every card, panel, nav and field surface.
- **Warm Cream** (`{colors.canvas-soft}` — #F7F6F3): the app/board background, sidebar fill, table header band, and featured-tier fill. This is the "desk" the white cards sit on — use it to create figure/ground, not as the page default.
- **Hairline** (`{colors.hairline}` — #E9E9E7): 1px card borders, dividers, table rules. The system's primary structural device.
- **Input Border** (`{colors.border-input}` — #D3D1CB): the slightly darker border on form fields and secondary buttons.

### Text

- **Ink** (`{colors.ink}` — #37352F): headings and body — Notion's warm near-black, never pure #000.
- **Warm Gray** (`{colors.ink-secondary}` — #787774): secondary copy, subheadlines, footer links.
- **Stone** (`{colors.ink-muted}` — #9B9A97): bylines, timestamps, column counts, supporting copy.
- **Ash** (`{colors.ink-faint}` — #C4C3C0): placeholders, disabled states, faint metadata.

### Semantic

Semantic color is derived directly from the deep tag-text values so status never introduces new hues: **success** `{colors.success}` #0F7B6C (green tag text), **warning** `{colors.warning}` #D9730D (orange tag text), **danger** `{colors.danger}` #E03E3E (red tag text). Affirmative checklist ticks render in `{colors.success}`; destructive text in `{colors.danger}`.

## Typography

### Font Family

Everything is set in **Inter**, with the full stack `{typography.font-family}`: `Inter, Pretendard, 'Noto Sans KR', -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif`. One family carries the 56px hero and the 12px tag chip alike — no serif, no display face, no monospace in the visible system. Enable `lnum` lining numerals for tables and pricing.

**Korean (CJK) pairing — required.** Inter has no Hangul glyphs, so every Korean page MUST load a Korean sans behind Inter in the same stack. The pairing is **Pretendard** first (`{typography.font-family-korean-primary}` — designed on Inter's skeleton, so Latin/Hangul weight and x-height match seamlessly), with **Noto Sans KR** (`{typography.font-family-korean-fallback}`) as the fallback when Pretendard cannot be loaded. Latin text and numerals always render in Inter; Hangul falls through to the Korean family automatically. Load the same four weights (400/500/600/700) for both families, and apply the display-size negative letter-spacing to Korean headlines as well — Pretendard tracks tight without breaking Hangul readability, which is core to the heavy, typeset headline voice.

### Hierarchy

| Token | Size | Weight | Line Height | Letter Spacing | Use |
|---|---|---|---|---|---|
| `{typography.display-1}` | 56px | 700 | 1.05 | −1.25px | Hero headline ("One workspace. Every team.") |
| `{typography.display-2}` | 44px | 700 | 1.08 | −0.875px | Large section statements, page titles |
| `{typography.heading-1}` | 36px | 700 | 1.15 | −0.5px | Section headlines ("…so we created Hellotime.") |
| `{typography.heading-2}` | 28px | 700 | 1.2 | −0.25px | Sub-section headings, doc page titles |
| `{typography.heading-3}` | 20px | 600 | 1.3 | −0.1px | Card group titles, FAQ questions |
| `{typography.title}` | 17px | 600 | 1.4 | 0 | Card titles, blog-card titles, feature names |
| `{typography.body-md}` | 16px | 400 | 1.55 | 0 | Default marketing body copy |
| `{typography.body-sm}` | 14px | 400 | 1.5 | 0 | App UI text, kanban card titles, nav links, table rows |
| `{typography.button}` | 14px | 500 | 1 | 0 | Button labels |
| `{typography.caption}` | 13px | 400 | 1.45 | 0 | Bylines ("Sergio Panagia · Nov 18, 2024"), footnotes |
| `{typography.tag}` | 12px | 500 | 1.2 | 0 | Tag chips, status chips — sentence case, never uppercase |
| `{typography.eyebrow}` | 12px | 600 | 1.3 | +1px, UPPERCASE | "TRUSTED BY TEAMS AT" labels, table headers |

### Principles

The voice is **declarative and quiet**. Headlines are short sentences set heavy and tight — the negative tracking scales with size so display copy looks typeset, not inflated. Body copy stays at 400/1.55 and reads like a well-set book page. Hierarchy is produced almost entirely by the 700-vs-400 weight contrast plus the gray ramp (`{colors.ink}` → `{colors.ink-secondary}` → `{colors.ink-muted}`); size steps are meaningful but never theatrical. The single uppercase moment is the tracked 12px eyebrow above logo rows and table headers — everything else, including tag chips, stays sentence case.

### Note on Font Substitutes

Inter is open-source — use it directly. Apply the negative letter-spacing values above explicitly; Inter at default tracking reads noticeably looser than the reference. If Inter is unavailable, system UI stacks (SF Pro, Segoe UI) preserve the feel; avoid geometric fonts (Poppins, Montserrat) which break the document-like tone.

## Layout

### Spacing System

- **Base unit**: 4px — the app UI is genuinely dense (2px chip padding, 8px card padding), so the fine grain matters.
- **Tokens (front matter)**: `{spacing.xxs}` 4px · `{spacing.xs}` 8px · `{spacing.sm}` 12px · `{spacing.md}` 16px · `{spacing.lg}` 24px · `{spacing.xl}` 32px · `{spacing.xxl}` 48px.
- Marketing cards pad at `{spacing.lg}` (24px); kanban cards at a tight `{spacing.xs}`–10px; buttons at 8px/16px; sections separate by stacked `{spacing.xxl}` multiples (96–144px between major sections).

### Grid & Container

Content centres in a moderate max-width column — roughly 960–1140px — noticeably narrower than modern ultra-wide SaaS layouts, reinforcing the "document" feel. The hero is a two-column split (headline + CTA left, illustration or framed screenshot right). Feature sections alternate a narrow single-column text measure (~640px for prose, as on the About page's letter-style card) with 2-up and 3-up card grids (the blog grid is 3-up). Pricing sets two plan cards side by side with the featured card visually dominant. Kanban boards scroll horizontally with fixed ~280px columns.

### Whitespace Philosophy

Whitespace does the sectioning; hairlines do the bounding. Major sections are separated by large empty bands with no background changes, no divider rules, no alternating tints — the white just continues. Within a section, cards are bounded explicitly by `{colors.hairline}` borders so grouping never depends on shadow. The About-page pattern of a single centred prose card with a hand-signed sign-off is the extreme of this: one bordered rectangle floating in white.

### Responsive Strategy

#### Breakpoints

| Name | Width | Key Changes |
|---|---|---|
| Wide | 1280px+ | Full container, 3-up grids, two-column hero |
| Desktop | 1024–1280px | Standard centred container |
| Tablet | 768–1024px | Grids collapse to 2-up; hero stacks vertically |
| Mobile | ≤600px | Single column, hamburger nav, full-width CTAs, board columns swipe horizontally |

#### Touch Targets

Buttons keep ≥44px effective height on touch via vertical padding even though the desktop buttons are compact (32–40px). Kanban cards and FAQ rows are full-row tappable.

#### Collapsing Strategy

Nav condenses to wordmark + hamburger + a persistent compact `button-primary`. Card grids stack to one column with hairlines intact. The pricing pair stacks featured-first. Tables reflow to stacked label/value rows keeping the eyebrow-style headers.

#### Image Behavior

Framed screenshots (`screenshot-frame`) scale fluidly within their column and may bleed slightly past the text measure on wide screens. Black-and-white illustrations are fixed-scale decorative assets that centre and reflow without cropping. Blog-card image wells crop `cover` inside their `{rounded.lg}` top corners.

## Elevation & Depth

| Level | Treatment | Use |
|---|---|---|
| 0 — Flat | 1px `{colors.hairline}` border, no shadow | Default marketing cards, pricing cards, inputs, footer |
| 1 — Card | `{shadows.card}`: rgba(15,15,15,0.06) 0 0 0 1px + rgba(15,15,15,0.06) 0 2px 4px | Kanban cards, small floating tiles |
| 2 — Raised | `{shadows.raised}`: hairline ring + 3px and 9px/24px soft layers | Screenshot frames, hovering product panels, toasts |
| 3 — Modal | `{shadows.modal}`: ring + rgba(15,15,15,0.2) 0 9px 24px | Modals, popovers, menus |

The elevation philosophy is **compact and honest**: shadows are small, close, and always paired with (or built from) a 1px ring, so a lifted surface still reads as a bounded rectangle. There are no 40px-blur ambient glows. Most marketing surfaces use Level 0 — the hairline alone — and elevation is reserved for things that genuinely float (a kanban card on a board, a modal over a page).

### Decorative Depth

Depth-as-personality comes from three devices, none of them shadows: **mac-window chrome** around product screenshots (traffic-light dots, title bar) which makes the product feel like a real running app; **black-and-white line illustrations** of people and mascots that sit directly on the white canvas with no frame at all; and **slightly rotated headline highlight chips** whose 1–2° tilt gives flat pages a hand-placed, sticker-like liveliness. Data surfaces add color through chart bars and timeline blocks in the saturated chip palette.

## Shapes

### Border Radius Scale

| Token | Value | Use |
|---|---|---|
| `{rounded.xs}` | 3px | Tag chips, status chips, kanban cards, in-app buttons, tooltips |
| `{rounded.sm}` | 4px | Marketing buttons, text inputs, small tiles |
| `{rounded.md}` | 6px | Menus, popovers, headline highlight chips, toasts |
| `{rounded.lg}` | 8px | Marketing cards, blog cards, pricing cards, screenshot frames |
| `{rounded.xl}` | 12px | Oversized media wells only — use sparingly |
| `{rounded.full}` | 9999px | Avatars and traffic-light dots ONLY |

The scale is deliberately compressed at the bottom. The signature "slightly angular" feel comes from living in the 3–8px range: corners visibly turn, but every element remains unmistakably rectangular. **There are no pill buttons, no pill badges, no capsule cards in this system.** A fully-rounded element is either an avatar or a mistake.

### Photography Geometry

There is essentially no photography. Product screenshots are the imagery, always presented inside `screenshot-frame` mac-window chrome at `{rounded.lg}` with a raised shadow. Blog and feature cards use flat illustrated image wells (white or very light backgrounds with small colored objects — bar charts, timeline blocks, icon grids) clipped to the card's top radius. Avatars are small circles (`{rounded.full}`, 18–24px) that appear inline on kanban cards and byline rows.

## Components

> **No hover states documented.** Every spec below documents Default and Active/Pressed states only. Variants live as separate `components:` front-matter entries.

### Navigation

**`nav-bar`** — Top navigation

- White `{colors.canvas}` bar with no bottom border (the white simply continues into the hero); wordmark left, plain `{typography.body-sm}` `{colors.ink}` text links centre-left, and on the right a "Log in" text link plus a compact `button-primary`. Height ~56–64px, padding `{spacing.md}` `{spacing.lg}`. Links carry no underline; the current page's link dims to `{colors.ink-muted}`. Collapses to wordmark + hamburger + CTA below tablet.

### Buttons

**`button-primary`** — Marketing CTA ("Try it free")

- Background `{colors.primary}`, text `{colors.on-primary}`, type `{typography.button}`, radius `{rounded.sm}` (4px — a rectangle, not a pill), padding `8px 16px` (compact nav variant) or `12px 24px` at `16px/500` (hero variant). The only coral element on the page.
- Pressed state: `button-primary-pressed` (background `{colors.primary-active}`).

**`button-ink`** — Solid black CTA ("Get started for free")

- Background `{colors.ink-solid}`, text `{colors.on-primary}`, type `{typography.button}` at 15–16px, radius `{rounded.lg}` (8px), padding `10px 20px`. The monochrome CTA used on pages where coral is being rested, and for repeated mid-page CTAs. Never place `button-ink` and `button-primary` in the same CTA pair.

**`button-secondary`** — Bordered secondary action ("Get in touch", "Get started")

- White `{colors.surface}` fill, `{colors.ink}` text, 1px `{colors.border-input}` border, radius `{rounded.sm}`, padding `8px 16px`. Pairs beside either primary button.

**`button-app-accent`** — In-app action ("New Item")

- Background `{colors.app-accent}`, white text, tight radius `{rounded.xs}` (3px), compact padding `4px 10px`, `{typography.button}`. Product-UI context only.

### Cards & Containers

**`kanban-card`** — Board task card

- White `{colors.surface}`, radius `{rounded.xs}` (3px), `{shadows.card}`, padding `{spacing.xs}` 10px. Stacks: `{typography.body-sm}` 500-weight title, a wrapping row of `tag-chip`s, then an assignee row of 18px avatars + `{colors.ink-muted}` names and a `{typography.caption}` timestamp. The densest, most angular surface in the system.

**`board-column`** — Kanban column

- Transparent on the cream `{colors.canvas-soft}` board. Header row: a `status-chip` (e.g. "In Progress" on `{colors.tag-purple-bg}`) + `{colors.ink-muted}` count + ghost "⋯"/"+" icon buttons. Cards stack at `{spacing.xs}` gaps; a muted "+ Add an item" ghost row closes the column.

**`feature-card`** — Marketing content card

- White `{colors.surface}`, 1px `{colors.hairline}` border, radius `{rounded.lg}` (8px), padding `{spacing.lg}`, `{typography.title}` heading + `{typography.body-md}` `{colors.ink-secondary}` copy. Flat by default — the border does the work.

**`blog-card`** — Post card

- `feature-card` chrome with a flat illustrated image well clipped to the top corners, then padded `{typography.title}` post title and a `{typography.caption}` `{colors.ink-muted}` byline ("Author · Date"). Entire card is the link target.

**`pricing-plan-card`** — Plan column

- White, hairline border, radius `{rounded.lg}`, padding `{spacing.lg}`. Plan name at `{typography.heading-3}`, price with a large 700-weight numeral, `{colors.success}` check rows at `{typography.body-sm}`, and a full-width `button-secondary` or `button-ink`.

**`pricing-plan-card-featured`** — Highlighted plan

- Same shape with `{colors.canvas-soft}` cream fill and a 1.5px `{colors.primary}` border — surface tint plus the accent ring mark the recommended tier; it may also render slightly larger than its sibling. Its CTA is the page's primary button.

### Inputs & Forms

**`text-input`** — Text / email field

- White `{colors.surface}`, `{colors.ink}` text with `{colors.ink-faint}` placeholder, 1px `{colors.border-input}` border, radius `{rounded.sm}` (4px), padding `6px 10px`, `{typography.body-sm}`. Focus swaps the border to `{colors.app-accent}` (in-app) or `{colors.ink}` (marketing) — no glow rings.

### Signature Components

**`tag-chip`** — Categorical label

- The system's color carrier: `{typography.tag}` sentence-case text on a tinted pair (e.g. `{colors.tag-green-bg}` + `{colors.tag-green-text}`), radius `{rounded.xs}` (3px), padding `2px 6px`. Chips wrap in rows on cards and tables; pick hues by category meaning and keep assignments consistent.

**`headline-highlight-chip`** — Colored word inside a display headline

- A single word (optionally emoji-prefixed) inside `{typography.display-1}`/`display-2}` wrapped in a saturated chip: background from `{colors.chip-*}`, white text, radius `{rounded.md}`, padding `0.05em 0.35em`, rotated −1° to +1.5°. Use 1–4 per headline, each a different hue ("Schedule **People** and **project** in a **simple** and **easy** way"). This is the brand's one loud gesture — never use it in body copy or UI.

**`screenshot-frame`** — Mac-window product screenshot

- Product imagery sits in a white window with a title bar carrying three traffic-light dots (`{rounded.full}`, red/yellow/green), radius `{rounded.lg}`, `{shadows.raised}`. Signals "this is the real app" on every hero and feature section.

**`faq-row`** — Accordion question row

- `{typography.heading-3}`-weight question at 16–17px, right-aligned chevron, `{spacing.md}` vertical padding, 1px `{colors.hairline}` bottom border per row. Expanded answers set in `{typography.body-md}` `{colors.ink-secondary}`. No card chrome — the hairline list is the component.

**`logo-row`** — Social proof strip

- `{typography.eyebrow}` "TRUSTED BY TEAMS AT" label in `{colors.ink-muted}`, then a row of grayscale wordmark logos at matched optical height. Always grayscale — logos never bring color.

**`footer`** — Site footer

- White `{colors.canvas}` with a 1px `{colors.hairline}` top rule; multi-column directory of `{typography.caption}` `{colors.ink-secondary}` links under 600-weight `{colors.ink}` column headers; wordmark + tagline in the first column; a legal hairline row at the very bottom in `{colors.ink-muted}`.

### Examples (illustrative)

> Kit-mirror demonstration surfaces. Each `ex-*` entry references brand-native primitives so downstream consumers (`/preview-design`, `/generate-kit`) re-skin the same 10 surfaces consistently.

**`ex-pricing-tier`** — Default pricing tier card. Re-uses `pricing-plan-card` chrome: white surface, hairline border, `{rounded.lg}`.
- Properties: `backgroundColor`, `textColor`, `borderColor`, `rounded`, `padding`

**`ex-pricing-tier-featured`** — Featured tier: `{colors.canvas-soft}` fill + `{colors.primary}` border ring (tint + accent ring, not polarity inversion — this system never inverts to dark).
- Properties: `backgroundColor`, `textColor`, `borderColor`, `rounded`, `padding`

**`ex-product-selector`** — What's-included summary card, re-purposed for SaaS / B2B verticals; check rows use `{colors.success}` ticks.
- Properties: `backgroundColor`, `rounded`, `padding`

**`ex-cart-drawer`** — Subscription/line-item summary; items divided by `{colors.hairline}` rules, totals in 700-weight `{colors.ink}`.
- Properties: `backgroundColor`, `rounded`, `padding`, `item-divider`

**`ex-app-shell-row`** — Sidebar nav row on the cream `{colors.canvas-soft}` sidebar; active row gets a `{colors.hairline}`-tone fill at `{rounded.xs}` with 600-weight `{colors.ink}` text (no colored indicator bar).
- Properties: `backgroundColor`, `activeIndicator`, `rounded`, `padding`

**`ex-data-table-cell`** — Table chrome: `{colors.canvas-soft}` header band with `{typography.eyebrow}` headers, `{typography.body-sm}` body cells, `{colors.hairline}` row rules, tag-chips inline in cells.
- Properties: `headerBackground`, `headerTypography`, `bodyTypography`, `cellPadding`, `rowBorder`

**`ex-auth-form-card`** — Sign-in card: `feature-card` chrome with `text-input` primitives and a full-width `button-ink`.
- Properties: `backgroundColor`, `rounded`, `padding`

**`ex-modal-card`** — Modal dialog: `feature-card` chrome lifted by `{shadows.modal}`.
- Properties: `backgroundColor`, `rounded`, `padding`

**`ex-empty-state-card`** — Empty state: cream `{colors.canvas-soft}` well framing a black-and-white line illustration + `{typography.caption}` explanation.
- Properties: `backgroundColor`, `rounded`, `padding`, `captionTypography`

**`ex-toast`** — Toast: white surface, `{rounded.md}`, `{shadows.raised}`, `{typography.body-sm}`, optional leading `{colors.success}`/`{colors.danger}` icon.
- Properties: `backgroundColor`, `rounded`, `padding`, `typography`

## Do's and Don'ts

### Do

- Keep every radius in the 3–8px band: `{rounded.xs}` for chips and kanban cards, `{rounded.sm}` for buttons and inputs, `{rounded.lg}` for cards. The slightly angular corner IS the brand.
- Bound surfaces with explicit 1px `{colors.hairline}` borders; add shadow only when something genuinely floats, and keep it compact (`{shadows.card}` / `{shadows.raised}`).
- Spend `{colors.primary}` on one CTA per view; use `{colors.ink-solid}` black buttons for repeated or secondary CTAs and `{colors.app-accent}` only inside product UI.
- Carry all categorical color in `tag-chip` tinted pairs — pastel background with the matching deep text color, sentence case, 3px corners.
- Reserve the saturated `{colors.chip-*}` palette for headline highlight chips (with their subtle rotation) and chart/data bars.
- Set headlines heavy (700) and tight (apply the negative tracking explicitly); keep body at 400/1.55 in warm `{colors.ink}` on white.
- Frame every product screenshot in `screenshot-frame` mac-window chrome; keep illustrations strictly black-and-white line art.
- Use cream `{colors.canvas-soft}` for app shells, table headers, empty-state wells and the featured pricing tier — the warm layer under white cards.

### Don't

- Don't use pill shapes — no `{rounded.full}` buttons, badges, or cards; full rounding belongs to avatars and traffic-light dots only.
- Don't paint CTAs or links with tag or chip palette colors — categorical color never becomes interactive color.
- Don't put coral `{colors.primary}` and the app blue `{colors.app-accent}` on the same surface; they belong to different contexts (marketing vs product).
- Don't replace hairlines with big soft shadows or borderless floating cards — unbounded surfaces break the explicit, paper-like structure.
- Don't tint the page canvas — marketing pages stay pure white; cream is a component-level surface, not a section background.
- Don't set tag chips in uppercase or add letter-spacing to them; the only uppercase in the system is the `{typography.eyebrow}` label.
- Don't use color photography or gradient illustrations; imagery is framed screenshots and monochrome line art.
- Don't exceed one headline-highlight moment per section — the rotated colored chip loses its charm when it becomes wallpaper.
---

# SsenbAI — Paper & Ink 디자인 핸드오프

> Claude Code 등 구현 도구에 그대로 전달하는 단일 문서. 프로토타입(`*.dc.html`)과 동일한 토큰·규칙입니다.
> 룩의 정체성: **흰 종이 위 잉크, 헤어라인 구조, 3–8px 각진 라운드, 코랄 CTA 1개, 태그 칩 색상.**

---

## 1. 폰트 (완성도의 절반 — 반드시 이대로)

### 로드 태그 (HTML `<head>`)
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+KR:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
```

### 스택 + 전역 리셋 (CSS)
```css
body {
  font-family: Inter, Pretendard, 'Noto Sans KR', -apple-system, BlinkMacSystemFont,
               'Segoe UI', Helvetica, Arial, sans-serif;
  color: #37352F;              /* 순검정(#000) 금지 — 웜 근검정 */
  background: #FFFFFF;
  -webkit-font-smoothing: antialiased;
  word-break: keep-all;        /* 한글 단어 중간 줄바꿈 방지 */
  text-rendering: optimizeLegibility;
}
a { color: #37352F; text-decoration: none; }
a:hover { color: #EB5757; }
```

- 라틴·숫자 = **Inter**, 한글 = **Pretendard**(1순위) → **Noto Sans KR**(폴백). 두 패밀리 모두 400/500/600/700만 사용.
- 시스템 고딕(Apple SD Gothic Neo 등)으로 폴백되면 자간·무게가 무너져 "볼품없어"집니다 — Pretendard 로드 확인 필수.

### 타이포 스케일 (음수 자간이 핵심)
| 토큰 | size | weight | line-height | letter-spacing | 용도 |
|---|---|---|---|---|---|
| display-1 | 56px | 700 | 1.05 | **-1.25px** | 히어로 헤드라인 |
| display-2 | 44px | 700 | 1.08 | **-0.875px** | 페이지 타이틀, CTA 밴드 |
| heading-1 | 36px | 700 | 1.15 | **-0.5px** | 섹션 헤드라인 |
| heading-2 | 28px | 700 | 1.2 | **-0.25px** | 서브 섹션, 학습 페이지 제목 |
| heading-3 | 20px | 600 | 1.3 | -0.1px | 카드 그룹 제목, 본문 소제목 |
| title | 17px | 600 | 1.4 | 0 | 카드 제목 |
| body-md | 16px | 400 | 1.55 | 0 | 기본 본문 (학습 산문은 1.7) |
| body-sm | 14px | 400 | 1.5 | 0 | UI 텍스트, 내비 링크 |
| button | 14px | 500 | 1 | 0 | 버튼 라벨 (히어로는 16px) |
| caption | 13px | 400 | 1.45 | 0 | 바이라인, 각주 |
| tag | 12px | 500 | 1.2 | 0 | 태그 칩 — **문장 대문자·자간 금지** |
| eyebrow | 12px | 600 | 1.3 | **+1px, UPPERCASE** | 섹션 라벨 (유일한 대문자) |

- 위계는 크기보다 **700 vs 400 무게 대비 + 회색 램프**로 만듭니다.
- 코드·출력: `'SF Mono', Menlo, Consolas, monospace` 13~13.5px.

---

## 2. 컬러 토큰

```css
:root {
  /* 표면 */
  --canvas: #FFFFFF;         /* 페이지·카드 기본 — 마케팅 캔버스는 항상 순백 */
  --canvas-soft: #F7F6F3;    /* 웜 크림 — 앱 표면·사이드바·콜아웃·표 헤더 (섹션 배경 금지) */
  --hairline: #E9E9E7;       /* 1px 경계·구분선 — 구조의 주역 */
  --border-input: #D3D1CB;   /* 입력 필드·세컨더리 버튼 테두리 */

  /* 잉크 */
  --ink: #37352F;            /* 제목·본문 */
  --ink-secondary: #787774;  /* 보조 카피 */
  --ink-muted: #9B9A97;      /* 바이라인·메타 */
  --ink-faint: #C4C3C0;      /* 플레이스홀더·번호 */

  /* 액션 */
  --primary: #EB5757;        /* 코랄 — 마케팅 CTA, 뷰당 1개 */
  --primary-active: #D64545;
  --ink-solid: #191919;      /* 검정 버튼 — 반복·보조 CTA */
  --app-accent: #2EAADC;     /* 앱(제품 UI) 내부 액션 전용 — 코랄과 같은 화면 금지 */
  --app-accent-active: #2795C2;

  /* 시맨틱 */
  --success: #0F7B6C;  --warning: #D9730D;  --danger: #E03E3E;
}
```

### 태그 칩 페어 (배경/글자 — 범주 색은 오직 여기)
| 이름 | bg | text | SsenbAI 용례 |
|---|---|---|---|
| gray | #EBECED | #64645F | AI필수, 기본 칩, 개수 |
| brown | #E9E5E3 | #64473A | GNN |
| orange | #FAEBDD | #D9730D | ML, 코어 단계 |
| yellow | #FBF3DB | #DFAB01 | 검수 중, 중급 |
| green | #DDEDEA | #0F7B6C | 학습 가능, 완료, 입문, 오픈소스 |
| blue | #DDEBF1 | #0B6E99 | CV, 공부 중, 필수, 산업 |
| purple | #EAE4F2 | #6940A5 | NLP/LLM, 연구, 수학 트랙 |
| pink | #F4DFEB | #AD1A72 | RL, 중요 |
| red | #FBE4E4 | #E03E3E | 심화, hot 배지(trend) |

### 하이라이트 칩 / 데이터 바 (포화 팔레트 — 장식 전용)
`#2F80ED`(blue) · `#219653`(green, 진도 바) · `#F2994A`(orange) · `#EB5757`(red) · `#9B51E0`(purple)
— 흰 글자, 헤드라인 속 한 단어 감싸기(회전 -1°~+1.5°, radius 6px), 차트 바에만. 버튼·링크 금지.

---

## 3. 형태 · 깊이 · 간격

```css
/* 라운드 — 필 금지가 브랜드 */
--r-xs: 3px;   /* 태그 칩, 칸반 카드, 앱 버튼 */
--r-sm: 4px;   /* 마케팅 버튼, 입력 필드 */
--r-md: 6px;   /* 콜아웃, 팝오버, 하이라이트 칩 */
--r-lg: 8px;   /* 카드, 스크린샷 프레임, 패널 */
--r-full: 9999px; /* 아바타·신호등 점·상태 점만 — 버튼/배지/카드 절대 금지 */

/* 그림자 — 작고 정직하게, 항상 1px 링과 함께 */
--sh-card:   rgba(15,15,15,0.06) 0 0 0 1px, rgba(15,15,15,0.06) 0 2px 4px;
--sh-raised: rgba(15,15,15,0.05) 0 0 0 1px, rgba(15,15,15,0.08) 0 3px 6px, rgba(15,15,15,0.06) 0 9px 24px;
--sh-modal:  rgba(15,15,15,0.05) 0 0 0 1px, rgba(15,15,15,0.1) 0 3px 6px, rgba(15,15,15,0.2) 0 9px 24px;

/* 간격 (4px 그리드) */
--s-xxs: 4px; --s-xs: 8px; --s-sm: 12px; --s-md: 16px; --s-lg: 24px; --s-xl: 32px; --s-xxl: 48px;
```

- 컨테이너: 1080~1200px 중앙 정렬. 학습 본문 측정폭 720px.
- 대부분의 카드는 그림자 없이 `1px var(--hairline)` 테두리만. 그림자는 진짜 떠 있는 것(스크린샷 프레임·칸반 카드·모달)에만.

---

## 4. 컴포넌트 규칙 (요약)

- **버튼**: 코랄 `--primary` 8×16(콤팩트)/12×24(히어로), radius 4px · 검정 `--ink-solid` radius 8px, 10×20 · 보더드(흰 바탕+`--border-input`) radius 4px · 앱 버튼 `--app-accent` radius 3px, 4×10~8×12. **필 버튼 없음.**
- **내비**: 흰 배경, 워드마크+로고(검정 Ss, radius 6px) 좌, 링크 14px 중앙(현재 페이지는 `--ink-muted`), 우측 로그인 텍스트 + 코랄 CTA.
- **태그 칩**: 2×6 padding, radius 3px, 12px/500, 문장체.
- **스크린샷 프레임**: mac 창 크롬 — 신호등 점(#EB5757/#F2C94C/#27AE60, 10px 원) + 타이틀 바, radius 8px, `--sh-raised`.
- **콜아웃**(왜 배우나요/한 줄 정리): `--canvas-soft` 배경 + 헤어라인, radius 6px, 라벨만 코랄 700.
- **공식 카드**: 흰 카드 + 헤어라인, 수식 중앙(KaTeX), "쉽게 말하면 —" 한 줄, 기호표 grid.
- **세그먼트 컨트롤**(시각자료 상태/기간): 크림 트랙 + 활성 = 흰 배경 + `--sh-card` + 700.
- **진도 바**: 5px 트랙 `#EBECED`, 채움 `#219653`, radius 2px, % 라벨.
- **하이라이트 헤드라인 칩**: 섹션당 1회만.
- **일러스트**: 흑백 라인 아트만, 프레임 없이 흰 캔버스 위 직접 배치 (`assets/mascot-web.png`).

## 5. Don't (한 줄씩)

필 셰이프 금지 · 캔버스 틴트 금지(크림은 컴포넌트 표면) · 코랄+앱블루 동일 화면 금지 · 태그색으로 버튼/링크 금지 · 큰 소프트 섀도 금지 · 태그 칩 대문자 금지 · 그라디언트/컬러 일러스트 금지 · 코랄은 뷰당 1개.

---

## 6. 페이지 인벤토리 (프로토타입 파일 ↔ 라우트)

| 파일 | 라우트 | 비고 |
|---|---|---|
| Home.dc.html | / | 히어로=제품 스크린샷(mac 창), CTA 밴드=마스코트+검정 버튼 |
| Curriculum.dc.html | /curriculum | 좌 5단계 흐름 맵(단계별 컨테이너) + 우 과목 상세(챕터 브리핑·진도) |
| Section.dc.html | /lessons/{id}/s/{n} | 크림 사이드바 목차 + 720px 본문, KaTeX, 프레임 상태 버튼, 코드+출력 |
| News.dc.html | /news | "Tech 뉴스" — 좌 리스트(4.5) + 우 상시 열람(5.5), 기간 세그먼트 |
| Login/Signup.dc.html | /login /signup | 420px 카드, 검정 CTA, 소셜 4종 |
| Account.dc.html | /me | 계정 관리/일일 활동(히트맵) 탭 |
| Admin.dc.html | /admin | 크림 데스크 + 검수 칸반(3px 카드) + 최근 편집 표 |
