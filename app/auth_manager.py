from fastapi import Request
from authlib.integrations.starlette_client import OAuth
from app.config import settings
from typing import Dict, Any

# Create a global OAuth instance
oauth = OAuth()

class AuthManager:
    def __init__(self):
        self.provider = settings.AUTH_PROVIDER.lower()
        self._validate_provider_config()
        self.client = self._configure_provider()

    def _validate_provider_config(self):
        """Validate provider-specific configuration requirements."""
        provider = self.provider
        errors = []
        
        # Common OAuth requirements
        oauth_providers = ["azure", "gcp", "okta", "cognito", "clerk", "keycloak", "fusionauth", "custom"]
        
        if provider in oauth_providers:
            if not settings.AUTH_CLIENT_ID:
                errors.append(f"AUTH_CLIENT_ID is required for {provider}")
            if not settings.AUTH_CLIENT_SECRET:
                errors.append(f"AUTH_CLIENT_SECRET is required for {provider}")
        
        # Provider-specific requirements
        if provider == "azure" and not settings.AUTH_TENANT_ID:
            errors.append("AUTH_TENANT_ID is required for Azure AD")
        
        if provider in ["okta", "cognito", "clerk", "keycloak", "fusionauth"] and not settings.AUTH_DOMAIN:
            errors.append(f"AUTH_DOMAIN is required for {provider}")
        
        if provider == "cognito" and not settings.AUTH_REGION:
            errors.append("AUTH_REGION is required for Amazon Cognito")
        
        if provider == "custom" and not settings.AUTH_METADATA_URL:
            errors.append("AUTH_METADATA_URL is required for custom OIDC provider")
        
        if provider == "ldap":
            if not settings.LDAP_SERVER:
                errors.append("LDAP_SERVER is required for LDAP provider")
            if not settings.LDAP_BASE_DN:
                errors.append("LDAP_BASE_DN is required for LDAP provider")
        
        if errors:
            error_msg = f"Configuration errors for {provider} provider:\n" + "\n".join(f"- {error}" for error in errors)
            raise ValueError(error_msg)

    def _configure_provider(self):
        """Dynamically configure OAuth client for the selected provider."""
        provider_config = self._get_provider_metadata()
        
        if self.provider == "ldap":
            # LDAP doesn't use OAuth, return a special client
            return self._create_ldap_client()
        
        return oauth.register(
            name=self.provider,
            client_id=settings.AUTH_CLIENT_ID,
            client_secret=settings.AUTH_CLIENT_SECRET,
            server_metadata_url=provider_config["metadata_url"],
            client_kwargs={
                "scope": provider_config["scope"],
                "response_type": "code"
            },
            redirect_uri=settings.REDIRECT_URI,
        )

    def _get_provider_metadata(self) -> Dict[str, str]:
        """Return provider-specific metadata URL and scopes."""
        p = self.provider
        
        if p == "azure":
            if not settings.AUTH_TENANT_ID:
                raise ValueError("AUTH_TENANT_ID is required for Azure AD")
            return {
                "metadata_url": f"https://login.microsoftonline.com/{settings.AUTH_TENANT_ID}/v2.0/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "gcp":
            return {
                "metadata_url": "https://accounts.google.com/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "okta":
            if not settings.AUTH_DOMAIN:
                raise ValueError("AUTH_DOMAIN is required for Okta")
            return {
                "metadata_url": f"https://{settings.AUTH_DOMAIN}/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "cognito":
            if not settings.AUTH_DOMAIN or not settings.AUTH_REGION:
                raise ValueError("AUTH_DOMAIN and AUTH_REGION are required for Amazon Cognito")
            return {
                "metadata_url": f"https://cognito-idp.{settings.AUTH_REGION}.amazonaws.com/{settings.AUTH_DOMAIN}/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "clerk":
            if not settings.AUTH_DOMAIN:
                raise ValueError("AUTH_DOMAIN is required for Clerk")
            return {
                "metadata_url": f"https://{settings.AUTH_DOMAIN}/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "keycloak":
            if not settings.AUTH_DOMAIN:
                raise ValueError("AUTH_DOMAIN is required for Keycloak")
            realm = settings.AUTH_REALM or "master"
            return {
                "metadata_url": f"https://{settings.AUTH_DOMAIN}/realms/{realm}/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "fusionauth":
            if not settings.AUTH_DOMAIN:
                raise ValueError("AUTH_DOMAIN is required for FusionAuth")
            return {
                "metadata_url": f"https://{settings.AUTH_DOMAIN}/.well-known/openid-configuration",
                "scope": "openid profile email"
            }
        elif p == "custom":
            if not settings.AUTH_METADATA_URL:
                raise ValueError("AUTH_METADATA_URL is required for custom OIDC provider")
            return {
                "metadata_url": settings.AUTH_METADATA_URL,
                "scope": settings.AUTH_SCOPE or "openid profile email"
            }
        else:
            supported_providers = "azure, gcp, okta, cognito, clerk, keycloak, fusionauth, custom, ldap"
            raise ValueError(f"Unsupported AUTH_PROVIDER: {self.provider}. Supported providers: {supported_providers}")

    def _create_ldap_client(self):
        """Create a special client for LDAP authentication."""
        return {"type": "ldap", "configured": True}
    
    def _get_oauth_client(self):
        """Get the OAuth client for the current provider."""
        if self.provider == "ldap":
            return self._create_ldap_client()
        
        return getattr(oauth, self.provider)  # Return the specific provider client

    async def login(self, request: Request):
        """Initiate authentication flow."""
        if self.provider == "ldap":
            # For LDAP, redirect to a login form instead of OAuth
            from fastapi.responses import RedirectResponse
            return RedirectResponse(url="/auth/ldap-login")
        else:
            # Debug: Print session info before redirect
            print(f"DEBUG: Session before redirect: {dict(request.session)}")
            oauth_client = self._get_oauth_client()
            return await oauth_client.authorize_redirect(request, settings.REDIRECT_URI)

    async def callback(self, request: Request) -> Dict[str, Any]:
        """Handle authentication callback and return user information."""
        if self.provider == "ldap":
            # LDAP callback is handled differently
            return await self._handle_ldap_callback(request)
        else:
            # Debug: Print session and request info
            print(f"DEBUG: Session data: {dict(request.session)}")
            print(f"DEBUG: Query params: {dict(request.query_params)}")
            print(f"DEBUG: Request URL: {request.url}")
            print(f"DEBUG: Request headers: {dict(request.headers)}")
            
            try:
                oauth_client = self._get_oauth_client()
                token = await oauth_client.authorize_access_token(request)
                userinfo = token.get("userinfo") or token
                
                # Normalize user info across providers
                return self._normalize_user_info(userinfo)
            except Exception as e:
                print(f"DEBUG: OAuth callback error: {str(e)}")
                print(f"DEBUG: Error type: {type(e)}")
                raise

    async def _handle_ldap_callback(self, request: Request) -> Dict[str, Any]:
        """Handle LDAP authentication callback."""
        # This would typically handle form data from LDAP login
        # For now, return a placeholder response
        return {
            "provider": "ldap",
            "message": "LDAP authentication not fully implemented in this PoC",
            "note": "LDAP requires additional setup with python-ldap library"
        }

    def _normalize_user_info(self, userinfo: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize user information across different providers."""
        normalized = {
            "provider": self.provider,
            "id": userinfo.get("sub") or userinfo.get("oid"),
            "email": userinfo.get("email") or userinfo.get("preferred_username"),
            "name": userinfo.get("name") or userinfo.get("display_name"),
            "given_name": userinfo.get("given_name") or userinfo.get("first_name"),
            "family_name": userinfo.get("family_name") or userinfo.get("last_name"),
            "picture": userinfo.get("picture") or userinfo.get("avatar_url"),
            "raw": userinfo  # Keep original for debugging
        }
        
        # Remove None values
        return {k: v for k, v in normalized.items() if v is not None}
