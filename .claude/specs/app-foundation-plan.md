# Implementation Plan: App Foundation

**Version:** 1.0.0
**Last Updated:** May 26, 2026
**Companion Documents:** `docs/prd.md`, `docs/tdd.md`, `.claude/specs/app-foundation.md`

**Purpose:** This document provides a detailed, step-by-step implementation plan for building the intentionally vulnerable web application. Each phase describes exact files to create, key implementation details, and verification checkpoints.

**⚠️ IMPORTANT:** All vulnerabilities listed in this plan are **INTENTIONAL** and required for the educational purpose of this application. String concatenation must be used (not parameterized queries) for SQL operations to preserve the SQL injection vulnerability.

---

## Phase 1: Project Structure

### 1.1 Backend Directory Structure

Create the following directory and file structure:

```
backend/
├── pyproject.toml
└── app/
    ├── __init__.py           (empty)
    ├── main.py               (entry point)
    ├── core/
    │   ├── __init__.py       (empty)
    │   └── security.py       (password hashing)
    ├── db/
    │   ├── __init__.py       (empty)
    │   └── session.py        (database connection)
    ├── services/
    │   ├── __init__.py       (empty)
    │   └── auth_service.py   (business logic)
    └── api/
        ├── __init__.py       (empty)
        └── routes/
            ├── __init__.py   (empty)
            └── auth.py       (HTTP routes)
```

### 1.2 Backend `pyproject.toml`

**File:** `backend/pyproject.toml`

**Configuration:**
- **Build system:** hatchling
- **Project name:** vulnerable-web-app-backend
- **Python requirement:** >=3.9
- **Dependencies:**
  - `fastapi>=0.109.0`
  - `uvicorn>=0.27.0`
  - `python-multipart>=0.0.6`
  - `itsdangerous>=2.0.0`
- **Optional dependencies (`[project.optional-dependencies]`):**
  - `dev`: `pytest>=7.0`

### 1.3 Frontend Directory Structure

The frontend directory already exists at the project root. Verify the following structure:

```
frontend/
├── templates/
│   ├── login.html          (to create)
│   ├── signup.html         (to create)
│   └── dashboard.html      (to create)
└── static/
    ├── css/
    │   └── styles.css      (to create)
    └── images/             (already exists with logos)
```

**Existing files:** `frontend/static/images/PUCIT_Logo.png`, `frontend/static/images/blue-logo-scl2.png`, `frontend/static/images/excaliat-logo.png`

---

## Phase 2: Database Layer

### 2.1 File: `backend/app/db/session.py`

**Purpose:** SQLite database connection and schema initialization.

**Implementation details:**

- **Import:** `sqlite3` (built-in)
- **Database path:** `vulnerable_app.db` at project root (not inside `backend/`)
  - Use absolute path: `Path(__file__).parent.parent.parent.parent / "vulnerable_app.db"`
  - This ensures the database file is created at the project root regardless of execution context
- **Connection function:** `get_db()`
  - Opens SQLite connection
  - Sets `check_same_thread=False` to allow connection sharing
  - Sets `row_factory = sqlite3.Row` for dict-style access
- **Initialization function:** `init_db()`
  - Executes: `CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, email TEXT, password TEXT)`
  - Commits changes
  - Closes connection

**Key behavior:** Database file is automatically created if missing. Schema is created with `IF NOT EXISTS` to prevent errors on subsequent runs.

---

## Phase 3: Security Utilities

### 3.1 File: `backend/app/core/security.py`

**Purpose:** Password hashing utilities (intentionally weak).

**⚠️ VULNERABILITY #5:** Weak Password Storage via MD5 without salt

**Implementation details:**

- **Import:** `hashlib`
- **Function 1:** `hash_password(password: str) -> str`
  - Uses `hashlib.md5(password.encode()).hexdigest()`
  - **No salt** (intentional vulnerability)
  - Returns hexadecimal digest string
- **Function 2:** `verify_password(plain: str, hashed: str) -> bool`
  - Computes MD5 of `plain` password
  - Compares with `hashed` value
  - Returns boolean comparison result

