from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse
from starlette.middleware.sessions import SessionMiddleware
from app.auth_manager import AuthManager
from app.ldap_auth import ldap_auth
from app.config import settings

app = FastAPI(
    title="FastAPI Auth PoC",
    description="Unified authentication implementation supporting multiple providers",
    version="1.0.0"
)

# Add session middleware required for OAuth flows
app.add_middleware(
    SessionMiddleware, 
    secret_key=settings.SESSION_SECRET_KEY,
    https_only=False,
    same_site='lax'
)

auth = AuthManager()

@app.get("/", response_class=HTMLResponse)
def home():
    """Home page with provider information and login link."""
    provider = auth.provider.upper()
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>FastAPI Auth PoC</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 50px auto; padding: 20px; }}
            .container {{ background: #f5f5f5; padding: 30px; border-radius: 10px; }}
            .provider {{ color: #007bff; font-weight: bold; }}
            .btn {{ background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 10px 0; }}
            .btn:hover {{ background: #0056b3; }}
            .info {{ background: #e9ecef; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            .providers-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin: 20px 0; }}
            .provider-item {{ background: white; padding: 10px; border-radius: 5px; text-align: center; }}
            .current {{ border: 2px solid #007bff; background: #e3f2fd; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 FastAPI Auth PoC</h1>
            <p>Welcome to the unified authentication implementation!</p>
            
            <div class="info">
                <h3>Current Provider: <span class="provider">{provider}</span></h3>
                <p>This PoC supports multiple authentication providers:</p>
                <div class="providers-grid">
                    <div class="provider-item {'current' if provider == 'AZURE' else ''}">🔵 Azure AD</div>
                    <div class="provider-item {'current' if provider == 'GCP' else ''}">🔴 Google</div>
                    <div class="provider-item {'current' if provider == 'OKTA' else ''}">🟢 Okta</div>
                    <div class="provider-item {'current' if provider == 'COGNITO' else ''}">🟡 Amazon Cognito</div>
                    <div class="provider-item {'current' if provider == 'CLERK' else ''}">🟣 Clerk</div>
                    <div class="provider-item {'current' if provider == 'KEYCLOAK' else ''}">🟠 Keycloak</div>
                    <div class="provider-item {'current' if provider == 'FUSIONAUTH' else ''}">🔴 FusionAuth</div>
                    <div class="provider-item {'current' if provider == 'CUSTOM' else ''}">⚙️ Custom OIDC</div>
                    <div class="provider-item {'current' if provider == 'LDAP' else ''}">🔒 LDAP</div>
                </div>
            </div>
            
            <a href="/auth/login" class="btn">🔐 Login with {provider}</a>
            
            <h3>API Endpoints:</h3>
            <ul>
                <li><code>GET /</code> - This home page</li>
                <li><code>GET /auth/login</code> - Initiate authentication</li>
                <li><code>GET /auth/callback</code> - Authentication callback handler</li>
                <li><code>GET /auth/ldap-login</code> - LDAP login form (LDAP only)</li>
                <li><code>POST /auth/ldap-login</code> - LDAP authentication (LDAP only)</li>
                <li><code>GET /health</code> - Health check</li>
                <li><code>GET /docs</code> - API documentation</li>
            </ul>
        </div>
    </body>
    </html>
    """
    return html_content

@app.get("/auth/login")
async def login(request: Request):
    """Initiate OAuth login flow."""
    try:
        # Clear any existing session data to ensure clean OAuth flow
        request.session.clear()
        return await auth.login(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login initiation failed: {str(e)}")

@app.get("/auth/callback")
async def callback(request: Request):
    """Handle OAuth callback and return user information."""
    try:
        user = await auth.callback(request)
        return {
            "message": "Authentication successful!",
            "provider": user["provider"],
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "given_name": user.get("given_name"),
                "family_name": user.get("family_name"),
                "picture": user.get("picture")
            },
            "raw_data": user.get("raw", {})
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Authentication failed: {str(e)}")

@app.get("/auth/ldap-login", response_class=HTMLResponse)
async def ldap_login_form():
    """Display LDAP login form."""
    if auth.provider != "ldap":
        raise HTTPException(status_code=400, detail="LDAP login form is only available when AUTH_PROVIDER=ldap")
    return ldap_auth.get_login_form()

@app.post("/auth/ldap-login")
async def ldap_login(
    username: str = Form(...),
    password: str = Form(...)
):
    """Handle LDAP authentication."""
    if auth.provider != "ldap":
        raise HTTPException(status_code=400, detail="LDAP authentication is only available when AUTH_PROVIDER=ldap")
    
    try:
        user = await ldap_auth.authenticate(username, password)
        return {
            "message": "LDAP authentication successful!",
            "provider": user["provider"],
            "user": {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "name": user["name"],
                "given_name": user.get("given_name"),
                "family_name": user.get("family_name"),
                "groups": user.get("groups", [])
            },
            "raw_data": user.get("raw", {})
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LDAP authentication failed: {str(e)}")

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "provider": auth.provider,
        "supported_providers": ["azure", "gcp", "okta", "cognito", "clerk", "keycloak", "fusionauth", "custom", "ldap"],
        "message": "FastAPI Auth PoC is running"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
