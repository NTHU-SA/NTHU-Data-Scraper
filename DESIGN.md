---
name: NTHU Data
description: A neutral, data-dense interface for finding and verifying campus JSON.
colors:
  primary: "#6E619C"
  primary-hover: "#5D4F8B"
  primary-active: "#4D4076"
  on-primary: "#FFFFFF"
  background: "#FFFFFF"
  surface: "#FFFFFF"
  surface-sunken: "#F3F3F7"
  surface-hover: "#F3F3F7"
  surface-active: "#DCDBE6"
  border: "#2D26501F"
  border-strong: "#2D26502E"
  text-primary: "#303031"
  text-secondary: "#4D4D4E"
  text-tertiary: "#6C6C6D"
  text-muted: "#8A8B8C"
  success: "#5CC184"
  footer: "#303031"
  footer-text: "#D1D1D2"
  footer-heading: "#F1F3F5"
  background-dark: "#141317"
  surface-sunken-dark: "#0B0B0E"
  surface-hover-dark: "#242329"
  surface-active-dark: "#35343B"
  border-dark: "#FFFFFF1A"
  text-primary-dark: "#F1F3F5"
  text-secondary-dark: "#D1D1D2"
  text-tertiary-dark: "#A4A4A6"
  focus-dark: "#9A8FC8"
  shape-ink: "#303031"
  shape-mist: "#ACA6C2"
  shape-pale: "#DCDBE6"
typography:
  headline:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.35
    letterSpacing: "-0.02em"
  title:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.4
  wordmark:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1.4
  caption:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  sm: "4px"
  md: "6px"
  lg: "8px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  2xl: "32px"
  3xl: "40px"
  4xl: "48px"
  5xl: "64px"
components:
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-secondary}"
    rounded: "{rounded.md}"
    height: "36px"
    padding: "0 14px"
  button-secondary-hover:
    backgroundColor: "{colors.surface-hover}"
    textColor: "{colors.text-primary}"
  button-quiet:
    backgroundColor: "transparent"
    textColor: "{colors.text-secondary}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    height: "36px"
    padding: "0 10px"
  input-search:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-primary}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    height: "36px"
    padding: "0 52px 0 38px"
  card-explorer:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-secondary}"
    rounded: "{rounded.lg}"
  nav-item-active:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    height: "36px"
---

# Design System: NTHU Data

## Overview

**Creative North Star: "Neutral Tool UI"**

NTHU Data is a quiet data workbench: visitors arrive to locate a campus JSON
file, verify its freshness, and leave through a direct or historical link. The
interface uses a restrained white ground, purple-gray tonal layers, precise
dividers, and one purple accent so the information remains the visual center.

The page is an operating surface rather than a landing page. The official
student-association identity establishes trust in the header, the task begins
in the first viewport, and the dark shared footer closes a long, scrollable
page without competing with the data.

**Key Characteristics:**

- Flat, border-defined surfaces with dense but readable rows
- One purple accent reserved for action, focus, selection, and identity
- A system-first sans-serif stack with Traditional Chinese fallbacks
- System-aware light and dark themes
- Responsive controls that keep the same behavior at desktop and mobile sizes

## Colors

The palette is deliberately restrained: neutral surfaces provide hierarchy and
one muted purple carries interactive meaning. Shape colors are reserved for
the introductory identity composition; they do not represent data categories.

### Primary

- **Campus Purple**: The primary action and identity color. Use it for
  interactive links, focus indicators, current navigation, and folder identity.
- **Campus Purple Hover**: A one-step darker interaction state for primary
  links and controls.

### Neutral

- **Paper White**: Page, card, header, and control surfaces.
- **Purple-tinted Gray**: Sunken tables, hover surfaces, and selected folder
  rows.
- **Hairline Purple-Gray**: Container and row boundaries. Prefer this to
  decorative shadows.
- **Charcoal Scale**: Primary, secondary, tertiary, and muted text roles.
- **Carbon Footer**: The full-page closing surface with high-contrast light
  text.
- **Night Scale**: Dark-mode page, control, border, and text counterparts.

**The One Accent Rule.** Purple is the only UI accent. The update indicator is
a neutral dot paired with the actual timestamp; status and quantity are not
invented around the file list.

## Typography

- **Display Font:** Native system sans-serif with Traditional Chinese fallbacks
- **Body Font:** Native system sans-serif with Traditional Chinese fallbacks
- **Label/Data Font:** Native system sans-serif; use tabular numerals for
  timestamps and counts

The product uses a compact sans-serif ramp rather than a display/body pairing.
Chinese phrases remain complete and legible, while filenames, timestamps,
versions, and counts keep the same predictable native-font hierarchy.

