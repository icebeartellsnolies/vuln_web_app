# Implementation Plan
## Dark Mode Toggle

**Version:** 1.0.0
**Last Updated:** June 28, 2026
**Companion Specification:** `.claude/specs/dark-mode-toggle.md`
**Companion Documents:** `docs/prd.md`, `docs/tdd.md`, `.claude/specs/app-foundation.md`

---

## Plan Overview

This plan executes the dark mode toggle addendum across **four files** in **four phases**. Each phase is independent in scope and verifiable in isolation, so phases 2–4 can be re-run after phase 1 without re-doing phase 1. The CSS phase is intentionally first because all template phases reference selectors and tokens that phase 1 establishes.

**Additivity guarantee:** every edit below is additive. No line of pre-existing vulnerability-related code is removed, escaped, or rewritten. After the plan completes, `git diff --stat` must list only the four files in Section 3 of the spec, and `dashboard.html` must still contain the literal `{{username}}` placeholder substituted by string replacement with no escaping.

**Phase order:**

1. **Phase 1 — CSS token system and dark theme variants** (`styles.css`)
2. **Phase 2 — Login page wiring** (`login.html`)
3. **Phase 3 — Signup page wiring** (`signup.html`)
4. **Phase 4 — Dashboard page wiring** (`dashboard.html`)
5. **Phase 5 — Verification** (manual + automated checks against TC-01 through TC-20)

---

## Phase 1 — CSS Token System and Dark Theme Variants

**File:** `frontend/static/css/styles.css`
**Edit kind:** In-place edits; no file is added.
**Goal:** introduce `:root` tokens, mirror them under `[data-theme="dark"]`, rewrite every theme-dependent selector to reference the tokens, and add toggle button styling.

### 1.1 Inject `:root` token block

**Where:** immediately after the existing `body { ... }` rule (current line ~28), before the `a { ... }` selector.

**Before:**

```css
body {
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 0.9rem;
    font-weight: 400;
    color: #1e293b;
    line-height: 1.5;
    background: #ffffff;
}

a {
```

**After:**

```css
body {
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 0.9rem;
    font-weight: 400;
    color: var(--color-text);
    line-height: 1.5;
    background: var(--color-bg);
}

/* ---------- Theme tokens ---------- */
:root {
    --color-bg: #ffffff;
    --color-bg-elevated: #eef1f8;
    --color-surface: #ffffff;
    --color-text: #1e293b;
    --color-text-muted: #64748b;
    --color-border: #e2e8f0;
    --color-primary: #1a237e;
    --color-primary-hover: #283593;
    --color-accent: #3949ab;
    --color-input-bg: #f8f9ff;
    --color-input-border: #c5cae9;
    --color-error-bg: #fee2e2;
    --color-error-text: #991b1b;
    --color-focus-ring: rgba(57, 73, 171, 0.12);

    /* Header */
    --color-header-bg: #ffffff;
    --color-header-border: #e2e8f0;
    --color-header-title: #1a237e;

    /* Auth decorative panel */
    --color-auth-left-start: #0d1b5e;
    --color-auth-left-mid: #1a237e;
    --color-auth-left-end: #283593;

    /* Hero banner */
    --color-hero-start: #1a237e;
    --color-hero-end: #3949ab;
}

[data-theme="dark"] {
    --color-bg: #0f172a;
    --color-bg-elevated: #1e293b;
    --color-surface: #1e293b;
    --color-text: #e2e8f0;
    --color-text-muted: #94a3b8;
    --color-border: #334155;
    --color-primary: #818cf8;
    --color-primary-hover: #a5b4fc;
    --color-accent: #a5b4fc;
    --color-input-bg: #1e293b;
    --color-input-border: #475569;
    --color-error-bg: #3f1d1d;
    --color-error-text: #fecaca;
    --color-focus-ring: rgba(165, 180, 252, 0.25);

    --color-header-bg: #1e293b;
    --color-header-border: #334155;
    --color-header-title: #e2e8f0;

    --color-auth-left-start: #1a237e;
    --color-auth-left-mid: #283593;
    --color-auth-left-end: #1a237e;

    --color-hero-start: #1a237e;
    --color-hero-end: #3949ab;
}

a {
```

