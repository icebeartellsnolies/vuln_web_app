# Software Specification Document
## Dark Mode Toggle — Implementation Addendum

**Version:** 1.0.0
**Last Updated:** June 28, 2026
**Companion Documents:** `docs/prd.md`, `docs/tdd.md`, `.claude/specs/app-foundation.md`

---

## 1. Scope

This document is an **additive** implementation addendum for a light/dark theme toggle on the three user-facing HTML pages of the vulnerable web app lab. It captures implementation-level behavior needed to reproduce the toggle exactly, including runtime initialization, persistence semantics, accessibility, and visual design. It intentionally **omits** the following, which are already fully documented in `.claude/specs/app-foundation.md` and `docs/prd.md` / `docs/tdd.md`:

- Product goals, value propositions, and lab educational context
- High-level system architecture and component diagrams
- Authentication flows, session handling, and route protection
- Vulnerability descriptions, attack vectors, and exploitation details (VULN-1 through VULN-8)
- Database schema definitions and HTTP endpoint inventory

This document focuses on **toggle behavior, theme persistence, flash-of-wrong-theme mitigation, accessibility, and the CSS custom-property token system** required for a faithful implementation.

---

## 2. Vulnerability Scope Statement

This addendum is **strictly additive**. The dark mode toggle is the only behavior introduced; **no existing vulnerability is patched, mitigated, or otherwise affected** by this change.

### 2.1 Vulnerabilities Intentionally In Scope of Awareness

The following lab vulnerabilities are relevant context for the toggle because they share the same code path or rendered surface. They remain exploitable after this change:

| #  | Vulnerability            | Relevance to Dark Mode Toggle                                       |
|----|--------------------------|---------------------------------------------------------------------|
| 1  | SQL Injection            | Login form still builds queries via string concatenation; toggle does not touch the auth service |
| 2  | Stored XSS               | Dashboard still substitutes `{{username}}` unescaped; toggle script is an additive `<script>` block, not a wrapper around the username |
| 3  | Reflected XSS            | `/search?q=` still reflects the parameter unescaped; toggle does not touch the search route |
| 4  | Session Hijacking        | `SessionMiddleware` secret remains `"super-secret-key-12345"`       |
| 5  | Weak Password Storage    | MD5 hashing in `app/core/security.py` is unchanged                  |
| 6  | Exposed Database         | `/download/db` route still requires no authentication               |
| 7  | No Rate Limiting         | No throttling middleware is introduced or removed                   |
| 8  | CSRF                     | No CSRF tokens or SameSite cookies are added                         |

### 2.2 Non-Goals

The following are **explicit non-goals** for this addendum:

- Do not introduce any server-side changes (no Python files are modified)
- Do not add or remove endpoints, middleware, or session keys
- Do not escape, sanitize, or otherwise alter the `{{username}}` placeholder substitution
- Do not introduce a build step, a CSS framework, or any JavaScript dependency
- Do not add a theme preference to the server-side session (preference is client-side only, stored in `localStorage`)
- Do not synchronize the theme across tabs via `storage` events (out of scope)
- Do not introduce a system-preference change listener (`prefers-color-scheme` is consulted **once** at boot, not watched)

---

## 3. Affected Files

The following repository paths are the **only** files touched by this addendum:

| Path                                       | Change kind   | Reason                                  |
|--------------------------------------------|---------------|-----------------------------------------|
| `frontend/static/css/styles.css`           | Edit          | Add CSS custom property token system, theme variants, toggle button styles |
| `frontend/templates/login.html`            | Edit          | Add early-init script in `<head>`, toggle button in header, toggle handler script |
| `frontend/templates/signup.html`           | Edit          | Add early-init script in `<head>`, toggle button in header, toggle handler script |
| `frontend/templates/dashboard.html`        | Edit          | Add early-init script in `<head>`, toggle button in header, toggle handler script |

No other file in the repository is created, edited, or deleted.

---

## 4. Runtime Behavior

### 4.1 Theme Storage

- Theme preference is stored in the browser's `localStorage` under the key `"theme"`
- Allowed values: `"light"` or `"dark"`
- Any other value (missing, `null`, empty string, unrecognized) is treated as "no saved preference"