### Hierarchy

- **Headline** (500, 28px, 1.35): The task heading; reduce to 24px on narrow
  screens.
- **Title** (600, 18px, 1.4): Explorer and component headings.
- **Wordmark** (600, 18px, 1.3): NTHU Data and footer product name.
- **Body** (400, 15px, 1.6): Explanatory copy; supporting lines use 14px
  where density matters.
- **Label** (500, 14px, 1.4): Search labels, navigation, and action names.
- **Caption** (400, 12px, 1.5): Timestamps, version strings, counts, and
  format guidance.

**The Task Type Rule.** Increase hierarchy through weight and spacing before
increasing size. Dense tool copy stays predictable rather than promotional.

## Layout

The shared page frame is centered at 1200px. Content, header, and footer use
40px side padding above 992px, 24px through tablet widths, and 16px below
520px. Spacing follows a 4px grid.

The index uses one full-width explorer. Search and list actions share its first
toolbar row; the file table then supplies stable name, update, and version
columns. At 768px, the introductory composition becomes single-column. At
620px, table metadata stacks under filenames but remains visible. At 520px,
primary controls become full available width and footer sections become one
column.

**The One Work Surface Rule.** Nested folders live inside the same explorer.
Do not introduce sidebars or a second scrolling panel unless a new task truly
requires independent scrolling.

## Elevation & Depth

The interface is flat by default. Fine 1px borders establish page, card, row,
and footer hierarchy. Purple-gray tonal changes indicate hover and selected
states. The skip link uses the only floating shadow
(`0 4px 12px rgb(0 0 0 / 10%)`), because it temporarily overlays the page.

**The Border Before Shadow Rule.** Static groups are divided by borders, not
card shadows. Reserve elevation for temporary overlays or true focus layers.

## Shapes

Controls use precise 6px corners, while the explorer, menus, and introductory
panels use 8px corners. Tiny keyboard hints and decorative geometry use 4px or
fully rounded forms where their function calls for it.

The information-system shape language is a family of offset purple-gray
capsules. It belongs only in the introductory composition and never occupies
the working list, links, charts, or data labels.

## Components

### Buttons

- **Shape:** 6px corners with a 36px desktop target and 44px mobile target.
- **Secondary:** White surface, translucent border, neutral text, and 14px
  label weight 500.
- **Quiet actions:** Transparent at rest, neutral text, 13px labels, and an
  8px icon gap. Hover uses the neutral hover surface.
- **States:** Hover and active use the corresponding neutral surface tokens.
  Disabled actions remain visible but use the muted text color and block input.

### Search Field

- **Style:** 36px desktop and 44px touch height, 6px corners, 1px border, and
  a persistent visible label.
- **Focus:** Strengthen the border and add a 2px accent outline with 2px offset.
- **Content:** Placeholder contrast uses the tertiary text role; a 22px slash
  hint indicates the keyboard shortcut.
- **Recovery:** An active query exposes all matching ancestors, reports the
  result count, and restores the previous open state when cleared.

### Explorer and Rows

- **Container:** White surface, 8px corners, and a 1px fine border.
- **Header:** 20px vertical and 24px horizontal padding with a light title and
  actual update-time metadata.
- **Rows:** 48px minimum height, 1px separators, and aligned name, update, and
  version columns.
- **Folders:** Native disclosure behavior; the chevron rotates 45 degrees when
  open, and an active folder row uses the purple-gray selected surface.
- **Mobile:** File update and labeled version metadata stack beneath the name
  instead of disappearing.

### Navigation

Header links use the shared 36px control height, restrained neutral text, and a
2px current-item line. On narrow screens, the official banner and system name
stack, the nonessential directory link hides, and GitHub remains available.

### Footer

The footer is a full-width carbon surface with a 2fr/1fr/1fr desktop grid.
The product introduction, quick links, and project links become one column on
small screens. Footer links use pale neutral text and brighten on hover.

## Do's and Don'ts

### Do:

- **Do** lead with search and the file explorer for this product.
- **Do** keep update time, version, and history information available at every
  viewport.
- **Do** use a single purple accent for action and selection.
- **Do** use 44px touch targets for mobile links and controls.
- **Do** preserve system light/dark themes and reduced-motion behavior.

### Don't:

- **Don't** turn a data tool into a decorative landing page.
- **Don't** add shadows to static cards or repeated list rows.
- **Don't** encode file state through color alone.
- **Don't** hide necessary metadata on narrow screens.
- **Don't** replace the official student-association banner with a new wordmark.