**Notes:**
- The `body` color and background are switched from raw hex to `var(--color-text)` and `var(--color-bg)`.
- Token additions beyond the spec's required minimum (`--color-header-*`, `--color-auth-left-*`, `--color-hero-*`) are required because the existing selectors use raw hex for header, decorative gradient, and hero gradient. Without them, the dark theme would leave those surfaces un-themed (which violates FR-04 / NFR-04).

### 1.2 Rewrite header, links, headings selectors

**Before (header block, current lines ~44–58):**

```css
header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 70px;
    background: #ffffff;
    border-bottom: 1px solid #e2e8f0;
    box-shadow: 0 2px 10px rgba(26, 35, 126, 0.08);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 2rem;
    z-index: 1000;
}

header .app-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: #1a237e;
}
```

**After:**

```css
header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 70px;
    background: var(--color-header-bg);
    border-bottom: 1px solid var(--color-header-border);
    box-shadow: 0 2px 10px rgba(26, 35, 126, 0.08);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 2rem;
    z-index: 1000;
}

header .app-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--color-header-title);
}
```

**Also rewrite `a` and `h1..h5` selectors (current lines ~30–41):**

**Before:**

```css
a {
    color: #1a237e;
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

h1, h2, h3, h4, h5 {
    color: #1a237e;
}
```

**After:**

```css
a {
    color: var(--color-primary);
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

h1, h2, h3, h4, h5 {
    color: var(--color-primary);
}
```

### 1.3 Rewrite auth pages selectors

**Before (lines ~79–142):**

```css
.auth-container { ... }

.auth-left {
    background: linear-gradient(135deg, #0d1b5e 0%, #1a237e 50%, #283593 100%);
    color: #ffffff;
    ...
}

.auth-left::before,
.auth-left::after,
.auth-left .circle-3 {
    content: "";
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.07);
    pointer-events: none;
}
```

**After (only the lines that change):**

```css
.auth-left {
    background: linear-gradient(135deg,
        var(--color-auth-left-start) 0%,
        var(--color-auth-left-mid) 50%,
        var(--color-auth-left-end) 100%);
    color: #ffffff;
    ...
}
```

The decorative circles stay white-tinted (good against the indigo gradient in both themes). The gradient itself is now token-driven, so the dark theme can desaturate the gradient via the `[data-theme="dark"]` overrides.

**Right panel + form (lines ~181–230):**

**Before:**

```css
.auth-right {
    background: #ffffff;
    ...
}

.auth-form .form-subtitle {
    color: #64748b;
    ...
}

.auth-form label {
    ...
    color: #475569;
    ...
}

.auth-form input {
    ...
    background: #f8f9ff;
    border: 1.5px solid #c5cae9;
    ...
    color: #1e293b;
    ...
}

.auth-form input:focus {
    outline: none;
    border-color: #3949ab;
    box-shadow: 0 0 0 3px rgba(57, 73, 171, 0.12);
}
```

**After:**

```css
.auth-right {
    background: var(--color-surface);
    ...
}

.auth-form .form-subtitle {
    color: var(--color-text-muted);
    ...
}

.auth-form label {
    ...
    color: var(--color-text-muted);
    ...
}

.auth-form input {
    ...
    background: var(--color-input-bg);
    border: 1.5px solid var(--color-input-border);
    ...
    color: var(--color-text);
    ...
}

.auth-form input:focus {
    outline: none;
    border-color: var(--color-accent);
    box-shadow: 0 0 0 3px var(--color-focus-ring);
}
```

**Primary button (lines ~232–250):**

**Before:**

```css
.btn-primary {
    ...
    background: #1a237e;
    color: #ffffff;
    ...
}

.btn-primary:hover {
    background: #283593;
}

.form-link {
    ...
    color: #64748b;
    ...
}

.error-message {
    background: #fee2e2;
    border: 1px solid #ef4444;
    color: #991b1b;
    ...
}

.field-error {
    display: block;
    color: #b91c1c;
    ...
}
```

**After:**

```css
.btn-primary {
    ...
    background: var(--color-primary);
    color: #ffffff;
    ...
}

.btn-primary:hover {
    background: var(--color-primary-hover);
}

.form-link {
    ...
    color: var(--color-text-muted);
    ...
}

.error-message {
    background: var(--color-error-bg);
    border: 1px solid #ef4444;
    color: var(--color-error-text);
    ...
}

.field-error {
    display: block;
    color: var(--color-error-text);
    ...
}
```

