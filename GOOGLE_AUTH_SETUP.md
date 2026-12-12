# Google login setup

Create a Web application OAuth client in Google Auth Platform. Use only openid, email, profile scopes.
Authorized redirect URI: https://smart-stem-lab.onrender.com/oauth2callback
In Render service Environment > Secret Files add stem-google.toml (never commit this file):

[auth]
redirect_uri = "https://smart-stem-lab.onrender.com/oauth2callback"
cookie_secret = "REPLACE_WITH_RANDOM_32_BYTES_OR_MORE"
client_id = "REPLACE_WITH_GOOGLE_CLIENT_ID"
client_secret = "REPLACE_WITH_GOOGLE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"

Generate a random cookie secret locally: python -c "import secrets; print(secrets.token_urlsafe(48))"
Save and deploy. Existing database and Gemini env vars stay unchanged. Admin uses separate password login. Google verified Gmail or Workspace identity is required. Existing non-admin account with same verified email retains its role and records; old password is invalidated on binding. No user may self-assign admin. Teacher accounts require approval.
