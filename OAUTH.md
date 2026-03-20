# LinkedIn OAuth 2.0 Authentication

## Overview

The LinkedIn Content Automation project now includes **built-in OAuth 2.0 authentication** to automatically obtain your LinkedIn API credentials (access token and Person URN).

## Quick Start

### Automated Setup (Easiest)

```bash
python setup_credentials.py <client_id> <client_secret>
```

This will:
1. Generate a LinkedIn authorization URL
2. Guide you through the OAuth 2.0 flow
3. Automatically fetch your access token
4. Retrieve your Person URN
5. Save everything to `.env`

### Manual Setup

If you prefer to get credentials manually:

```bash
python setup_credentials.py
```

This will prompt you interactively for your client ID and secret.

## API Classes

### `LinkedInAuth`
Core OAuth 2.0 authentication class. Located in `src/linkedin_api.py`.

```python
from linkedin_api import LinkedInAuth

# Initialize
auth = LinkedInAuth(client_id, client_secret)

# Get authorization URL for user
auth_url = auth.get_authorization_url()

# Exchange code for credentials
credentials = auth.get_credentials(authorization_code)
access_token, person_urn = credentials

# Or do it step by step
token_response = auth.get_access_token(authorization_code)
person_urn = auth.get_person_urn(access_token)

# Refresh expired token
new_token = auth.refresh_access_token(refresh_token)
```

### `LinkedInAuthSetup`
Helper class for interactive setup. Located in `src/linkedin_auth_setup.py`.

```python
from linkedin_auth_setup import LinkedInAuthSetup

setup = LinkedInAuthSetup(client_id, client_secret)

# Interactive guided setup
credentials = setup.interactive_setup()

# Save to .env
setup.save_credentials(access_token, person_urn)
```

## Features

✅ **Full OAuth 2.0 Flow**
- Authorization code flow
- Automatic token exchange
- Person URN retrieval

✅ **Token Management**
- Get new access tokens
- Refresh expired tokens
- Proper error handling

✅ **Easy Integration**
- Works with `LinkedInAPI` class
- Saves credentials to `.env`
- Interactive CLI setup

✅ **Security**
- Credentials never hardcoded
- Stored in `.env` (git-ignored)
- Supports custom redirect URIs

## LinkedIn Developer Setup

1. Go to: https://www.linkedin.com/developers/apps
2. Create a new application
3. In **Settings**:
   - Copy Client ID
   - Copy Client Secret
4. In **Auth**:
   - Set Authorized redirect URL: `http://localhost:8000/callback`
5. In **Products**:
   - Add "Share on LinkedIn" product

## OAuth Scopes

The authentication requests these scopes:
- `w_member_social` - Required for posting
- `openid` - For profile identification
- `profile` - For basic profile info
- `email` - For email access

## Examples

Examples are available in `examples_oauth.py`:

```bash
python examples_oauth.py
```

This shows:
1. Generating authorization URL
2. Exchanging authorization code
3. Step-by-step credential retrieval
4. Refreshing tokens
5. Using credentials with LinkedInAPI

## Error Handling

The implementation includes comprehensive error handling:

```python
from linkedin_api import LinkedInAuth

auth = LinkedInAuth(client_id, client_secret)
credentials = auth.get_credentials(auth_code)

if credentials:
    access_token, person_urn = credentials
    # Use credentials
else:
    print("Authentication failed")
```

## Rate Limiting

OAuth token endpoint rate limits:
- Per IP: Reasonable limits (typically not an issue)
- Per application: Contact LinkedIn if issues

Regular API calls have their own rate limits:
- Member: 150 requests/day
- Application: 100,000 requests/day

## Troubleshooting

### "Invalid authorization code"
- Authorization code has expired (valid for ~10 minutes)
- Code was already used
- Client ID/secret mismatch

### "Unauthorized redirect_uri"
- Check registered redirect URI in LinkedIn Developer Console
- Must match exactly: `http://localhost:8000/callback`

### "Unable to get person URN"
- Token may have incorrect scopes
- LinkedIn API might be down
- Check token permissions

## Integration with Main App

Once you have credentials from OAuth:

```python
from linkedin_api import LinkedInAPI

access_token, person_urn = credentials_from_oauth

# Use with LinkedInAPI
api = LinkedInAPI(access_token, person_urn)
api.create_text_post("Hello LinkedIn!")
```

## Testing

Unit tests for OAuth authentication:

```bash
python -m unittest tests.test_linkedin_auth
```

## Files

- `src/linkedin_api.py` - Contains `LinkedInAuth` class
- `src/linkedin_auth_setup.py` - Contains `LinkedInAuthSetup` helper
- `setup_credentials.py` - CLI script for easy setup
- `tests/test_linkedin_auth.py` - Unit tests
- `examples_oauth.py` - Usage examples

## What's Next

1. ✅ OAuth 2.0 authentication
2. ✅ Automatic credential retrieval
3. ✅ Token refresh support
4. ✅ Error handling
5. Future: Token caching, multiple accounts, etc.

---

For more information, see [README.md](README.md) and `examples_oauth.py`.
