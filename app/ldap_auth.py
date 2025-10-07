"""
LDAP Authentication Module
Provides LDAP authentication support for the FastAPI Auth PoC.
"""

from typing import Dict, Any, Optional, List
from fastapi import Request, Form, HTTPException
from fastapi.responses import HTMLResponse
import logging

# Optional LDAP import - will be available if python-ldap is installed
try:
    import ldap
    import ldap.filter
    LDAP_AVAILABLE = True
except ImportError:
    LDAP_AVAILABLE = False
    ldap = None

from app.config import settings

logger = logging.getLogger(__name__)

class LDAPAuth:
    """LDAP Authentication handler."""
    
    def __init__(self):
        self.server = settings.LDAP_SERVER
        self.port = settings.LDAP_PORT
        self.base_dn = settings.LDAP_BASE_DN
        self.user_dn = settings.LDAP_USER_DN
        self.group_dn = settings.LDAP_GROUP_DN
        self.use_ssl = settings.LDAP_USE_SSL
        self.use_tls = settings.LDAP_USE_TLS
        
        if not LDAP_AVAILABLE:
            logger.warning("python-ldap not installed. LDAP authentication will not work.")
    
    def get_login_form(self) -> HTMLResponse:
        """Return HTML login form for LDAP authentication."""
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>LDAP Login - FastAPI Auth PoC</title>
            <style>
                body { font-family: Arial, sans-serif; max-width: 400px; margin: 100px auto; padding: 20px; }
                .container { background: #f5f5f5; padding: 30px; border-radius: 10px; }
                .form-group { margin: 15px 0; }
                label { display: block; margin-bottom: 5px; font-weight: bold; }
                input[type="text"], input[type="password"] { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
                .btn { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; width: 100%; }
                .btn:hover { background: #0056b3; }
                .error { color: red; margin-top: 10px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h2>🔐 LDAP Authentication</h2>
                <form method="post" action="/auth/ldap-login">
                    <div class="form-group">
                        <label for="username">Username:</label>
                        <input type="text" id="username" name="username" required>
                    </div>
                    <div class="form-group">
                        <label for="password">Password:</label>
                        <input type="password" id="password" name="password" required>
                    </div>
                    <button type="submit" class="btn">Login</button>
                </form>
                <p><a href="/">← Back to Home</a></p>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(content=html_content)
    
    async def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """Authenticate user against LDAP server."""
        if not LDAP_AVAILABLE:
            raise HTTPException(
                status_code=500, 
                detail="LDAP authentication not available. Please install python-ldap: pip install python-ldap"
            )
        
        if not self.server or not self.base_dn:
            raise HTTPException(
                status_code=500,
                detail="LDAP configuration incomplete. Please set LDAP_SERVER and LDAP_BASE_DN"
            )
        
        try:
            # Create LDAP connection
            ldap_url = f"{'ldaps' if self.use_ssl else 'ldap'}://{self.server}:{self.port}"
            conn = ldap.initialize(ldap_url)
            
            # Set protocol version
            conn.protocol_version = ldap.VERSION3
            
            # Start TLS if configured
            if self.use_tls and not self.use_ssl:
                conn.start_tls_s()
            
            # Search for user
            search_filter = f"(&(objectClass=person)(uid={ldap.filter.escape_filter_chars(username)}))"
            if self.user_dn:
                search_filter = f"(&(objectClass=person)({self.user_dn}={ldap.filter.escape_filter_chars(username)}))"
            
            result = conn.search_s(
                self.base_dn,
                ldap.SCOPE_SUBTREE,
                search_filter,
                ['cn', 'mail', 'displayName', 'givenName', 'sn', 'memberOf']
            )
            
            if not result:
                raise HTTPException(status_code=401, detail="Invalid username or password")
            
            # Get user DN and attributes
            user_dn, user_attrs = result[0]
            
            # Authenticate user
            conn.simple_bind_s(user_dn, password)
            
            # Get user groups if group DN is configured
            groups = []
            if self.group_dn and 'memberOf' in user_attrs:
                for group_dn in user_attrs['memberOf']:
                    if isinstance(group_dn, bytes):
                        group_dn = group_dn.decode('utf-8')
                    if self.group_dn in group_dn:
                        groups.append(group_dn)
            
            # Normalize user information
            user_info = {
                "provider": "ldap",
                "id": user_dn,
                "username": username,
                "email": user_attrs.get('mail', [b''])[0].decode('utf-8') if user_attrs.get('mail') else None,
                "name": user_attrs.get('displayName', [b''])[0].decode('utf-8') if user_attrs.get('displayName') else None,
                "given_name": user_attrs.get('givenName', [b''])[0].decode('utf-8') if user_attrs.get('givenName') else None,
                "family_name": user_attrs.get('sn', [b''])[0].decode('utf-8') if user_attrs.get('sn') else None,
                "groups": groups,
                "raw": {
                    "dn": user_dn,
                    "attributes": {k: [v.decode('utf-8') if isinstance(v, bytes) else v for v in vals] 
                                 for k, vals in user_attrs.items()}
                }
            }
            
            # Close connection
            conn.unbind_s()
            
            return user_info
            
        except ldap.INVALID_CREDENTIALS:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        except ldap.SERVER_DOWN:
            raise HTTPException(status_code=500, detail="LDAP server is not available")
        except Exception as e:
            logger.error(f"LDAP authentication error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"LDAP authentication failed: {str(e)}")

# Global LDAP auth instance
ldap_auth = LDAPAuth()
