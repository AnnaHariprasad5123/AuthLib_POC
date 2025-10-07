# 🚀 Quick Start Guide

## 1. Install Dependencies

**Option A: Using the virtual environment (recommended)**

```bash
source myvenv/bin/activate
pip install -r requirements.txt
```

**Option B: Global installation**

```bash
pip install -r requirements.txt
```

## 2. Configure Environment

Copy the example environment file and configure your provider:

```bash
cp .env.example .env
```

Edit `.env` with your authentication provider credentials. For example, to test with Azure AD:

```bash
AUTH_PROVIDER=azure
AUTH_TENANT_ID=yourtenant.onmicrosoft.com
AUTH_CLIENT_ID=your_client_id
AUTH_CLIENT_SECRET=your_client_secret
REDIRECT_URI=http://localhost:8000/auth/callback
```

## 3. Start the Application

**Using virtual environment:**

```bash
source myvenv/bin/activate
uvicorn app.main:app --reload
```

**Or globally:**

```bash
uvicorn app.main:app --reload
```

## 4. Manual verification

1. **Open your browser** and go to: http://localhost:8000/
2. **Check the home page** - You should see the current provider and login button
3. **Test authentication** - Click "Login" to test the OAuth flow
4. **Check API docs** - Visit http://localhost:8000/docs for interactive API documentation
5. **Health check** - Visit http://localhost:8000/health to verify the service is running

## 5. Test Different Providers

To switch providers, simply change `AUTH_PROVIDER` in your `.env` file:

```bash
# For Google
AUTH_PROVIDER=gcp

# For Okta
AUTH_PROVIDER=okta

# For LDAP
AUTH_PROVIDER=ldap

# For Custom OIDC
AUTH_PROVIDER=custom
```

Then restart the server: `uvicorn app.main:app --reload`

## 6. Troubleshooting

- **Import errors**: Make sure all dependencies are installed
- **Configuration errors**: Check that all required environment variables are set
- **LDAP issues**: Install `python-ldap` if using LDAP: `pip install python-ldap`
- **OAuth errors**: Verify your client credentials and redirect URI match your provider settings
