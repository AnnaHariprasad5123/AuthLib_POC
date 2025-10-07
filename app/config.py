from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Provider selection (azure, gcp, okta, cognito, clerk, keycloak, fusionauth, custom, ldap)
    AUTH_PROVIDER: str
    
    # Common OAuth credentials (required for OAuth providers)
    AUTH_CLIENT_ID: Optional[str] = None
    AUTH_CLIENT_SECRET: Optional[str] = None
    REDIRECT_URI: str = "http://localhost:8000/auth/callback"
    
    # Azure AD specific
    AUTH_TENANT_ID: Optional[str] = None
    
    # Domain-based providers (Okta, Cognito, Clerk, Keycloak, FusionAuth)
    AUTH_DOMAIN: Optional[str] = None
    
    # Amazon Cognito specific
    AUTH_REGION: Optional[str] = None
    
    # Keycloak specific
    AUTH_REALM: Optional[str] = None
    
    # Custom OIDC provider
    AUTH_METADATA_URL: Optional[str] = None
    AUTH_SCOPE: Optional[str] = None
    
    # LDAP specific
    LDAP_SERVER: Optional[str] = None
    LDAP_PORT: Optional[int] = 389
    LDAP_BASE_DN: Optional[str] = None
    LDAP_USER_DN: Optional[str] = None
    LDAP_GROUP_DN: Optional[str] = None
    LDAP_USE_SSL: Optional[bool] = False
    LDAP_USE_TLS: Optional[bool] = True
    
    # Session middleware
    SESSION_SECRET_KEY: str = "your-secret-key-change-in-production"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