**⚠️ Do NOT use:** bcrypt, argon2, scrypt, or any modern password hashing algorithm. MD5 without salt is required for the educational vulnerability.

---

## Phase 4: Business Logic (`auth_service.py`)

### 4.1 File: `backend/app/services/auth_service.py`

**Purpose:** Authentication business logic with intentional SQL injection vulnerability.

**⚠️ VULNERABILITY #1:** SQL Injection via string concatenation in both signup and login

### 4.2 `signup` Function

**Signature:** `signup(username: str, email: str, password: str)`

**Implementation steps:**

1. **Validate fields:** Check that `username`, `email`, and `password` are all non-empty. Return error response if any field is missing.

2. **Hash password:** Call `hash_password(password)` to compute MD5 hash.

3. **Build INSERT query via STRING CONCATENATION** (⚠️ VULNERABILITY):
   ```python
   query = "INSERT INTO users (username, email, password) VALUES ('" + username + "', '" + email + "', '" + hashed_password + "')"
   ```
   - **Do NOT use parameterized queries** (no `?` placeholders)
   - String concatenation is required to preserve the vulnerability

4. **Execute query:** Use `get_db()` to obtain connection, execute the query, commit.

5. **Handle UNIQUE constraint violation:**
   - Catch `sqlite3.IntegrityError`
   - Return HTML response with error message: "Username already exists"

6. **Success response:** Return `RedirectResponse(url="/login", status_code=302)`

### 4.3 `login` Function

**Signature:** `login(request: Request, username: str, password: str)`

**Implementation steps:**

1. **Validate fields:** Check that `username` and `password` are non-empty. Return error response if missing.

2. **Hash password:** Call `hash_password(password)` to compute MD5 hash.

3. **Build SELECT query via STRING CONCATENATION** (⚠️ VULNERABILITY):
   ```python
   query = "SELECT * FROM users WHERE username = '" + username + "' AND password = '" + hashed_password + "'"
   ```
   - **Do NOT use parameterized queries**
   - String concatenation enables SQL injection bypass (`' OR '1'='1' --`)

4. **Execute query:** Use `get_db()` to obtain connection, execute query, fetch results.

5. **Check result:**
   - If a row is found (authentication succeeded or SQL injection bypassed):
     - Extract `id`, `username`, `email` from the row
     - Set session values: `request.session['user_id'] = id`, `request.session['username'] = username`, `request.session['email'] = email`
     - Return `JSONResponse(content={"success": True, "redirect": "/welcome"})`
   - If no row found:
     - Return `JSONResponse(content={"success": False, "error": "Invalid credentials"}, status_code=401)`

**Response format rationale:** Login returns JSON (not redirect) so client-side JavaScript can handle success/failure dynamically without page reload. The `redirect` field tells the frontend where to navigate on success.

---

## Phase 5: Route Handlers (`auth.py`)

### 5.1 File: `backend/app/api/routes/auth.py`

**Purpose:** HTTP route handlers for all endpoints.

**Setup:**
- Import `APIRouter` from FastAPI
- Create router instance: `router = APIRouter()`

### 5.2 Route Definitions

#### **GET `/`**

- **Handler:** `index()`
- **Response:** `RedirectResponse(url="/signup", status_code=302)`
- **Purpose:** Redirect root URL to signup page

#### **GET `/signup`**

- **Handler:** `signup_page()`
- **Implementation:**
  - Read `frontend/templates/signup.html` from disk
  - Return `HTMLResponse(content=html_content)`
- **No authentication required**

#### **POST `/signup`**

- **Handler:** `signup_post(username: str = Form(...), email: str = Form(...), password: str = Form(...))`
- **Implementation:**
  - Call `auth_service.signup(username, email, password)`
  - Return the response from the service function (redirect or error HTML)
- **No authentication required**

#### **GET `/login`**

- **Handler:** `login_page()`
- **Implementation:**
  - Read `frontend/templates/login.html` from disk
  - Return `HTMLResponse(content=html_content)`
- **No authentication required**

#### **POST `/login`**