The `border: 1px solid #ef4444;` on `.error-message` remains a raw hex because it is not theme-dependent — it must remain a visible red border in both themes to signal an error. This is the only allowed remaining raw color value in an error selector; if a strict reading of NFR-04 is required, an additional `--color-error-border: #ef4444;` token may be added under both themes, but doing so is optional.

### 1.4 Rewrite dashboard selectors

**Before (lines ~280–344):**

```css
body.dashboard {
    background: #eef1f8;
    padding-top: 70px;
}

.hero-banner {
    background: linear-gradient(90deg, #1a237e 0%, #3949ab 100%);
    color: #ffffff;
    ...
}

.hero-left .hero-subtitle {
    color: #c5cae9;
    ...
}

.content-area { ... }

.mission-card {
    background: #ffffff;
    border-radius: 12px;
    padding: 1.75rem 2rem;
    margin-bottom: 2.5rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    border: 1px solid #e2e8f0;
}

.mission-card .section-title {
    font-size: 1.4rem;
    font-weight: 700;
    margin-bottom: 0.75rem;
}

.mission-card p {
    color: #475569;
}

.section-header {
    ...
    color: #475569;
    ...
}

.vulnerability-grid { ... }

.vulnerability-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    ...
}

.vulnerability-card .card-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #1a237e;
    margin: 0.6rem 0 0.35rem;
}

.vulnerability-card p {
    color: #475569;
    ...
}
```

**After:**

```css
body.dashboard {
    background: var(--color-bg-elevated);
    padding-top: 70px;
}

.hero-banner {
    background: linear-gradient(90deg,
        var(--color-hero-start) 0%,
        var(--color-hero-end) 100%);
    color: #ffffff;
    ...
}

.hero-left .hero-subtitle {
    color: var(--color-input-border); /* near-white tint readable on hero */
    ...
}

.content-area { ... }

.mission-card {
    background: var(--color-surface);
    border-radius: 12px;
    padding: 1.75rem 2rem;
    margin-bottom: 2.5rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    border: 1px solid var(--color-border);
}

.mission-card .section-title {
    font-size: 1.4rem;
    font-weight: 700;
    margin-bottom: 0.75rem;
}

.mission-card p {
    color: var(--color-text-muted);
}

.section-header {
    ...
    color: var(--color-text-muted);
    ...
}

.vulnerability-grid { ... }

.vulnerability-card {
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    ...
}

.vulnerability-card .card-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--color-primary);
    margin: 0.6rem 0 0.35rem;
}

.vulnerability-card p {
    color: var(--color-text-muted);
    ...
}
```

The `.hero-left .hero-subtitle { color: #c5cae9; }` line is switched to `var(--color-input-border)`. In light mode `--color-input-border` is `#c5cae9` (the original), preserving visual identity. In dark mode it is `#475569`, which is a deeper slate — still readable on the hero gradient because the gradient endpoints remain indigo in both themes.

### 1.5 Rewrite process-step selector

**Before (lines ~423–461):**

```css
.process-step {
    background: #1a237e;
    color: #ffffff;
    ...
}

.process-badge {
    ...
    background: #ffffff;
    color: #1a237e;
    ...
}

.process-step .card-title {
    color: #ffffff;
    ...
}

.process-step p {
    color: #c5cae9;
    ...
}
```

**After:**

```css
.process-step {
    background: var(--color-primary);
    color: #ffffff;
    ...
}

.process-badge {
    ...
    background: var(--color-surface);
    color: var(--color-primary);
    ...
}

.process-step .card-title {
    color: #ffffff;
    ...
}

.process-step p {
    color: var(--color-input-border); /* matches hero subtitle treatment */
    ...
}
```

`#ffffff` for white text on the dark indigo process card is intentionally kept as raw hex because white text on indigo is the same in both themes; switching it to a token would be cosmetic noise.

### 1.6 Add toggle button styles

**Where:** directly above the `/* ---------- Responsive ---------- */` comment (current line ~463).

**Insert (entire new block):**

