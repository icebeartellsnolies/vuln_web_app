# Software Specification Document
## Implementation Addendum

**Version:** 1.0.0
**Last Updated:** May 26, 2026
**Companion Documents:** `docs/prd.md`, `docs/tdd.md`

---

## 1. Scope

This document is an **implementation addendum** that captures implementation-level behavior needed to reproduce the application exactly. It intentionally **omits** the following, which are already fully documented in `docs/prd.md` and `docs/tdd.md`:

- Product goals, value propositions, and educational context
- High-level system architecture and component diagrams
- Technology stack details (FastAPI, Uvicorn, SQLite, Starlette versions)
- Vulnerability descriptions, attack vectors, and exploitation details (VULN-1 through VULN-8)
- Database schema definitions (table structures, column types)
- Endpoint inventory (HTTP method/path/handler tables)
- Risk assessment, success metrics, and roadmap

This document focuses on **runtime behavior, user flows, validation rules, visual design specifications, and acceptance criteria** required for a faithful implementation.

---

## 2. Runtime Behavior

### 2.1 Automatic Database Initialization

On application startup, the database layer automatically:

- Creates the SQLite database file at the project root if it does not exist
- Executes `CREATE TABLE IF NOT EXISTS` for required tables
- Commits schema changes before serving the first request
- Does not require manual migration steps

### 2.2 Missing Database File Recovery

If the SQLite database file is deleted while the application is stopped:

- On next startup, the database file is recreated automatically
- The schema is reinitialized
- All previously stored user data is lost (no backup mechanism)

### 2.3 Data Persistence

- Data written to the database persists across application restarts
- Database file location: project root (e.g., `vulnerable_app.db`)
- No in-memory caching of user records; all reads query the database directly
- Session data is stored in signed cookies and survives application restarts (cookies remain valid until expiry or logout)

### 2.4 Static Asset Availability

- CSS files, images, and other static assets are served via the `/static/*` URL path
- Static files are available immediately after application boot
- No preprocessing or bundling step required

### 2.5 Template Loading

- HTML templates are loaded from disk at request time
- No template caching; edits to template files are visible immediately without restart
- Template files located in `frontend/templates/`

### 2.6 Dashboard Content Modification

- The dashboard template contains a placeholder token: `{{username}}`
- Before sending the response, the server performs string substitution: `html.replace('{{username}}', username)`
- The substituted value comes directly from the session (which was set during login)
- No HTML escaping is applied to the substituted value

### 2.7 Authentication State Determination

- Authentication state is determined solely by the presence of `user_id` in the session
- No token validation, expiry check, or database lookup is performed beyond session existence
- Any session containing `user_id` grants access to protected routes

---

## 3. User Flows

### 3.1 Registration Flow

**Step-by-step sequence:**

1. User navigates to `/signup`
2. Server responds with the signup HTML template
3. User fills in four fields: username, email, password, confirm password
4. Client-side JavaScript validates that password matches confirm password
5. If passwords do not match, a red error message appears below the confirm password field (no page reload)
6. User submits the form (standard HTTP POST, not AJAX)
7. Server receives form data via FastAPI `Form()` parameters
8. Server hashes the password using MD5
9. Server executes an INSERT query (built via string concatenation)
10. If username already exists, server returns an HTML response with an error message
11. If insertion succeeds, server responds with an HTTP redirect (302) to `/login`
12. Browser follows redirect to `/login`

### 3.2 Login Flow

**Step-by-step sequence:**

1. User navigates to `/login`
2. Server responds with the login HTML template
3. User fills in two fields: username and password
4. User clicks the Login button
5. Client-side JavaScript intercepts the form submission
6. JavaScript sends an asynchronous `fetch()` request to `/login` with form data
7. Server receives form data, hashes the input password with MD5
8. Server executes a SELECT query (built via string concatenation)
9. Server returns a JSON response: `{"success": true/false, ...}`
10. On success: client-side JavaScript stores `user_id`, `username`, `email` in the session
11. Client-side JavaScript redirects the browser to `/welcome`
12. On failure: client-side JavaScript displays an error message in the error message area

### 3.3 Dashboard Access Flow

**Step-by-step sequence:**