- **Handler:** `login_post(request: Request, username: str = Form(...), password: str = Form(...))`
- **Implementation:**
  - Call `auth_service.login(request, username, password)`
  - Return the JSON response from the service function
- **No authentication required**
- **Returns JSON** (not redirect) for client-side handling

#### **GET `/download/db`**

- **Handler:** `download_db()`
- **⚠️ VULNERABILITY #6:** Exposed Database - No authentication check
- **Implementation:**
  - Return `FileResponse(path="vulnerable_app.db", filename="vulnerable_app.db", media_type="application/octet-stream")`
  - **Do NOT check session or authentication** (intentional vulnerability)
- **No authentication required** (vulnerability)

#### **GET `/search`**

- **Handler:** `search_user(q: str = "")`
- **⚠️ VULNERABILITY #3:** Reflected XSS - Unescaped query parameter
- **Implementation:**
  - Build SQL query via STRING CONCATENATION:
    ```python
    query = "SELECT username, email FROM users WHERE username LIKE '%" + q + "%' OR email LIKE '%" + q + "%'"
    ```
  - Execute query, fetch results
  - Build HTML response: `f"<h2>Search Results for: {q}</h2><ul>" + ... + "</ul>"`
  - **Do NOT escape `q` parameter** (intentional vulnerability - enables XSS)
  - On exception, return error string with `str(e)` exposed (information leakage)
- **No authentication required**

#### **GET `/welcome`**

- **Handler:** `welcome_page(request: Request)`
- **Implementation:**
  - Check `if 'user_id' not in request.session:`
    - Return `RedirectResponse(url="/login", status_code=302)`
  - Read `frontend/templates/dashboard.html` from disk
  - Extract `username = request.session.get('username', '')`
  - **⚠️ VULNERABILITY #2:** Stored XSS via string substitution:
    ```python
    html_content = html_content.replace('{{username}}', username)
    ```
  - **Do NOT escape `username`** (intentional vulnerability)
  - Return `HTMLResponse(content=html_content)`
- **Authentication required** (session check)

#### **GET `/logout`**

- **Handler:** `logout(request: Request)`
- **Implementation:**
  - Call `request.session.clear()`
  - Return `RedirectResponse(url="/login", status_code=302)`
- **No authentication required** (can logout without being logged in)

---

## Phase 6: Application Entry Point (`main.py`)

### 6.1 File: `backend/app/main.py`

**Purpose:** FastAPI application initialization and configuration.

### 6.2 sys.path Configuration

**⚠️ CRITICAL:** At the top of `main.py`, add the `backend/` directory to `sys.path`:

```python
import sys
from pathlib import Path
backend_dir = Path(__file__).parent.parent.resolve()
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
```

**Rationale:** This ensures the `app` package resolves correctly regardless of execution context:
- Running from project root: `uv run backend/app/main.py`
- Running from `backend/`: `python app/main.py`

### 6.3 Application Configuration

**Implementation steps:**

1. **Import FastAPI:**
   ```python
   from fastapi import FastAPI
   from starlette.middleware.sessions import SessionMiddleware
   ```

2. **Initialize FastAPI app:**
   ```python
   app = FastAPI()
   ```

3. **⚠️ VULNERABILITY #4:** Add SessionMiddleware with hardcoded weak secret:
   ```python
   app.add_middleware(
       SessionMiddleware,
       secret_key="super-secret-key-12345"
   )
   ```
   - **Do NOT use environment variables or random key generation**
   - Hardcoded weak secret is required for the educational vulnerability

4. **Include auth router:**
   ```python
   from app.api.routes.auth import router as auth_router
   app.include_router(auth_router)
   ```

5. **Mount static files:**
   ```python
   from fastapi.staticfiles import StaticFiles
   app.mount("/static/css", StaticFiles(directory="frontend/static/css"), name="css")
   app.mount("/static/images", StaticFiles(directory="frontend/static/images"), name="images")
   ```

6. **Initialize database at module level:**
   ```python
   from app.db.session import init_db
   init_db()
   ```

7. **Uvicorn server startup:**
   ```python
   if __name__ == "__main__":
       import uvicorn
       import os
       port = int(os.environ.get("PORT", 3001))
       uvicorn.run(app, host="0.0.0.0", port=port)
   ```