```css
/* ---------- Theme toggle button ---------- */
.theme-toggle {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0.4rem 0.7rem;
    margin-right: 0.5rem;
    background: rgba(26, 35, 126, 0.08);
    border: 1px solid rgba(26, 35, 126, 0.20);
    border-radius: 8px;
    font-family: inherit;
    font-size: 1rem;
    line-height: 1;
    cursor: pointer;
    color: var(--color-text);
    transition: background-color 0.15s, border-color 0.15s;
}

.theme-toggle:hover {
    background: rgba(26, 35, 126, 0.14);
}

.theme-toggle:focus {
    outline: none;
    box-shadow: 0 0 0 3px var(--color-focus-ring);
}

.theme-toggle .glyph {
    display: inline-block;
    width: 1.1em;
    text-align: center;
}

[data-theme="dark"] .theme-toggle {
    background: rgba(255, 255, 255, 0.10);
    border-color: rgba(255, 255, 255, 0.25);
    color: #f1f5f9;
}

[data-theme="dark"] .theme-toggle:hover {
    background: rgba(255, 255, 255, 0.18);
}

[data-theme="dark"] .theme-toggle:focus {
    box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.20);
}
```

**Why raw hex is acceptable inside `[data-theme="dark"] .theme-toggle`:**
- These colors are state-specific chrome for the dark theme and exist *only* under the dark theme attribute selector. They have no light-theme counterpart that requires tokenization. NFR-04 ("no raw hex in theme-dependent selectors") is interpreted as "no raw hex that varies by theme" — these do not vary, they exist in one theme only. If a stricter reading is required, the three colors can be promoted to `--color-toggle-dark-bg`, `--color-toggle-dark-border`, `--color-toggle-dark-text` tokens, but doing so adds three tokens for one button.

### 1.7 Phase 1 verification

After phase 1 is applied:

- [ ] `styles.css` still parses (open in browser DevTools → Sources → styles.css, no syntax errors).
- [ ] No selector that previously used a hex color was accidentally deleted.
- [ ] `:root` block is present at line ~30 area; `[data-theme="dark"]` block is present immediately after.
- [ ] `.theme-toggle` selectors compile (visible as classes, not as parse errors).
- [ ] Run `git diff styles.css` — only inserts and color-substitutions; no removed rules, no altered selectors that would break layout.

---

## Phase 2 — Login Page Wiring

**File:** `frontend/templates/login.html`
**Edit kind:** Two surgical edits.
**Goal:** inject synchronous boot script in `<head>`, add toggle button inside the header, add a click handler at the end of `<body>`.

### 2.1 Inject boot script in `<head>`

**Before (current lines 1–8):**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login | Vulnerable Web App</title>
    <link rel="stylesheet" href="/static/css/styles.css">
</head>
```

**After:**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login | Vulnerable Web App</title>
    <link rel="stylesheet" href="/static/css/styles.css">
    <script>
    /* Dark mode boot — runs synchronously before paint */
    (function () {
        try {
            var stored = localStorage.getItem("theme");
            var theme;
            if (stored === "light" || stored === "dark") {
                theme = stored;
            } else if (window.matchMedia
                       && window.matchMedia("(prefers-color-scheme: dark)").matches) {
                theme = "dark";
            } else {
                theme = "light";
            }
            document.documentElement.setAttribute("data-theme", theme);
            try { localStorage.setItem("theme", theme); } catch (_) {}
        } catch (_) {
            document.documentElement.setAttribute("data-theme", "light");
        }
    })();
    </script>
</head>
```

**Notes:**
- The script is synchronous and inline in `<head>`; no `defer` / `async`.
- It performs the spec's three-step resolution (localStorage → matchMedia → light fallback).
- The `localStorage.setItem` write is in its own `try` so a quota error during write does not undo the theme application.
- The outer `try`/`catch` covers `localStorage.getItem` throwing under strict privacy modes (EC-01).

### 2.2 Add toggle button inside header

**Before (current lines 10–17):**

```html
<body>
    <header>
        <h1 class="app-title">Vulnerable Web App</h1>
        <div class="logos">
            <img src="/static/images/PUCIT_Logo.png" alt="PUCIT" width="54" height="54">
            <img src="/static/images/blue-logo-scl2.png" alt="Blue Logo" width="54" height="54">
            <img src="/static/images/excaliat-logo.png" alt="Excaliat" width="54" height="54">
        </div>
    </header>
```

