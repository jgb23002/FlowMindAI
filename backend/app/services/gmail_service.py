import os
import logging
import base64
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# Gmail API scopes - read-only access
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


class GmailService:
    """Service to fetch real emails from Gmail using the Gmail API."""

    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "token.json"):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self._authenticated = False

    def is_configured(self) -> bool:
        """Check if Gmail credentials file exists."""
        return os.path.exists(self.credentials_file)

    def authenticate(self) -> bool:
        """Authenticate with Gmail API using OAuth 2.0.
        
        Supports both 'Desktop app' and 'Web application' credential types.
        """
        if not self.is_configured():
            logger.warning(f"Gmail credentials file '{self.credentials_file}' not found. Using mock data.")
            return False

        try:
            import json as _json
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build

            creds = None

            # Load existing token
            if os.path.exists(self.token_file):
                creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)

            # If no valid credentials, run OAuth flow
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    logger.info("Refreshing expired Gmail token...")
                    creds.refresh(Request())
                else:
                    logger.info("Starting Gmail OAuth flow — a browser window will open.")
                    
                    # Handle both 'web' and 'installed' credential types
                    with open(self.credentials_file, "r") as f:
                        cred_data = _json.load(f)
                    
                    if "web" in cred_data and "installed" not in cred_data:
                        # Convert web credentials to work with InstalledAppFlow
                        logger.info("Detected 'Web application' credentials — converting for local OAuth flow.")
                        web = cred_data["web"]
                        converted = {
                            "installed": {
                                "client_id": web["client_id"],
                                "client_secret": web["client_secret"],
                                "auth_uri": web.get("auth_uri", "https://accounts.google.com/o/oauth2/auth"),
                                "token_uri": web.get("token_uri", "https://oauth2.googleapis.com/token"),
                                "redirect_uris": ["http://localhost"],
                            }
                        }
                        # Write converted file temporarily
                        converted_path = self.credentials_file + ".tmp"
                        with open(converted_path, "w") as f:
                            _json.dump(converted, f)
                        flow = InstalledAppFlow.from_client_secrets_file(converted_path, SCOPES)
                        os.remove(converted_path)
                    else:
                        flow = InstalledAppFlow.from_client_secrets_file(self.credentials_file, SCOPES)
                    
                    creds = flow.run_local_server(port=8080)

                # Save token for future runs
                with open(self.token_file, "w") as token:
                    token.write(creds.to_json())
                logger.info(f"Gmail token saved to {self.token_file}")

            self.service = build("gmail", "v1", credentials=creds)
            self._authenticated = True
            logger.info("Gmail API authenticated successfully.")
            return True

        except Exception as e:
            logger.error(f"Gmail authentication failed: {e}")
            self._authenticated = False
            return False


    def fetch_unread(self, limit: int = 10, query: str = "") -> List[Dict[str, str]]:
        """Fetch unread emails from the user's inbox.
        
        Optional query can be used to filter by sender, keywords, etc.
        Returns a list of dicts with keys: from, subject, preview, date, id
        """
        if not self._authenticated or not self.service:
            if not self.authenticate():
                return []

        try:
            # Combine unread requirement with optional user query
            final_query = "is:unread in:inbox"
            if query:
                final_query = f"{final_query} {query}"
                
            logger.info(f"Fetching emails with query: {final_query}")
            
            results = self.service.users().messages().list(
                userId="me",
                q=final_query,
                maxResults=limit
            ).execute()

            messages = results.get("messages", [])
            if not messages:
                logger.info("No unread emails found.")
                return []

            emails = []
            for msg_meta in messages:
                try:
                    msg = self.service.users().messages().get(
                        userId="me",
                        id=msg_meta["id"],
                        format="metadata",
                        metadataHeaders=["From", "Subject", "Date"]
                    ).execute()

                    headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
                    snippet = msg.get("snippet", "")

                    emails.append({
                        "id": msg_meta["id"],
                        "from": headers.get("From", "Unknown"),
                        "subject": headers.get("Subject", "(No Subject)"),
                        "preview": snippet[:200],
                        "date": headers.get("Date", ""),
                    })
                except Exception as e:
                    logger.warning(f"Failed to fetch message {msg_meta['id']}: {e}")
                    continue

            logger.info(f"Fetched {len(emails)} unread emails from Gmail.")
            return emails

        except Exception as e:
            logger.error(f"Failed to fetch emails: {e}")
            return []

    def get_message_body(self, message_id: str) -> str:
        """Get the full body text of a specific email (for future use)."""
        if not self._authenticated or not self.service:
            return ""

        try:
            msg = self.service.users().messages().get(
                userId="me", id=message_id, format="full"
            ).execute()

            payload = msg.get("payload", {})
            body = ""

            if "parts" in payload:
                for part in payload["parts"]:
                    if part.get("mimeType") == "text/plain":
                        data = part.get("body", {}).get("data", "")
                        body = base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
                        break
            else:
                data = payload.get("body", {}).get("data", "")
                if data:
                    body = base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")

            return body[:2000]  # Limit body length

        except Exception as e:
            logger.error(f"Failed to get message body: {e}")
            return ""