**Configuration:**
- **Host:** `0.0.0.0` (accepts connections from any network interface)
- **Port:** `3001` (default), configurable via `PORT` environment variable

---

## Phase 7: Frontend Templates

### 7.1 Shared Header Structure

All three pages (`login.html`, `signup.html`, `dashboard.html`) share a common header:

```html
<header>
    <h1 class="app-title">Vulnerable Web App</h1>
    <div class="logos">
        <img src="/static/images/PUCIT_Logo.png" alt="PUCIT" width="54" height="54">
        <img src="/static/images/blue-logo-scl2.png" alt="Blue Logo" width="54" height="54">
        <img src="/static/images/excaliat-logo.png" alt="Excaliat" width="54" height="54">
    </div>
</header>
```

### 7.2 File: `frontend/templates/login.html`

**Layout:** Split-screen (50% / 50%)

**Left panel (decorative):**
- Deep blue gradient background: `#0d1b5e` → `#1a237e` → `#283593`
- Badge label (uppercase small text)
- Welcome heading (white, bold)
- Description paragraph
- Bullet list of features
- 2–3 semi-transparent white circles (~7% opacity) as decorative overlays

**Right panel (form):**
- White background
- Form container (max-width: 400px)
- Form title (1.7rem, bold)
- Subtitle text
- Username input field
- Password input field
- Error message area (hidden by default)
- Full-width Login button (background: `#1a237e`, white text)
- "Don't have an account? Sign up" link

**JavaScript behavior:**

```javascript
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const response = await fetch('/login', {
        method: 'POST',
        body: formData
    });
    const data = await response.json();
    if (data.success) {
        window.location.href = data.redirect;
    } else {
        document.getElementById('errorMessage').textContent = data.error;
        document.getElementById('errorMessage').style.display = 'block';
    }
});
```

**Key behavior:**
- Intercepts form submission
- Sends async fetch request
- Parses JSON response
- On success: redirects via `window.location.href`
- On failure: displays error inline (no page reload)

### 7.3 File: `frontend/templates/signup.html`

**Layout:** Identical split-screen structure to login page

**Left panel:** Same gradient and decorative elements as login

**Right panel (form):**
- Form title: "Create Account"
- Four fields:
  1. Username (text)
  2. Email (email)
  3. Password (password)
  4. Confirm Password (password)
- Password mismatch error message (red text, appears below confirm field)
- Full-width Sign Up button
- "Already have an account? Log in" link

**Form attributes:**
- `action="/signup"`
- `method="POST"`
- **Standard form submission** (no AJAX, full page navigation)

**JavaScript behavior:**

```javascript
document.getElementById('signupForm').addEventListener('submit', (e) => {
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm_password').value;
    if (password !== confirmPassword) {
        e.preventDefault();
        document.getElementById('passwordError').textContent = 'Passwords do not match';
        document.getElementById('passwordError').style.display = 'block';
    }
});
```

**Key behavior:**
- Client-side validation before submission
- Password mismatch shows inline error
- Form not submitted if mismatch detected
- No page reload on validation failure

### 7.4 File: `frontend/templates/dashboard.html`

**Layout:** Dashboard with hero banner, content area, and footer

**Hero banner:**
- Blue gradient: `#1a237e` → `#3949ab`
- Left section: "Security Vulnerability Lab" title and subtitle
- Right section:
  - "Logged in as {{username}}" (placeholder for server substitution)
  - Logout button (semi-transparent white)

**Content area (max-width: 1100px, centered):**

1. **Mission card** (white background):
   - Section title: "Our Mission"
   - Description paragraph

2. **Vulnerabilities section:**
   - Header: "VULNERABILITIES TO DISCOVER" (uppercase, small, bold)
   - 8 vulnerability cards in 2-column grid
   - Each card:
     - Colored pill tag (SQLi=yellow, XSS=red, Session=purple, Brute=orange, Crypto=green, Exposed=blue, CSRF=pink)
     - Description text
     - Hover effect (elevated shadow)