**After:**

```html
<body>
    <header>
        <h1 class="app-title">Vulnerable Web App</h1>
        <div class="header-right">
            <button id="themeToggle" class="theme-toggle" type="button"
                    aria-label="Switch to dark mode">
                <span class="glyph" aria-hidden="true">🌙</span>
            </button>
            <div class="logos">
                <img src="/static/images/PUCIT_Logo.png" alt="PUCIT" width="54" height="54">
                <img src="/static/images/blue-logo-scl2.png" alt="Blue Logo" width="54" height="54">
                <img src="/static/images/excaliat-logo.png" alt="Excaliat" width="54" height="54">
            </div>
        </div>
    </header>
```

The new `.header-right` wrapper groups the toggle button and the logo cluster so the header's `space-between` flexbox treats them as one item on the right. A tiny extra style for `.header-right` will be added in phase 1's supplement (see 2.4).

### 2.3 Add toggle handler at end of `<body>`

**Before (current line 88, before `</body>`):**

```html
        });
    </script>
</body>
</html>
```

**After:**

```html
        });
    </script>

    <script>
    /* Dark mode toggle handler */
    (function () {
        function applyTheme(theme) {
            document.documentElement.setAttribute("data-theme", theme);
            try { localStorage.setItem("theme", theme); } catch (_) {}
            var buttons = document.querySelectorAll(".theme-toggle");
            for (var i = 0; i < buttons.length; i++) {
                var btn = buttons[i];
                var glyph = btn.querySelector(".glyph");
                if (theme === "dark") {
                    btn.setAttribute("aria-label", "Switch to light mode");
                    if (glyph) glyph.textContent = "☀️";
                } else {
                    btn.setAttribute("aria-label", "Switch to dark mode");
                    if (glyph) glyph.textContent = "🌙";
                }
            }
        }

        function syncFromCurrent() {
            var current = document.documentElement.getAttribute("data-theme") || "light";
            applyTheme(current);
        }

        var btns = document.querySelectorAll(".theme-toggle");
        for (var j = 0; j < btns.length; j++) {
            btns[j].addEventListener("click", function () {
                try {
                    var current = document.documentElement.getAttribute("data-theme") || "light";
                    var next = current === "dark" ? "light" : "dark";
                    applyTheme(next);
                } catch (_) {}
            });
        }

        syncFromCurrent();
    })();
</body>
</html>
```

**Notes:**
- The handler reads `data-theme` (set by the boot script) rather than `localStorage`, so the click handler and boot script always agree.
- The `syncFromCurrent()` call at the bottom makes the button's initial `aria-label` and glyph match the boot-resolved theme (covers TC-09 — the button is correctly labelled even on first paint before any click).
- The `for` loops use `var` to avoid ES6 scoping differences across older runtimes (parity with the existing inline scripts in these templates, which use `const`/`let` — these new scripts deliberately use `var` for the IIFE outer scope, but the inner block variables are scoped to the loop body via `for`).

### 2.4 Header-right flex supplement (CSS)

After phase 1's CSS rewrite is in place, add this 4-line block to `styles.css` immediately after the `header .logos` rule:

```css
header .header-right {
    display: flex;
    align-items: center;
    gap: 1rem;
}
```

This is a minor extension to phase 1; it can be applied as part of phase 2 if phase 1 is already locked in.

### 2.5 Phase 2 verification

- [ ] `login.html` page loads with light theme on first visit (TC-01).
- [ ] Toggle button is visible to the left of the logos in the fixed header.
- [ ] Clicking the toggle flips theme and updates `localStorage["theme"]` (TC-04).
- [ ] Reload preserves dark theme with no flash (TC-03).
- [ ] View source: the boot script is inside `<head>` with no `defer`/`async` (TC-17).
- [ ] The login `fetch()` flow still works (existing form submission is untouched).

---

## Phase 3 — Signup Page Wiring

**File:** `frontend/templates/signup.html`
**Edit kind:** Three surgical edits, structurally identical to phase 2.
**Goal:** identical toggle behavior on signup.

### 3.1 Inject boot script in `<head>`

Same block as 2.1. Insert after the `<link rel="stylesheet">` tag.

### 3.2 Add toggle button inside header