### 4.2 Theme Resolution Order

On every page load, the effective theme is determined by the following precedence (first match wins):

1. **`localStorage["theme"]`** if it equals `"light"` or `"dark"`
2. **`prefers-color-scheme: dark`** media query result
3. **`"light"`** (default fallback)

The resolved theme is applied to the document by setting `document.documentElement.setAttribute('data-theme', resolved)` and is also mirrored to `localStorage` if it was not already set (so the resolved value is durable across reloads).

### 4.3 Flash-of-Wrong-Theme Mitigation

- The theme must be applied **before** the page renders to avoid a "flash of unstyled content" (FOUC) or "flash of wrong theme" (FOWT)
- The resolving script is placed in the document `<head>` and executes **synchronously**, before the stylesheet-driven body is painted
- The script does not depend on `DOMContentLoaded`; it runs as soon as the parser encounters it
- The script must not be deferred, async, or moved to the end of `<body>`

### 4.4 Theme Toggle Interaction

- Clicking the toggle button flips the current theme
- After the flip, the new theme is written to `localStorage["theme"]` and reflected on `document.documentElement`
- The toggle button's `aria-label` updates to reflect the **action** it will perform when clicked next (not the current state)
- The toggle button's visible icon/text updates to reflect the **current** active theme

### 4.5 Theme Toggle Accessibility

- The toggle is a `<button>` element (not a `<div>` or `<a>`)
- The button is keyboard-focusable by default
- Pressing `Enter` or `Space` while focused triggers a click
- The button has a visible focus indicator (the existing `0 0 0 3px rgba(57,73,171,0.12)` focus glow is reused in light mode; an equivalent white-tinted glow is used in dark mode)
- The button's `aria-label` is always one of:
  - `"Switch to dark mode"` (when the current theme is light)
  - `"Switch to light mode"` (when the current theme is dark)

### 4.6 Server-Side Behavior

- No server-side behavior changes
- The toggle is purely client-side: HTML, CSS, and inline JavaScript only
- The `{{username}}` placeholder in `dashboard.html` continues to be substituted by string replacement at response time, with no escaping — **VULN #2 remains intact**

---

## 5. Functional Requirements

### FR-01: Theme Token System

- All color values currently hard-coded in `styles.css` are exposed as CSS custom properties on the `:root` selector (light theme baseline)
- The same custom properties are redefined under `[data-theme="dark"]` with dark-appropriate values
- The minimum token set is:

| Token                  | Light value (ex.) | Purpose                          |
|------------------------|-------------------|----------------------------------|
| `--color-bg`           | `#ffffff`         | Page background                  |
| `--color-bg-elevated`  | `#eef1f8`         | Dashboard body, card backgrounds  |
| `--color-surface`      | `#ffffff`         | Card / form surface              |
| `--color-text`         | `#1e293b`         | Primary body text                |
| `--color-text-muted`  | `#64748b`         | Secondary text                   |
| `--color-border`       | `#e2e8f0`         | Card / header borders            |
| `--color-primary`      | `#1a237e`         | Primary buttons, headings        |
| `--color-primary-hover`| `#283593`         | Primary button hover             |
| `--color-accent`       | `#3949ab`         | Focus state, links               |
| `--color-input-bg`     | `#f8f9ff`         | Auth input background            |
| `--color-input-border` | `#c5cae9`         | Auth input border                |
| `--color-error-bg`     | `#fee2e2`         | Error message background         |
| `--color-error-text`   | `#991b1b`         | Error message text               |
| `--color-focus-ring`   | `rgba(57,73,171,0.12)` | Focus glow                  |

### FR-02: Theme Application

- The active theme is indicated by the attribute `data-theme` on the `<html>` element
- The attribute value is either `"light"` or `"dark"`
- All themed selectors in `styles.css` use the custom property tokens, not raw hex values
- No `prefers-color-scheme` media query is used for styling — the media query is consulted **only** by the boot script to seed the initial value

### FR-03: Theme Toggle Button

- A single toggle button is rendered in the fixed header of each of the three pages
- The button is positioned in the header, to the left of the logo cluster
- The button displays a single glyph (🌙 in light mode, ☀️ in dark mode) as its visible label
- The button has `type="button"` (does not submit any form)
- The button has `aria-label` reflecting the action it will perform when clicked