1. User navigates to `/welcome`
2. Server checks session for `user_id`
3. If `user_id` is absent: server responds with HTTP redirect (302) to `/login`
4. If `user_id` is present: server loads the dashboard HTML template from disk
5. Server reads `username` from session
6. Server performs string substitution: replaces `{{username}}` with session username
7. Server responds with the modified HTML
8. Browser renders the dashboard with the injected username

### 3.4 Logout Flow

**Step-by-step sequence:**

1. User clicks the Logout button on the dashboard
2. Browser navigates to `/logout`
3. Server clears all session data
4. Server responds with HTTP redirect (302) to `/login`
5. Browser follows redirect to `/login`
6. Subsequent access to `/welcome` redirects back to `/login` (session is empty)

---

## 4. Functional Requirements

### FR-01: Session Management

- The application uses Starlette's `SessionMiddleware` for session handling
- Sessions are stored as signed cookies
- Session payload includes: `user_id`, `username`, `email`
- Session is created upon successful login
- Session is destroyed upon logout

### FR-02: Dynamic User Context

- The dashboard displays the logged-in user's username
- Username is injected into the template via string substitution at response time
- No client-side fetching of user data; all context is server-rendered

### FR-03: Route Protection

- The `/welcome` route requires an authenticated session
- Protection is enforced by checking for `user_id` key in session
- Unauthenticated requests receive a redirect response to `/login`
- No other routes require authentication

### FR-04: Error Handling

- Registration with duplicate username returns an HTML error page with a message
- Login with invalid credentials returns a JSON response with `success: false`
- Missing or empty form fields are rejected by the server
- Database errors propagate as 500 responses

### FR-05: Search Processing

- The `/search` endpoint accepts a `q` query parameter
- Search is performed against the users table (matching username or email)
- Results are returned as an HTML list (not JSON)
- The query parameter is reflected in the response without escaping

### FR-06: Persistence

- User records persist in the SQLite database file
- Passwords are stored as MD5 hashes
- Database file survives application restarts
- No automatic backup or rotation

---

## 5. Complete Visual Design Specification

### 5.1 Global Design System

#### Typography

| Element | Font Stack |
|---------|------------|
| All text | `"Segoe UI", system-ui, -apple-system, sans-serif` |

#### Typography Scale

| Element | Size | Weight |
|---------|------|--------|
| Main page titles | 2rem | 800 |
| Section titles | 1.4rem | 700 |
| Form titles | 1.7rem | 700 |
| Card titles | 0.95rem | 700 |
| Body text | 0.9rem | 400 |
| Labels | 0.82rem | 600 |
| Buttons | 1rem | 600 |

#### Primary Colors

| Color Name | Hex Value | Usage |
|------------|-----------|-------|
| Deep Indigo | `#1a237e` | Primary buttons, hero gradient start, process step backgrounds |
| Indigo | `#3949ab` | Focus states, hero gradient end, accent elements |
| Dark Indigo | `#283593` | Gradient end (auth pages), hover states |
| Slate Dark | `#0f172a` | Dark text on light backgrounds |
| Lavender Mist | `#eef1f8` | Dashboard body background |
| White | `#ffffff` | Card backgrounds, form panels |

#### Text Colors

| Color Name | Hex Value | Usage |
|------------|-----------|-------|
| Slate 800 | `#1e293b` | Primary body text |
| Slate 600 | `#475569` | Secondary text |
| Slate 500 | `#64748b` | Muted text, helper text |
| Lavender Light | `#c5cae9` | Input borders, decorative text |
| Deep Indigo | `#1a237e` | Headings, links |

#### Border Radius

| Element | Radius |
|---------|--------|
| Input fields | 8px |
| Buttons | 8px |
| Cards | 10–12px |
| Status tags/pills | 6px |

#### Shadows

| Element | Shadow Definition |
|---------|-------------------|
| Header | `0 2px 10px rgba(26, 35, 126, 0.08)` |
| Card hover | `0 4px 16px rgba(26, 35, 126, 0.10)` |
| Focus glow | `0 0 0 3px rgba(57, 73, 171, 0.12)` |

### 5.2 Shared Header (All Pages)