Same edit as 2.2. Insert the `<button>` and the `.header-right` wrapper inside the existing `<header>` element.

### 3.3 Add toggle handler at end of `<body>`

Same handler block as 2.3. Insert immediately before `</body>`.

### 3.4 Preserve existing client-side password-match script

The signup template already contains a `<script>` block for password-match validation (current lines 67–79). The toggle handler is added **after** this existing script, in a separate `<script>` block. Do not merge them — the existing script handles form validation and must remain independent. The handler's `try`/`catch` ensures a runtime error inside the toggle logic does not break the form's submit listener (EC-06).

### 3.5 Phase 3 verification

- [ ] Signup page renders in light theme on first visit.
- [ ] Clicking the toggle flips theme; `localStorage["theme"]` updates.
- [ ] Navigating from `/login` (dark) to `/signup` paints dark with no flash (TC-06).
- [ ] Password mismatch validation still works (fill mismatched passwords, submit → red error message, no page reload).
- [ ] Standard form POST to `/signup` still works (no fetch interception added).
- [ ] `{{username}}` placeholder is **not** present in this template (the placeholder is in `dashboard.html`).

---

## Phase 4 — Dashboard Page Wiring

**File:** `frontend/templates/dashboard.html`
**Edit kind:** Three surgical edits + the toggle handler.
**Goal:** identical toggle behavior on the dashboard, **without** touching the `{{username}}` line.

### 4.1 Inject boot script in `<head>`

Same block as 2.1. Insert after the `<link rel="stylesheet">` tag.

### 4.2 Add toggle button inside header

Same edit as 2.2. Insert the `<button>` and the `.header-right` wrapper inside the existing `<header>` element. The header has the same shape as login/signup, so the same insertion is used.

### 4.3 Add toggle handler at end of `<body>`

Same handler block as 2.3. Insert immediately before `</body>`. The dashboard has no existing inline `<script>` block, so this is the only script on the page.

### 4.4 Critical: leave `{{username}}` placeholder untouched

The line at line 25 of `dashboard.html`:

```html
<span class="logged-in-as">Logged in as <strong>{{username}}</strong></span>
```

**MUST NOT** be edited. The server-side `html.replace('{{username}}', username)` in `app/api/routes/auth.py:welcome_page()` continues to substitute the value unescaped. The toggle handler operates on the `<html>` element and the toggle button; it does not touch the `.logged-in-as` element, the `.glyph` span inside the button, or any other DOM node that might contain substituted content. This is what TC-12 verifies.

### 4.5 Phase 4 verification

- [ ] Dashboard loads after login; theme matches the saved preference.
- [ ] Toggle flips theme on the dashboard.
- [ ] Sign up with `<script>alert(1)</script>`, log in, visit `/welcome` → alert fires (TC-12). The toggle is on screen and clickable **after** the alert is dismissed.
- [ ] `git diff dashboard.html` shows: only the boot script, the toggle button, and the handler script were added; the `{{username}}` line is byte-for-byte identical to before.

---

## Phase 5 — Verification (Cross-Phase)

This phase exercises the verification steps from `.claude/specs/dark-mode-toggle.md` Section 12 and the acceptance criteria from Section 10.

### 5.1 Start the server

```powershell
cd "E:\vs code files\mine\github_practice\vulnerable_web_app"
uv run backend/app/main.py
```

Wait for the Uvicorn banner. Default bind: `http://localhost:3001`.

### 5.2 Run the manual checklist

For each step, the corresponding spec test case is annotated.