### FR-04: Theme Persistence

- On every page load, the boot script reads `localStorage["theme"]`
- If the value is `"light"` or `"dark"`, that value is applied
- If the value is anything else (or absent), the script falls back to `window.matchMedia('(prefers-color-scheme: dark)').matches`
- If neither resolves to dark, the default is `"light"`
- The resolved value is written to `localStorage["theme"]` (normalizing the value) before the script exits

### FR-05: No FOUC / FOWT

- The boot script is inlined in `<head>` of every template
- The script runs synchronously (no `defer`, no `async`)
- The script sets `data-theme` on `<html>` before the browser paints the body

### FR-06: Vulnerability Preservation

- The `{{username}}` placeholder in `dashboard.html` is **not** escaped, sanitized, or modified
- The boot script and toggle handler do not wrap, intercept, or alter the username injection
- Submitting a stored XSS payload as a username continues to execute the script tag in the dashboard

---

## 6. Non-Functional Requirements

### NFR-01: No New Dependencies

- No JavaScript libraries, CSS frameworks, or build tools are introduced
- Implementation uses only HTML, CSS, and vanilla JavaScript already supported by all modern browsers
- The added JavaScript has zero network requests and zero external imports

### NFR-02: Performance

- The boot script adds fewer than 30 lines of synchronous JavaScript
- The boot script does not query the network, the DOM, or `localStorage` more than once per page load
- The toggle handler completes within 16 ms on a modern laptop (single attribute write + single class re-style)

### NFR-03: Browser Support

- Targets evergreen browsers (Chrome, Edge, Firefox, Safari current versions)
- Uses `localStorage`, `matchMedia`, and `customProperties` (CSS custom properties) — all baseline supported

### NFR-04: Theme Token Coverage

- Every color that was hard-coded in `styles.css` before this change is moved behind a custom property
- No raw hex values remain in any selector that depends on the theme (decorative gradients on `auth-left` and `hero-banner` are also parameterized)

### NFR-05: Visual Continuity

- The dark theme preserves the layout, typography scale, spacing, and component geometry of the light theme
- Only color values change between themes

### NFR-06: Accessibility Continuity

- The body text contrast ratio in both themes meets WCAG AA (≥ 4.5:1 for body text, ≥ 3:1 for large text)
- The focus ring remains visible in both themes
- The toggle button is reachable via `Tab` and operable via `Enter` or `Space`

### NFR-07: Reversibility

- Removing the toggle's localStorage entry and refreshing reverts the app to system-preference default
- Removing the toggle button from a template does not break the page; the data-theme attribute simply remains at the boot-resolved value

---

## 7. Visual Design Specification

### 7.1 Toggle Button Appearance

| Property         | Light theme                              | Dark theme                                |
|------------------|------------------------------------------|-------------------------------------------|
| Background       | `rgba(26, 35, 126, 0.08)`                | `rgba(255, 255, 255, 0.10)`               |
| Border           | `1px solid rgba(26, 35, 126, 0.20)`      | `1px solid rgba(255, 255, 255, 0.25)`     |
| Text / icon      | `🌙` glyph, `--color-text`               | `☀️` glyph, near-white                    |
| Border radius    | `8px`                                    | `8px`                                     |
| Padding          | `0.4rem 0.7rem`                          | `0.4rem 0.7rem`                           |
| Hover background | `rgba(26, 35, 126, 0.14)`                | `rgba(255, 255, 255, 0.18)`               |
| Focus ring       | `0 0 0 3px var(--color-focus-ring)`      | `0 0 0 3px rgba(255,255,255,0.20)`        |

### 7.2 Dark Theme Token Defaults

