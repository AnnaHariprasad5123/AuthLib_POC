# FastAPI Auth PoC

A unified authentication implementation supporting **Azure AD**, **Google**, **Okta**, **Amazon Cognito**, **Clerk**, **Keycloak**, **FusionAuth**, **Custom OIDC**, and **LDAP** using FastAPI and Authlib.

## 🚀 Features

- **Single unified implementation** for multiple authentication providers
- **One `.env` file** configuration
- **Automatic provider switching** via environment variable
- **Normalized user information** across all providers
- **LDAP support** with form-based authentication
- **Custom OIDC provider** support for any OpenID Connect compliant system

## 📁 Project Structure

```
fastapi_auth_poc/
├── app/
│   ├── main.py          # FastAPI application with routes
│   ├── config.py        # Pydantic settings configuration
│   ├── auth_manager.py  # Unified authentication provider manager
│   └── ldap_auth.py     # LDAP authentication module
├── .env.example         # Environment configuration template
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🛠️ Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file and configure your OAuth provider:

```bash
cp .env.example .env
```

Edit `.env` with your provider-specific credentials:

```bash
# Change this to switch provider: azure | gcp | okta | cognito | clerk | keycloak | fusionauth | custom | ldap
AUTH_PROVIDER=azure

# Common OAuth credentials (required for OAuth providers)
AUTH_CLIENT_ID=your_client_id_here
AUTH_CLIENT_SECRET=your_client_secret_here
REDIRECT_URI=http://localhost:8000/auth/callback

# Provider-specific configuration (see sections below)
```

### 3. Provider Configuration

#### Azure AD

```bash
AUTH_PROVIDER=azure
AUTH_TENANT_ID=yourtenant.onmicrosoft.com
AUTH_CLIENT_ID=your_azure_app_client_id
AUTH_CLIENT_SECRET=your_azure_app_client_secret
```

#### Google OAuth

```bash
AUTH_PROVIDER=gcp
AUTH_CLIENT_ID=your_google_client_id
AUTH_CLIENT_SECRET=your_google_client_secret
```

#### Okta

```bash
AUTH_PROVIDER=okta
AUTH_DOMAIN=your-okta-domain.okta.com
AUTH_CLIENT_ID=your_okta_client_id
AUTH_CLIENT_SECRET=your_okta_client_secret
```

#### Amazon Cognito

```bash
AUTH_PROVIDER=cognito
AUTH_DOMAIN=your-cognito-user-pool-id
AUTH_REGION=us-east-1
AUTH_CLIENT_ID=your_cognito_client_id
AUTH_CLIENT_SECRET=your_cognito_client_secret
```

#### Clerk

```bash
AUTH_PROVIDER=clerk
AUTH_DOMAIN=your-clerk-domain.clerk.accounts.dev
AUTH_CLIENT_ID=your_clerk_client_id
AUTH_CLIENT_SECRET=your_clerk_client_secret
```

#### Keycloak

```bash
AUTH_PROVIDER=keycloak
AUTH_DOMAIN=your-keycloak-server.com
AUTH_REALM=your-realm
AUTH_CLIENT_ID=your_keycloak_client_id
AUTH_CLIENT_SECRET=your_keycloak_client_secret
```

#### FusionAuth

```bash
AUTH_PROVIDER=fusionauth
AUTH_DOMAIN=your-fusionauth-server.com
AUTH_CLIENT_ID=your_fusionauth_client_id
AUTH_CLIENT_SECRET=your_fusionauth_client_secret
```

#### Custom OIDC Provider

```bash
AUTH_PROVIDER=custom
AUTH_METADATA_URL=https://your-oidc-provider.com/.well-known/openid-configuration
AUTH_CLIENT_ID=your_client_id
AUTH_CLIENT_SECRET=your_client_secret
AUTH_SCOPE=openid profile email
```

#### LDAP

```bash
AUTH_PROVIDER=ldap
LDAP_SERVER=ldap.yourcompany.com
LDAP_PORT=389
LDAP_BASE_DN=dc=yourcompany,dc=com
LDAP_USER_DN=uid
LDAP_GROUP_DN=cn
LDAP_USE_SSL=false
LDAP_USE_TLS=true
```

## 🚀 Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The application will be available at:

- **Home page**: http://localhost:8000/
- **API docs**: http://localhost:8000/docs
- **Login**: http://localhost:8000/auth/login

## 🔄 Usage Flow

1. **Visit the home page** at http://localhost:8000/
2. **Click "Login"** to initiate OAuth flow
3. **Complete authentication** with your provider
4. **View user information** returned from the callback

## 📡 API Endpoints

| Endpoint           | Method | Description                                 |
| ------------------ | ------ | ------------------------------------------- |
| `/`                | GET    | Home page with provider info and login link |
| `/auth/login`      | GET    | Initiate authentication flow                |
| `/auth/callback`   | GET    | Handle OAuth callback and return user info  |
| `/auth/ldap-login` | GET    | LDAP login form (LDAP provider only)        |
| `/auth/ldap-login` | POST   | LDAP authentication (LDAP provider only)    |
| `/health`          | GET    | Health check endpoint                       |
| `/docs`            | GET    | Interactive API documentation               |

## 🔧 Provider Setup Guides

### Azure AD Setup

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** > **App registrations**
3. Create a new registration
4. Add redirect URI: `http://localhost:8000/auth/callback`
5. Generate a client secret
6. Copy the Application (client) ID and Directory (tenant) ID

### Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing
3. Enable Google+ API
4. Go to **Credentials** > **Create Credentials** > **OAuth 2.0 Client ID**
5. Add redirect URI: `http://localhost:8000/auth/callback`
6. Copy the Client ID and Client Secret

### Okta Setup

1. Go to [Okta Developer Console](https://developer.okta.com)
2. Create a new application (Web application)
3. Add redirect URI: `http://localhost:8000/auth/callback`
4. Copy the Client ID and Client Secret
5. Note your Okta domain

### Amazon Cognito Setup

1. Go to [AWS Cognito Console](https://console.aws.amazon.com/cognito)
2. Create a new User Pool
3. Create an App Client with OAuth2 enabled
4. Add redirect URI: `http://localhost:8000/auth/callback`
5. Copy the User Pool ID, App Client ID, and App Client Secret
6. Note your AWS region

### LDAP Setup

1. Ensure you have access to an LDAP server (Active Directory, OpenLDAP, etc.)
2. Install the optional LDAP dependency: `pip install python-ldap`
3. Configure your LDAP server details in `.env`:
   - `LDAP_SERVER`: Your LDAP server hostname
   - `LDAP_BASE_DN`: Base distinguished name for user searches
   - `LDAP_USER_DN`: User identifier attribute (usually `uid` or `sAMAccountName`)
   - `LDAP_GROUP_DN`: Group identifier attribute (usually `cn`)
4. Test the connection with your LDAP administrator

## 🎯 Response Format

The `/auth/callback` endpoint returns normalized user information:

```json
{
  "message": "Authentication successful!",
  "provider": "azure",
  "user": {
    "id": "user_id",
    "email": "user@example.com",
    "name": "John Doe",
    "given_name": "John",
    "family_name": "Doe",
    "picture": "https://profile-picture-url"
  },
  "raw_data": {
    // Original provider response
  }
}
```

## 🔒 Security Notes

- This is a **PoC implementation** - not production-ready
- In production, implement proper session management
- Store user data securely
- Implement proper error handling and logging
- Use HTTPS in production
- Validate and sanitize all user inputs

## 🚀 Next Steps

To extend this PoC into a production system:

1. **Add session management** (JWT tokens, Redis sessions)
2. **Implement user roles and permissions**
3. **Add database integration** for user storage
4. **Add unit and integration tests**