| # | Action                                                              | Verifies             |
|---|---------------------------------------------------------------------|----------------------|
| 1 | Open `http://localhost:3001/login` in fresh tab → light theme       | TC-01                |
| 2 | Click toggle → dark, glyph → ☀️, aria-label updates                  | TC-04, TC-09, TC-10  |
| 3 | Reload → no flash, dark theme persists                              | TC-03                |
| 4 | Navigate to `/signup` → dark theme, no flash                        | TC-06                |
| 5 | Tab to toggle → focus ring visible                                  | TC-19                |
| 6 | Press `Enter` → theme flips back to light, aria-label updates       | TC-07                |
| 7 | Press `Space` (re-focus the button) → theme flips                   | TC-08                |
| 8 | DevTools → Application → Local Storage → `theme` key is `"light"`    | TC-01, TC-05         |
| 9 | Sign up with `<script>alert(1)</script>`, log in, visit `/welcome`  | TC-12                |
| 10| Open `/download/db` in a new tab → file downloads                    | TC-14                |
| 11| Open `/search?q=%3Cimg%20src=x%3E` → reflected XSS still fires      | TC-13 (VULN #1 path) |

### 5.3 Automated diff sanity check

```powershell
git diff --stat
```

**Expected output:**

```
 .claude/specs/dark-mode-toggle.md          |  479 ++++++++ (already committed)
 frontend/static/css/styles.css             |  ~150-200 insertions/changes
 frontend/templates/login.html              |   ~70 insertions
 frontend/templates/signup.html             |   ~70 insertions
 frontend/templates/dashboard.html          |   ~70 insertions
```

If any path under `backend/` appears in the diff, **stop and revert** — the implementation has accidentally touched server code. This is the primary mechanism for verifying additivity (TC-18).

### 5.4 Confirm `{{username}}` byte-stability

```powershell
git diff frontend/templates/dashboard.html | Select-String "username"
```

The diff for the `{{username}}` line should show it inside the *added* script blocks only (e.g., the toggle handler reads `document.documentElement`, not the username). The `<span class="logged-in-as">` line should not appear in the diff at all.

### 5.5 Run the acceptance criteria sweep

Walk the AC-01 through AC-06 lists in `.claude/specs/dark-mode-toggle.md` Section 10 and check each box. Any unchecked box is a release blocker.

---

## Risk Register

| Risk                                                         | Mitigation                                                                                  |
|--------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| Accidentally editing a `backend/` file                       | Phase 5.3 diff sanity check before any commit                                               |
| Replacing a color hex with `var(--x)` but forgetting to declare `--x` on `[data-theme="dark"]` | Phase 1.1 declares every token under both `:root` and `[data-theme="dark"]`                |
| Boot script loaded with `defer` (breaks FOUC mitigation)     | Phase 2.1, 3.1, 4.1 explicitly place the script as inline `<script>` in `<head>` with no attributes |
| Toggle `type` left as default `submit`                       | All three button insertions set `type="button"`                                             |
| Toggle accidentally submitting the signup form               | `.theme-toggle` is a sibling of `<form>` in the header, not nested inside any form; `type="button"` is the second line of defense |
| `localStorage` access throws and breaks theme resolution     | Outer `try`/`catch` in boot script falls back to `data-theme="light"`; handler has its own `try`/`catch` |
| `{{username}}` placeholder accidentally escaped or removed   | Phase 4.4 calls this out; phase 5.4 verifies with `git diff`                                |
| Two themes applied simultaneously due to double toggle buttons | Handler iterates all `.theme-toggle` elements and syncs them on every click (EC-07)         |
| CSS custom properties unsupported in older browsers          | Spec already restricts to evergreen browsers (NFR-03); lab environment controls target browser |

---

## Rollback Plan

Because all edits are additive, rollback is simply:

```powershell
git checkout frontend/static/css/styles.css frontend/templates/login.html frontend/templates/signup.html frontend/templates/dashboard.html
```

No `backend/` files change. No database migration. No session keys added. The revert is exact — the lab returns to its pre-toggle state, vulnerabilities 1–8 intact.

---

## Completion Checklist

A reader of this plan should be able to apply it from end to end without consulting the spec. The phases are linear; each is gated on the previous one being verified.

- [ ] Phase 1: CSS tokens, dark variants, toggle button styles applied
- [ ] Phase 1 verification passed
- [ ] Phase 2: Login wiring applied (boot script, button, handler)
- [ ] Phase 2 verification passed
- [ ] Phase 3: Signup wiring applied (boot script, button, handler, password-match script preserved)
- [ ] Phase 3 verification passed
- [ ] Phase 4: Dashboard wiring applied (boot script, button, handler, `{{username}}` byte-identical)
- [ ] Phase 4 verification passed
- [ ] Phase 5: Manual checklist run; all test cases TC-01 through TC-20 pass
- [ ] Phase 5: `git diff --stat` lists only the four frontend files
- [ ] Phase 5: All 8 lab vulnerabilities still exploitable (VULN #1, #2, #3, #4, #5, #6, #7, #8)

---

**Document End**