| Token                  | Dark value (ex.)        |
|------------------------|-------------------------|
| `--color-bg`           | `#0f172a`               |
| `--color-bg-elevated`  | `#1e293b`               |
| `--color-surface`      | `#1e293b`               |
| `--color-text`         | `#e2e8f0`               |
| `--color-text-muted`  | `#94a3b8`               |
| `--color-border`       | `#334155`               |
| `--color-primary`      | `#818cf8`               |
| `--color-primary-hover`| `#a5b4fc`               |
| `--color-accent`       | `#a5b4fc`               |
| `--color-input-bg`     | `#1e293b`               |
| `--color-input-border` | `#475569`               |
| `--color-error-bg`     | `#3f1d1d`               |
| `--color-error-text`   | `#fecaca`               |
| `--color-focus-ring`   | `rgba(165, 180, 252, 0.25)` |

The dark hero banner keeps a deep-indigo-to-mid-indigo gradient but desaturated to remain readable against dark surfaces (e.g., `#1a237e` → `#3949ab` → `#1a237e`).

### 7.3 Header Behavior in Dark Mode

- Header background switches to `--color-bg-elevated` (`#1e293b`)
- Header bottom border switches to `--color-border` (`#334155`)
- Header `app-title` text switches to a light color (`#e2e8f0`)
- Logos remain unchanged (asset URLs and dimensions are not affected)

---

## 8. Success Paths

### SP-01: First Visit, Light System Preference

1. User visits `/login` with no prior `localStorage["theme"]`
2. Boot script queries `prefers-color-scheme` → resolves to `light`
3. Boot script sets `localStorage["theme"] = "light"` and `<html data-theme="light">`
4. Page renders in light theme with no flash
5. User clicks the toggle button
6. `<html data-theme="dark">`, `localStorage["theme"] = "dark"`, button `aria-label` becomes `"Switch to light mode"`

### SP-02: Returning Visit, Saved Dark Preference

1. User reloads the page
2. Boot script reads `localStorage["theme"]` → `"dark"`
3. `<html data-theme="dark">` is set before paint
4. Page renders in dark theme with no flash
5. Toggle button shows the `☀️` glyph and `aria-label="Switch to light mode"`

### SP-03: Cross-Page Persistence

1. User toggles to dark on `/login`
2. User navigates to `/signup` or `/welcome`
3. Boot script on the new page reads `localStorage["theme"]` → `"dark"`
4. The new page renders in dark theme with no flash

### SP-04: Keyboard Activation

1. User presses `Tab` until the toggle button is focused
2. Focus ring is visible
3. User presses `Enter` (or `Space`)
4. The toggle handler fires; theme flips; `aria-label` updates
5. Focus remains on the button

---

## 9. Edge Cases

### EC-01: localStorage Disabled / Unavailable

- If `localStorage` access throws (e.g., private mode, quota), the boot script silently falls back to the resolved theme without persisting
- The toggle still works for the current session
- No error is surfaced to the user

### EC-02: Corrupted localStorage Value

- If `localStorage["theme"]` is set to a value other than `"light"` or `"dark"`, the boot script ignores it
- The script falls back to `prefers-color-scheme`, then to `"light"`
- The script then overwrites the bad value with the resolved value (normalization)

### EC-03: prefers-color-scheme Unavailable

- If `window.matchMedia` is not a function (very old browser), the boot script treats the system as light
- The page renders in light theme

### EC-04: Toggle Button on Page with No Header

- Not applicable: all three target pages (login, signup, dashboard) have the fixed header

### EC-05: User with Stored XSS Username, Dark Mode Active