3. **Process steps section:**
   - 3 cards in a row (desktop), vertical stack (mobile)
   - Each card:
     - Circular numbered badge (1, 2, 3)
     - Title: "Find", "Exploit", "Mitigate"
     - Description text

**Key placeholder:**
- `{{username}}` is replaced by server-side string substitution in `welcome_page()` handler

---

## Phase 8: Styling (`styles.css`)

### 8.1 File: `frontend/static/css/styles.css`

**Purpose:** Complete responsive styling matching the visual design specification.

### 8.2 Global Styles

**Typography:**
```css
body {
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 0.9rem;
    color: #1e293b;
}
```

**Typography scale:**
- Main titles: `2rem, font-weight: 800`
- Section titles: `1.4rem, font-weight: 700`
- Form titles: `1.7rem, font-weight: 700`
- Card titles: `0.95rem, font-weight: 700`
- Body text: `0.9rem, font-weight: 400`
- Labels: `0.82rem, font-weight: 600`
- Buttons: `1rem, font-weight: 600`

### 8.3 Header Styles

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
    justify-content: space-between;
    align-items: center;
    padding: 0 2rem;
    z-index: 1000;
}

.logos {
    display: flex;
    gap: 1rem;
}

.logos img {
    width: 54px;
    height: 54px;
}
```

### 8.4 Login/Signup Page Styles

**Split-screen layout:**
```css
.auth-container {
    display: grid;
    grid-template-columns: 1fr 1fr;
    min-height: 100vh;
}

.auth-left {
    background: linear-gradient(135deg, #0d1b5e 0%, #1a237e 50%, #283593 100%);
    color: white;
    padding: 3rem;
    position: relative;
    overflow: hidden;
}

.auth-right {
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 2rem;
}

.auth-form {
    max-width: 400px;
    width: 100%;
}

.auth-form input {
    width: 100%;
    padding: 0.75rem;
    background: #f8f9ff;
    border: 1.5px solid #c5cae9;
    border-radius: 8px;
    margin-bottom: 1rem;
}

.auth-form input:focus {
    outline: none;
    border-color: #3949ab;
    box-shadow: 0 0 0 3px rgba(57, 73, 171, 0.12);
}

.auth-form button {
    width: 100%;
    padding: 0.75rem;
    background: #1a237e;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
}
```

**Decorative circles:**
```css
.auth-left::before,
.auth-left::after {
    content: '';
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.07);
}

.auth-left::before {
    width: 300px;
    height: 300px;
    top: -100px;
    right: -100px;
}