- **Position:** Fixed at top of viewport
- **Height:** 70px
- **Background:** White (`#ffffff`)
- **Border:** 1px solid bottom border (light gray)
- **Shadow:** Subtle drop shadow (`0 2px 10px rgba(26,35,126,0.08)`)
- **Layout:** Flexbox with space-between
- **Left side:** Application title text (e.g., "Vulnerable Web App" or similar)
- **Right side:** Three organizational logos, each 54×54px
  - PUCIT logo
  - Blue logo (blue-logo-scl2.png)
  - Excaliat logo
- **Z-index:** Above page content

### 5.3 Login Page

#### Layout

- **Structure:** Two-column split-screen (50% / 50%)
- **Desktop:** Side-by-side panels
- **Mobile:** Stacked vertically (decorative panel hidden or collapsed)

#### Left Panel (Decorative)

- **Background:** Deep blue gradient from `#0d1b5e` → `#1a237e` → `#283593` (top-left to bottom-right)
- **Content:**
  - Badge label (small uppercase text)
  - Welcome heading (large, white)
  - Description paragraph (light text)
  - Bullet list of features or highlights
- **Decorative overlays:** 2–3 semi-transparent white circles (~7% opacity) positioned absolutely for visual depth

#### Right Panel (Form)

- **Background:** White (`#ffffff`)
- **Form container:** Maximum width 400px, centered vertically and horizontally
- **Form contents:**
  1. Form title (1.7rem, bold)
  2. Subtitle / instruction text (muted color)
  3. Username input field
  4. Password input field
  5. Error message area (initially hidden)
  6. Full-width Login button
  7. "Don't have an account? Sign up" link

#### Input Styling

- **Background:** `#f8f9ff` (very light lavender)
- **Border:** 1.5px solid `#c5cae9`
- **Border radius:** 8px
- **Padding:** Adequate vertical and horizontal spacing
- **Focus state:** Border color changes to `#3949ab` with blue glow (`0 0 0 3px rgba(57,73,171,0.12)`)
- **Placeholder text:** Muted color

#### Button Styling

- **Background:** `#1a237e` (deep indigo)
- **Text color:** White
- **Width:** 100% of form container
- **Border radius:** 8px
- **Hover state:** Slightly darker shade

#### Error Message Area

- **Background:** Light red (e.g., `#fee2e2`)
- **Border:** 1px solid red
- **Text color:** Dark red
- **Padding:** Small internal padding
- **Border radius:** 6px
- **Visibility:** Hidden by default; shown when login fails

### 5.4 Signup Page

#### Layout

- **Structure:** Identical to login page (50/50 split-screen)
- **Same gradient** on left panel (`#0d1b5e` → `#1a237e` → `#283593`)
- **Same decorative circles** (semi-transparent white, ~7% opacity)
- **Right panel:** White form panel (max 400px)

#### Form Contents

1. Form title (1.7rem, bold)
2. Subtitle text
3. Username input field
4. Email input field
5. Password input field
6. Confirm password input field
7. Password mismatch error message (appears below confirm field, red text)
8. Full-width Sign Up button
9. "Already have an account? Log in" link

#### Password Mismatch Validation

- Client-side JavaScript checks if password === confirm password on form submission
- If mismatch: red error text appears below the confirm password field
- **No page reload** occurs; the form remains visible

#### Input Styling

- Identical to login page inputs (`#f8f9ff` background, `#c5cae9` border, focus glow)

### 5.5 Dashboard Page

#### Body Background

- **Color:** `#eef1f8` (lavender mist)

#### Hero Banner

- **Position:** Directly below the fixed header (with top padding to account for header)
- **Background:** Linear gradient from `#1a237e` (left) to `#3949ab` (right)
- **Height:** ~150–180px
- **Layout:** Flexbox with space-between
- **Left section:**
  - Welcome title (2rem, bold, white)
  - Subtitle text (smaller, white or light)
- **Right section:**
  - Logged-in username (white text, bold)
  - Logout button (semi-transparent white background, white border, white text)

#### Content Area

- **Max width:** 1100px
- **Centered horizontally**
- **Padding:** Adequate top/bottom spacing

#### Mission Card

