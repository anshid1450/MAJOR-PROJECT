import html
from fastapi import APIRouter, Request, Response, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

testbed_router = APIRouter(prefix="/api/testbed", tags=["Testbed"])

# In-memory rate limiting counter for secure endpoint testbed
_SECURE_LOGIN_ATTEMPTS = 0

@testbed_router.get("/vulnerable", response_class=HTMLResponse)
async def vulnerable_endpoint(
    request: Request,
    id: str = "1",
    search: str = "",
    file: str = "index.html",
    redirect: str = ""
):
    """
    Deliberately vulnerable testbed endpoint for safely validating CyberSentinel AI.
    Features controlled indicators for SQLi, XSS, Path Traversal, Open Redirect, and CSRF.
    """
    # 1. SQL Injection simulation
    if "'" in id or '"' in id:
        return HTMLResponse(
            content=(
                "<html><body><h1>Internal Server Error</h1>"
                "<p>sqlite3.OperationalError: near \"'\": syntax error</p>"
                "<pre>Database query failed: SELECT * FROM items WHERE id = '" + id + "'</pre></body></html>"
            ),
            status_code=500
        )

    # 2. Path Traversal simulation
    if ".." in file or "....//" in file:
        return HTMLResponse(
            content=(
                "<html><body><h1>File Read Error</h1>"
                "<p>[Errno 2] No such file or directory: '" + file + "'</p></body></html>"
            ),
            status_code=500
        )

    # 3. Open Redirect simulation
    if redirect:
        return RedirectResponse(url=redirect, status_code=302)

    # 4. Reflected XSS & unencoded output + state-changing form without CSRF token
    xss_reflection = f"<div class='search-results'>Results for search query: {search}</div>" if search else ""

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head><title>CyberSentinel Vulnerable Testbed</title></head>
    <body>
        <h1>Authorized Vulnerable Testbed Application</h1>
        <p>Current Item ID: {html.escape(id)}</p>
        {xss_reflection}
        
        <h2>User Feedback Form (Vulnerable to CSRF)</h2>
        <form action="/api/testbed/vulnerable/feedback" method="POST">
            <input type="text" name="comment" placeholder="Enter feedback" />
            <input type="submit" value="Submit Feedback" />
        </form>
    </body>
    </html>
    """
    response = HTMLResponse(content=html_content, status_code=200)
    # Intentionally missing all security headers (HSTS, CSP, X-Frame-Options, X-Content-Type-Options)
    response.headers["Server"] = "Apache/2.4.49 (Unix) OpenSSL/1.1.1"
    response.headers["X-Powered-By"] = "PHP/7.3.2"
    return response


@testbed_router.post("/vulnerable/login")
async def vulnerable_login(request: Request):
    """Simulates an authentication endpoint with no rate limiting or lockout controls."""
    return JSONResponse(
        content={"status": "error", "message": "Invalid username or password."},
        status_code=401,
        headers={"Server": "Apache/2.4.49"}
    )


@testbed_router.get("/vulnerable/images/")
async def vulnerable_directory_listing():
    """Simulates directory indexing on server uploads/images path."""
    return HTMLResponse(
        content="""
        <html><head><title>Index of /images/</title></head>
        <body>
            <h1>Index of /images/</h1>
            <ul>
                <li><a href="../">Parent Directory</a></li>
                <li><a href="logo.png">logo.png</a></li>
                <li><a href="backup.zip">backup.zip</a></li>
            </ul>
        </body></html>
        """,
        status_code=200
    )


@testbed_router.get("/secure", response_class=HTMLResponse)
async def secure_endpoint(
    request: Request,
    id: str = "1",
    search: str = "",
    file: str = "index.html",
    redirect: str = ""
):
    """
    Hardened secure testbed endpoint.
    Verifies that CyberSentinel AI correctly passes well-configured, secure applications
    without false-positive alerts.
    """
    # Safe parameter handling: sanitize and validate integer ID
    safe_id = "".join([c for c in id if c.isdigit()]) or "1"
    
    # Safe path validation
    if ".." in file or "/" in file or "\\" in file:
        raise HTTPException(status_code=400, detail="Invalid file parameter")

    # Safe redirect validation
    if redirect and not redirect.startswith("/"):
        raise HTTPException(status_code=400, detail="External redirects prohibited")

    # Contextual HTML encoding for reflection
    safe_search = html.escape(search)
    search_snippet = f"<div class='search-results'>Results: {safe_search}</div>" if safe_search else ""

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <title>CyberSentinel Secure Testbed</title>
    </head>
    <body>
        <h1>Authorized Hardened Application</h1>
        <p>Item: {safe_id}</p>
        {search_snippet}
        
        <h2>Protected Form (With Anti-CSRF Token)</h2>
        <form action="/api/testbed/secure/feedback" method="POST">
            <input type="hidden" name="csrf_token" value="d98a7c2b6e4f1a3c5e8b0d2f4a6c8e1a" />
            <input type="text" name="comment" />
            <input type="submit" value="Submit" />
        </form>
    </body>
    </html>
    """
    response = HTMLResponse(content=html_content, status_code=200)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; object-src 'none';"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Set-Cookie"] = "session_id=secure_sess_81726; Secure; HttpOnly; SameSite=Strict; Path=/"
    return response


@testbed_router.post("/secure/login")
async def secure_login(request: Request):
    """Simulates a secure authentication endpoint with rate limiting headers and lockout."""
    global _SECURE_LOGIN_ATTEMPTS
    _SECURE_LOGIN_ATTEMPTS += 1

    remaining = max(0, 5 - _SECURE_LOGIN_ATTEMPTS)
    headers = {
        "RateLimit-Limit": "5",
        "RateLimit-Remaining": str(remaining),
        "RateLimit-Reset": "60",
        "Strict-Transport-Security": "max-age=31536000",
        "X-Content-Type-Options": "nosniff"
    }

    if _SECURE_LOGIN_ATTEMPTS > 5:
        return JSONResponse(
            content={"status": "error", "message": "Too many failed attempts. Try again in 60 seconds."},
            status_code=429,
            headers=headers
        )

    return JSONResponse(
        content={"status": "error", "message": "Invalid authentication credentials."},
        status_code=401,
        headers=headers
    )