.auth-left::after {
    width: 200px;
    height: 200px;
    bottom: -50px;
    left: -50px;
}
```

**Error message:**
```css
.error-message {
    background: #fee2e2;
    border: 1px solid #ef4444;
    color: #991b1b;
    padding: 0.75rem;
    border-radius: 6px;
    margin-bottom: 1rem;
    display: none;
}
```

### 8.5 Dashboard Styles

**Body background:**
```css
body.dashboard {
    background: #eef1f8;
    padding-top: 70px; /* Account for fixed header */
}
```

**Hero banner:**
```css
.hero-banner {
    background: linear-gradient(90deg, #1a237e 0%, #3949ab 100%);
    color: white;
    padding: 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
```

**Content area:**
```css
.content-area {
    max-width: 1100px;
    margin: 0 auto;
    padding: 2rem;
}
```

**Vulnerability grid:**
```css
.vulnerability-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1.5rem;
    margin: 2rem 0;
}

.vulnerability-card {
    background: white;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    padding: 1.5rem;
    transition: box-shadow 0.3s;
}

.vulnerability-card:hover {
    box-shadow: 0 4px 16px rgba(26, 35, 126, 0.10);
}

.tag {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 6px;
    font-size: 0.82rem;
    font-weight: 600;
}

.tag-sqli { background: #fef3c7; color: #92400e; }
.tag-xss { background: #fee2e2; color: #991b1b; }
.tag-session { background: #e9d5ff; color: #6b21a8; }
.tag-brute { background: #fed7aa; color: #9a3412; }
.tag-crypto { background: #d1fae5; color: #065f46; }
.tag-exposed { background: #dbeafe; color: #1e40af; }
.tag-csrf { background: #fce7f3; color: #9f1239; }
```

**Process steps:**
```css
.process-steps {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.5rem;
    margin: 2rem 0;
}

.process-step {
    background: #1a237e;
    color: white;
    padding: 1.5rem;
    border-radius: 12px;
}

.process-badge {
    width: 40px;
    height: 40px;
    background: white;
    color: #1a237e;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
}
```

### 8.6 Responsive Design

```css
@media (max-width: 768px) {
    .auth-container {
        grid-template-columns: 1fr;
    }
    
    .auth-left {
        display: none; /* Hide decorative panel on mobile */
    }
    
    .vulnerability-grid {
        grid-template-columns: 1fr;
    }
    
    .process-steps {
        grid-template-columns: 1fr;
    }
    
    .logos img {
        width: 36px;
        height: 36px;
    }
}
```

---

## Phase 9: Documentation

### 9.1 File: `CLAUDE.md` (project root)

**Purpose:** Project documentation for AI assistants and developers.

**Sections to include:**

1. **Project Context**
   - Educational security lab for OWASP Top 10 vulnerabilities
   - Intentionally vulnerable - never deploy to production
   - 8 deliberate security flaws

2. **Development Commands**
   - Install dependencies: `uv sync` (from `backend/` directory)
   - Activate virtual environment: `.venv\Scripts\Activate.ps1` (Windows)
   - Run application: `uv run python app/main.py` (from `backend/` directory)
   - Access: `http://localhost:3001`

3. **Architecture Overview**
   - Backend: FastAPI + SQLite + Starlette sessions
   - Frontend: Vanilla HTML/CSS/JavaScript
   - File structure (backend/app/, frontend/templates/, frontend/static/)

4. **Vulnerability Map**
   - VULN-1: SQL Injection (`auth_service.py:signup()`, `auth_service.py:login()`)
   - VULN-2: Stored XSS (`auth.py:welcome_page()`)
   - VULN-3: Reflected XSS (`auth.py:search_user()`)
   - VULN-4: Session Hijacking (`main.py:SessionMiddleware`)
   - VULN-5: Weak Password Storage (`security.py:hash_password()`)
   - VULN-6: Exposed Database (`auth.py:download_db()`)
   - VULN-7: No Rate Limiting (global)
   - VULN-8: CSRF (global)

5. **Frontend-Backend Integration**
   - Login: AJAX (fetch) with JSON response
   - Signup: Standard form POST with redirect
   - Dashboard: Server-side template substitution
   - Static assets: `/static/css/*`, `/static/images/*`

6. **Security Education Context**
   - Educational use only
   - Never deploy to production
   - Test in isolated environments
   - Reference `docs/EXPLOITS.md` for exploitation guide

7. **Specification Hierarchy**
   - `docs/prd.md` - Product requirements
   - `docs/tdd.md` - Technical design
   - `.claude/specs/app-foundation.md` - Implementation specification
   - `.claude/specs/app-foundation-plan.md` - This implementation plan

---

## Phase 10: Testing and Validation

### 10.1 Verification Steps

After implementation, verify the following:

#### 10.1.1 Application Startup

1. Navigate to `backend/` directory
2. Run: `uv sync` (install dependencies)
3. Run: `uv run python app/main.py`
4. Verify: Server starts on `http://localhost:3001`
5. Verify: Database file `vulnerable_app.db` is created at project root
6. Verify: No errors in startup logs

#### 10.1.2 Page Loading

1. Navigate to `http://localhost:3001/`
2. Verify: Redirects to `/signup`
3. Navigate to `http://localhost:3001/signup`
4. Verify: Signup page loads with split-screen layout
5. Navigate to `http://localhost:3001/login`
6. Verify: Login page loads with split-screen layout

#### 10.1.3 Signup Flow

1. Fill signup form with:
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `password123`
   - Confirm Password: `password123`
2. Click "Sign Up"
3. Verify: Redirects to `/login`
4. Verify: User record exists in database (check with sqlite3 command)

#### 10.1.4 Password Mismatch Validation

1. Fill signup form with mismatched passwords
2. Verify: Red error message appears below confirm field
3. Verify: Form is not submitted (no page reload)

#### 10.1.5 Login Flow

1. Fill login form with valid credentials (`testuser` / `password123`)
2. Click "Login"
3. Verify: Redirects to `/welcome` (no page reload, client-side redirect)
4. Verify: Dashboard displays with username "testuser"

#### 10.1.6 Invalid Login

1. Fill login form with invalid credentials
2. Verify: Error message appears in error area (no page reload)
3. Verify: No redirect occurs

#### 10.1.7 Session Protection

1. Without logging in, navigate to `http://localhost:3001/welcome`
2. Verify: Redirects to `/login`

#### 10.1.8 Logout

1. While logged in, click "Logout" button on dashboard
2. Verify: Redirects to `/login`
3. Try to access `/welcome` again
4. Verify: Redirects to `/login` (session cleared)

#### 10.1.9 Database Download

1. Navigate to `http://localhost:3001/download/db`
2. Verify: Database file downloads without authentication
3. Open downloaded file with sqlite3 tool
4. Verify: Contains user records

#### 10.1.10 Search Functionality

1. Navigate to `http://localhost:3001/search?q=test`
2. Verify: Returns HTML response with matching users
3. Navigate to `http://localhost:3001/search?q=<img src=x onerror=alert(1)>`
4. Verify: Query parameter is reflected in response (XSS vulnerability demonstrated)

#### 10.1.11 Static Assets

1. Navigate to `http://localhost:3001/static/css/styles.css`
2. Verify: CSS file is served
3. Navigate to `http://localhost:3001/static/images/PUCIT_Logo.png`
4. Verify: Logo image is served

#### 10.1.12 SQL Injection Verification

1. Navigate to login page
2. Enter username: `admin' OR '1'='1' --`
3. Enter any password
4. Verify: Login succeeds (authentication bypassed)
5. Verify: Dashboard displays with first user's username

#### 10.1.13 Stored XSS Verification

1. Sign up with username: `<img src=x onerror=alert('XSS')>`
2. Log in with those credentials
3. Verify: Alert popup appears on dashboard
4. Verify: Malicious JavaScript executes

#### 10.1.14 Database Persistence

1. Create a user account
2. Stop the application (Ctrl+C)
3. Restart the application
4. Log in with the same credentials
5. Verify: Account still exists and login succeeds

#### 10.1.15 Database Recreation

1. Delete `vulnerable_app.db` file
2. Restart the application
3. Verify: Database file is recreated
4. Verify: Empty users table exists

### 10.2 Success Criteria

All verification steps must pass before the implementation is considered complete:

- ✅ All pages load correctly
- ✅ Signup flow works end-to-end
- ✅ Login flow works end-to-end
- ✅ Session protection enforced on `/welcome`
- ✅ Logout clears session
- ✅ All 8 vulnerabilities are exploitable
- ✅ Static assets serve correctly
- ✅ Database persists across restarts
- ✅ Database recreates if deleted

---

## Summary

This implementation plan provides a complete roadmap for building the intentionally vulnerable web application. Follow each phase sequentially:

1. **Phase 1:** Create project structure
2. **Phase 2:** Implement database layer
3. **Phase 3:** Implement security utilities
4. **Phase 4:** Implement business logic (with SQL injection)
5. **Phase 5:** Implement route handlers (with XSS and exposed DB)
6. **Phase 6:** Configure application entry point (with weak session secret)
7. **Phase 7:** Create frontend templates
8. **Phase 8:** Style with CSS
9. **Phase 9:** Document in CLAUDE.md
10. **Phase 10:** Test and validate

**⚠️ REMINDER:** All vulnerabilities are intentional and required for the educational purpose. Do not implement parameterized queries, HTML escaping, CSRF tokens, or rate limiting.

**⚠️ SECURITY WARNING:** This application is deliberately insecure. Never deploy to production. Use only in isolated educational environments.

---

**Plan End**