- **Background:** White
- **Border radius:** 10–12px
- **Shadow:** Subtle drop shadow
- **Padding:** Internal padding
- **Contents:**
  - Section title (1.4rem, bold)
  - Description paragraph

#### Vulnerabilities Section

- **Header:** Uppercase, small, bold text (e.g., "VULNERABILITIES TO DISCOVER")
- **Layout:** Two-column grid (desktop), single column (mobile)
- **Vulnerability cards (8 total):**
  - **Background:** White
  - **Border radius:** 10–12px
  - **Border:** 1px solid light gray
  - **Hover effect:** Elevated shadow (`0 4px 16px rgba(26,35,126,0.10)`)
  - **Contents:**
    - Colored pill tag (category label)
    - Description text

#### Vulnerability Tag Colors

| Category | Color |
|----------|-------|
| SQLi | Yellow |
| XSS | Red |
| Session | Purple |
| Brute | Orange |
| Crypto | Green |
| Exposed | Blue |
| CSRF | Pink |

#### Process Steps Section

- **Layout:** Three cards in a row (desktop), stacked vertically (mobile)
- **Card background:** `#1a237e` (deep indigo)
- **Card text:** White
- **Card contents:**
  - Circular numbered badge (white circle with dark text, top-left or top-center)
  - Step title (e.g., "Find", "Exploit", "Mitigate")
  - Brief description

### 5.6 Responsive Behavior

#### Desktop (≥768px)

- Login/Signup: Side-by-side split-screen
- Dashboard: Two-column vulnerability grid, horizontal process steps
- Header logos at full size (54×54px)

#### Mobile (<768px)

- Login/Signup: Stacked vertically (decorative panel may be hidden)
- Dashboard: Single-column vulnerability grid, vertical process steps
- Header logos shrink (e.g., 36×36px or smaller)
- Header height may reduce

---

## 6. Form Specifications

### 6.1 Registration Form

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| Username | Text | Yes | Non-empty |
| Email | Email | Yes | Non-empty |
| Password | Password | Yes | Non-empty |
| Confirm Password | Password | Yes | Must match password (client-side) |

**Submission behavior:**

- Client-side JavaScript validates password match before submission
- If mismatch: error message displayed, form not submitted
- If match: standard HTTP POST to `/signup`
- On success: HTTP 302 redirect to `/login`

### 6.2 Login Form

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| Username | Text | Yes | Non-empty |
| Password | Password | Yes | Non-empty |

**Submission behavior:**

- Form submission intercepted by client-side JavaScript
- Asynchronous `fetch()` request to `/login` with form data
- Server returns JSON: `{"success": true/false, ...}`
- On success: session populated, redirect to `/welcome`
- On failure: error message displayed in error area (no page reload)

---

## 7. Validation Rules

### 7.1 Registration Validation

| Field | Rule |
|-------|------|
| Username | Required (non-empty) |
| Email | Required (non-empty) |
| Password | Required (non-empty) |
| Confirm Password | Must match password (client-side check) |
| Username uniqueness | Enforced at database level (UNIQUE constraint) |

### 7.2 Login Validation

| Field | Rule |
|-------|------|
| Username | Required (non-empty) |
| Password | Required (non-empty) |

### 7.3 Search Validation

| Parameter | Rule |
|-----------|------|
| Query (`q`) | Required (non-empty) |

---

## 8. Session State Model

### 8.1 Stored Values

| Key | Type | Description |
|-----|------|-------------|
| `user_id` | Integer | User's database ID |
| `username` | String | User's username |
| `email` | String | User's email address |

### 8.2 Session Lifecycle

| Phase | Behavior |
|-------|----------|
| Creation | After successful login (via client-side fetch response handling) |
| Usage | Read during `/welcome` route access for authentication check and username injection |
| Destruction | On `/logout` request (session cleared entirely) |

---

## 9. Data Lifecycle Rules

### 9.1 User Creation

- Users are created via the `/signup` endpoint
- Required fields: username, email, password
- Password is hashed (MD5) before storage
- Username uniqueness is enforced at the database level

### 9.2 User Modification

- **No modification workflow exists**
- Users cannot change their username, email, or password after registration
- No profile edit endpoint is provided

### 9.3 User Deletion