- User signs up with a username containing `<script>alert(1)</script>`
- User logs in and reaches `/welcome`
- Dashboard renders the username unescaped (VULN #2 still exploitable)
- The toggle button continues to work; the alert fires regardless of theme

### EC-06: Script Failure

- If the boot script throws (e.g., `localStorage` access blocked before any theme is set), the page falls back to the default styles (light theme, no `data-theme` attribute)
- The toggle handler is also wrapped in a `try`/`catch` so a runtime error does not break form submission

### EC-07: Multiple Toggles in DOM (Future-proofing)

- If more than one toggle button exists on a page, every toggle button on the page is kept in sync
- All toggle buttons share the same `data-theme` and `aria-label` state via a single delegated handler

---

## 10. Acceptance Criteria

### AC-01: Persistence

- [ ] First visit with light system preference renders in light theme with no flash
- [ ] First visit with dark system preference renders in dark theme with no flash
- [ ] Reloading after toggling preserves the chosen theme
- [ ] Navigating between `/login`, `/signup`, `/welcome` preserves the chosen theme

### AC-02: Toggle Behavior

- [ ] Clicking the toggle flips the visible theme
- [ ] Clicking the toggle updates `localStorage["theme"]`
- [ ] Clicking the toggle updates `<html data-theme="...">`
- [ ] Clicking the toggle updates the button's visible glyph
- [ ] Clicking the toggle updates the button's `aria-label` to the inverse action

### AC-03: Accessibility

- [ ] Toggle is reachable via `Tab`
- [ ] Toggle fires on `Enter` and `Space`
- [ ] Focus ring is visible in both themes
- [ ] `aria-label` is one of `"Switch to dark mode"` or `"Switch to light mode"` at all times

### AC-04: No FOUC / FOWT

- [ ] On a slow connection, the page is never painted in the wrong theme before being corrected
- [ ] The boot script is in `<head>` and is synchronous (no `defer` / `async`)

### AC-05: Token Coverage

- [ ] No raw hex color value remains in a theme-dependent selector of `styles.css`
- [ ] All color values come from CSS custom properties under `:root` (light) and `[data-theme="dark"]` (dark)

### AC-06: Vulnerability Preservation

- [ ] `dashboard.html` still contains the literal `{{username}}` placeholder
- [ ] The dashboard's username injection is still unescaped (VULN #2 still works)
- [ ] No server file under `backend/` is modified

---

## 11. Test Cases

| TC ID  | Scenario                                  | Precondition                                                           | Expected Result                                                                                          |
|--------|-------------------------------------------|------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| TC-01  | First visit, light system preference     | Fresh browser profile, `localStorage["theme"]` absent, OS in light mode | `/login` paints in light theme with no flash; `localStorage["theme"]` is `"light"` after load            |
| TC-02  | First visit, dark system preference       | Fresh browser profile, `localStorage["theme"]` absent, OS in dark mode  | `/login` paints in dark theme with no flash; `localStorage["theme"]` is `"dark"` after load             |
| TC-03  | Reload preserves dark theme               | `localStorage["theme"]` is `"dark"`; visit `/login`                    | Page paints in dark theme with no flash                                                                  |
| TC-04  | Toggle flips to dark                      | `localStorage["theme"]` is `"light"`; on `/login`                      | Click toggle → `<html data-theme="dark">`, `localStorage["theme"] = "dark"`, `aria-label = "Switch to light mode"` |
| TC-05  | Toggle flips to light                     | `localStorage["theme"]` is `"dark"`; on `/signup`                     | Click toggle → `<html data-theme="light">`, `localStorage["theme"] = "light"`, `aria-label = "Switch to dark mode"` |
| TC-06  | Cross-page persistence                    | Set theme to dark on `/login`, then navigate to `/signup`               | `/signup` paints in dark theme on first paint                                                            |
| TC-07  | Keyboard activation (Enter)               | Focus the toggle button via `Tab`; press `Enter`                        | Theme flips; focus remains on the button                                                                 |
| TC-08  | Keyboard activation (Space)               | Focus the toggle button via `Tab`; press `Space`                        | Theme flips                                                                                              |
| TC-09  | aria-label reflects action                | On `/welcome`, current theme is dark                                    | `aria-label` is `"Switch to light mode"`; after click, `aria-label` becomes `"Switch to dark mode"`      |
| TC-10  | Glyph matches theme                       | Theme is light                                                          | Visible glyph is `🌙`; theme is dark → visible glyph is `☀️`                                              |
| TC-11  | No raw hex in themed selectors            | Open `styles.css`                                                      | Every color used in a theme-dependent selector references a `var(--...)` token                          |
| TC-12  | VULN #2 still exploitable (preservation)  | Sign up with username `<script>alert('xss')</script>`, log in           | Dashboard renders the literal `<script>` tag inside the `Logged in as <strong>` element and the script executes |
| TC-13  | VULN #1 still exploitable (preservation)  | Submit `/login` with username `' OR '1'='1` and any password           | Server returns `{"success": true, ...}` (string-concatenated SQLi path unchanged)                        |
| TC-14  | VULN #6 still exploitable (preservation)  | Unauthenticated `GET /download/db`                                     | `vulnerable_app.db` is returned as a file download                                                       |
| TC-15  | localStorage disabled                     | Disable `localStorage` in browser; visit `/login`                       | Page still renders in light theme; clicking toggle still flips theme for the session                     |
| TC-16  | Corrupted localStorage value              | Manually set `localStorage["theme"] = "neon"`                           | On next load, theme resolves to system preference, then to light; `localStorage["theme"]` is normalized |
| TC-17  | Boot script placement                     | View source of `/login`                                                 | Boot script appears inside `<head>` and has no `defer` / `async` attribute                               |
| TC-18  | Server files untouched                    | `git diff` against the pre-change tree                                  | Only `styles.css` and the three templates under `frontend/` show changes; nothing under `backend/`        |
| TC-19  | Focus ring visible in both themes         | Tab to toggle in light theme, then in dark theme                        | Visible focus indicator in both themes                                                                   |
| TC-20  | Toggle does not submit forms              | On `/signup`, focus toggle and press `Enter`                            | No form submission occurs; only theme flips                                                              |

---

## 12. Verification Steps

The following sequence is the canonical manual verification for this addendum.

### 12.1 Start the Server

```powershell
cd "E:\vs code files\mine\github_practice\vulnerable_web_app"
uv run backend/app/main.py
```

Wait for the Uvicorn banner to print. The server binds to `http://localhost:3001` by default.

### 12.2 Manual Checks

1. **Open `/login`** in a fresh browser tab → light theme renders, toggle button shows `🌙`, `aria-label="Switch to dark mode"`.
2. **Click the toggle** → theme flips to dark, glyph becomes `☀️`, `aria-label="Switch to light mode"`, `localStorage["theme"]` is `"dark"`.
3. **Reload** → no flash, page paints in dark theme.
4. **Navigate to `/signup`** → no flash, page paints in dark theme.
5. **Tab to the toggle** → focus ring is visible.
6. **Press `Enter`** → theme flips to light, `aria-label` updates.
7. **Open DevTools → Application → Local Storage** → confirm `theme` key reflects the current value.
8. **Sign up with a `<script>alert(1)</script>` username, log in, visit `/welcome`** → alert fires (VULN #2 preserved).
9. **Open `GET /download/db`** in a new tab without logging in → `vulnerable_app.db` downloads (VULN #6 preserved).

### 12.3 URLs to Exercise

| URL                | Purpose                                                                |
|--------------------|------------------------------------------------------------------------|
| `http://localhost:3001/login`     | Login page — toggle renders, persists across reload   |
| `http://localhost:3001/signup`    | Signup page — toggle renders, persists across reload  |
| `http://localhost:3001/welcome`   | Dashboard — toggle renders, dark mode preserves XSS demo |
| `http://localhost:3001/search?q=` | Confirms reflected XSS path is unchanged                |
| `http://localhost:3001/download/db` | Confirms exposed database path is unchanged           |

### 12.4 Automated Diff Sanity Check

```powershell
git diff --stat
```

Expected output lists only the four affected files (one CSS, three templates); no file under `backend/`, no new files anywhere else.

---

## 13. Rebuild Requirements

A compatible implementation must reproduce the following behaviors:

1. `<html data-theme="...">` is set synchronously in `<head>` before first paint on all three templates
2. `localStorage["theme"]` is read with key `"theme"`, values restricted to `"light"` and `"dark"`
3. `prefers-color-scheme` is consulted only at boot, only when `localStorage` is empty
4. A single toggle `<button>` exists in the fixed header of all three templates, immediately to the left of the logo cluster
5. The button has `type="button"`, an `aria-label` reflecting the **action** it will perform, and a visible glyph reflecting the **current** theme
6. All color values in `styles.css` for theme-dependent selectors are sourced from CSS custom properties on `:root` (light) and `[data-theme="dark"]` (dark)
7. The `{{username}}` placeholder substitution in `dashboard.html` is left untouched
8. No file under `backend/` is modified
9. No new files are created
10. No new JavaScript dependencies, no new CSS files, no new HTML attributes on the root layout

---

**Document End**