- **No deletion workflow exists**
- Users cannot delete their own accounts
- No admin endpoint for user deletion is provided

### 9.4 User Recovery

- **No password recovery workflow exists**
- No "forgot password" endpoint is provided
- No email verification or account activation flow

---

## 10. Success Paths

### SP-01: Successful Registration

1. User submits signup form with valid, unique username and matching passwords
2. Server creates user record in database
3. Server returns HTTP 302 redirect to `/login`
4. Browser displays login page

### SP-02: Successful Login

1. User submits login form with valid credentials
2. Server verifies credentials
3. Server returns JSON response with `success: true`
4. Client-side JavaScript stores session data
5. Browser redirects to `/welcome`
6. Dashboard displays with injected username

### SP-03: Dashboard Access

1. Authenticated user navigates to `/welcome`
2. Server detects `user_id` in session
3. Server loads dashboard template
4. Server substitutes `{{username}}` with session username
5. Server returns modified HTML
6. Browser renders dashboard

### SP-04: Successful Logout

1. Authenticated user clicks Logout button
2. Browser navigates to `/logout`
3. Server clears session data
4. Server returns HTTP 302 redirect to `/login`
5. Browser displays login page

---

## 11. Alternate Paths

### AP-01: Duplicate Username Registration

1. User submits signup form with an existing username
2. Server attempts INSERT, database rejects due to UNIQUE constraint
3. Server returns HTML response with error message
4. Browser displays error; user remains on signup page (or page reloads with error)

### AP-02: Invalid Credentials Login

1. User submits login form with incorrect username or password
2. Server query returns no matching user
3. Server returns JSON response with `success: false`
4. Client-side JavaScript displays error message in error area
5. User remains on login page

### AP-03: Unauthorized Dashboard Access

1. Unauthenticated user navigates to `/welcome`
2. Server checks session; `user_id` is absent
3. Server returns HTTP 302 redirect to `/login`
4. Browser displays login page

### AP-04: Empty Search Query

1. User navigates to `/search` without `q` parameter (or with empty `q`)
2. Server returns HTML response indicating no search query or empty results
3. No user records are returned

---

## 12. Edge Cases

### EC-01: Existing Username on Registration

- Database UNIQUE constraint prevents duplicate usernames
- Server returns error response (HTML or appropriate status)

### EC-02: Empty Registration Data

- Empty username, email, or password fields are rejected by server
- No user record is created

### EC-03: Empty Login Data

- Empty username or password fields are rejected by server
- No session is created

### EC-04: Missing Session

- Accessing `/welcome` without a session redirects to `/login`
- No dashboard content is leaked

### EC-05: Corrupted Session

- Sessions are signed; a tampered session cookie is rejected
- User is treated as unauthenticated; redirect to `/login`

### EC-06: Missing Template

- If a template file is missing, the server returns a 500 error
- Application does not have fallback template handling

### EC-07: Missing Database File

- If `vulnerable_app.db` is deleted, application recreates it on next startup
- All existing user data is lost

### EC-08: Application Restart

- User data persists in database file
- Active sessions remain valid (cookies not invalidated by restart)
- Server continues serving from last known state

---

## 13. Business Rules

| Rule ID | Rule Description |
|---------|------------------|
| BR-01 | Authentication state depends solely on session presence; no additional token validation |
| BR-02 | Dashboard content requires runtime string substitution of username placeholder |
| BR-03 | User records are immutable after creation (no edit/delete endpoints) |
| BR-04 | Login endpoint returns JSON response; signup endpoint returns HTML/redirect |
| BR-05 | Template file edits are visible immediately without application restart |
| BR-06 | Database UNIQUE constraint on username is the primary uniqueness enforcement mechanism |

---

## 14. Rebuild Requirements

A compatible implementation must reproduce the following behaviors:

1. **Automatic database initialization** on application startup (schema creation)
2. **Template loading from disk** at request time with no caching
3. **Static asset serving** via `/static/*` path
4. **Session-based authentication** using signed cookies
5. **Route protection** for `/welcome` (redirect if not authenticated)
6. **MD5 password hashing** (no salt)
7. **String concatenation in SQL queries** (intentional vulnerability)
8. **String substitution for username** in dashboard template (`{{username}}` → session value)
9. **Client-side fetch for login** (AJAX submission, JSON response handling)
10. **Standard form POST for signup** (full page navigation, redirect response)
11. **Client-side password match validation** on signup form
12. **Unauthenticated `/download/db` endpoint** serving the SQLite file
13. **Unescaped query parameter reflection** in `/search` response
14. **Visual design system** matching all specifications in Section 5

---

## 15. Acceptance Criteria

### AC-01: Registration

- [ ] User can submit signup form with username, email, password, confirm password
- [ ] Password mismatch shows error without page reload
- [ ] Unique username creates account and redirects to `/login`
- [ ] Duplicate username returns error

### AC-02: Login

- [ ] User can submit login form with username and password
- [ ] Valid credentials establish session and redirect to `/welcome`
- [ ] Invalid credentials show error message without page reload
- [ ] Session contains `user_id`, `username`, `email`

### AC-03: Dashboard Access

- [ ] Authenticated user can access `/welcome`
- [ ] Dashboard displays the logged-in user's username
- [ ] Dashboard lists 8 vulnerabilities with colored category tags
- [ ] Dashboard shows mission statement and process steps

### AC-04: Logout

- [ ] Logout button is visible on dashboard
- [ ] Clicking logout clears session
- [ ] After logout, `/welcome` redirects to `/login`

### AC-05: Search

- [ ] `/search?q=query` returns matching users as HTML
- [ ] Empty query is handled gracefully
- [ ] Query parameter is reflected in response

### AC-06: Persistence

- [ ] User accounts survive application restart
- [ ] Database file is recreated if deleted
- [ ] Sessions remain valid across restarts

---

## 16. Test Cases

| TC ID | Scenario | Steps | Expected Result |
|-------|----------|-------|-----------------|
| TC-01 | New user registration | Navigate to `/signup`, fill form with valid unique data, submit | Redirect to `/login`, user record exists in database |
| TC-02 | Duplicate username registration | Register with existing username | Error message displayed, no new record created |
| TC-03 | Password mismatch on signup | Enter different password and confirm password | Red error message below confirm field, form not submitted |
| TC-04 | Valid login | Enter correct username and password | Session created, redirect to `/welcome` |
| TC-05 | Invalid login | Enter incorrect username or password | Error message in error area, no redirect |
| TC-06 | Dashboard with valid session | Login, then navigate to `/welcome` | Dashboard displays with injected username |
| TC-07 | Dashboard without session | Navigate to `/welcome` without logging in | Redirect to `/login` |
| TC-08 | Logout | Click logout button on dashboard | Session cleared, redirect to `/login` |
| TC-09 | Protected route after logout | Logout, then navigate to `/welcome` | Redirect to `/login` |
| TC-10 | Search with query | Navigate to `/search?q=test` | HTML response with matching users (or reflected content) |
| TC-11 | Search without query | Navigate to `/search` without `q` parameter | HTML response indicating empty/missing query |
| TC-12 | Database download | Navigate to `/download/db` without authentication | SQLite file downloads |
| TC-13 | Static assets | Navigate to `/static/css/styles.css` | CSS file served |
| TC-14 | Template hot reload | Edit template file, refresh page | Updated content visible without restart |
| TC-15 | Database recreation | Delete database file, restart application | Database recreated with empty users table |

---

## 17. Documentation Gaps

The following discrepancies exist between the PRD/TDD documentation and the actual implementation requirements:

1. **Login submission mechanism:** The PRD describes standard form submission, but the actual implementation uses client-side `fetch()` (AJAX) for login while signup uses standard form POST. The response formats also differ (JSON for login, redirect for signup).

2. **Session creation location:** The TDD suggests server-side session creation in the login handler, but the actual flow stores session data client-side after receiving a JSON response from the server.

3. **Template placeholder mechanism:** The documentation describes `{{username}}` substitution but does not specify that this is done via `str.replace()` on the template HTML, with no HTML escaping applied.

4. **Database file location:** The TDD states the database is at `vulnerable_app.db` in the project root, but the PRD does not explicitly confirm this location or the auto-recreation behavior on missing file.

---

**Document End**