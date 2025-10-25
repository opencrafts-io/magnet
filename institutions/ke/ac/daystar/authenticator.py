"""
DaystarAuthenticator:

Authentication strategy for daystar university student portal
"""

import asyncio
from datetime import datetime, timedelta
import json
import aiohttp
from typing import Any, Dict, override
from base.authenticator import BaseAuthenticator
from base.data_models import (
    AuthCredentials,
    AuthMethodType,
    AuthenticationResult,
    SessionToken,
)
from base.exeptions import FeatureNotSupportedException


class DaystarAuthenticator(BaseAuthenticator):

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.base_url = config.get("BASE_URL", "http://student.daystar.ac.ke")
        self.login_endpoint = config.get("LOGIN_ENDPOINT", "/Login/LoginUser")
        self.debug_log: bool = config.get("debug_log", False)
        self.timeout = config.get("timeout", 30.0)
        self._cookies: Dict[str, str] = {}

    @property
    def auth_method_type(self) -> AuthMethodType:
        return AuthMethodType.FORM_BASED

    async def authenticate(self, credentials: AuthCredentials) -> AuthenticationResult:
        """
        Authenticate with Daystar portal using username and password.

        - POST to /Login/LoginUser
        - JSON body with Username and Password
        - Manually extract and save cookies from Set-Cookie header
        - Check response body for success field

        Args:
            credentials: Contains username and password

        Returns:
            AuthenticationResult with session token if successful
        """

        login_url = f"{self.base_url}{self.login_endpoint}"

        request_body = {
            "username": credentials.username,
            "password": credentials.password,
        }

        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.client.ClientTimeout(total=30.0)
            ) as session:
                async with session.post(
                    login_url,
                    json=request_body,  # Send as JSON
                    headers={"Content-Type": "application/json"},
                ) as response:

                    # Check status code
                    if response.status != 200:
                        return AuthenticationResult(
                            success=False,
                            error_message=f"Server responded with status code {response.status}",
                        )

                    # Extract and save cookies from Set-Cookie header
                    # This matches the Dart manual cookie saving logic
                    set_cookie_headers = response.headers.getall("Set-Cookie", [])

                    if set_cookie_headers:
                        self._cookies = self._parse_cookies(set_cookie_headers)

                        if self.debug_log:
                            print(
                                f"Successfully saved cookies: {list(self._cookies.keys())}"
                            )

                    # Parse response body
                    try:
                        body = await response.json()
                    except json.JSONDecodeError:
                        body = await response.text()
                        return AuthenticationResult(
                            success=False,
                            error_message="Invalid JSON response from server",
                        )

                    # Check for success field in response (matches Dart logic)
                    if isinstance(body, dict) and body.get("success") is True:
                        session_token = SessionToken(
                            access_token=self._get_primary_session_cookie(),
                            token_type="Cookie",
                            expires_at=datetime.now() + timedelta(minutes=30),
                            session_data={"cookies": self._cookies},
                        )

                        return AuthenticationResult(
                            success=True, session_token=session_token
                        )
                    else:
                        # Extract error message from response
                        message = (
                            body.get("message", "Invalid credentials")
                            if isinstance(body, dict)
                            else "Authentication failed"
                        )
                        return AuthenticationResult(
                            success=False, error_message=message
                        )

        except aiohttp.ClientConnectionError as e:
            # Network connection errors (matches Dart DioException handling)
            if self.debug_log:
                print(f"Network connection error: {e}")
            return AuthenticationResult(
                success=False, error_message=f"Network connection error: {str(e)}"
            )

        except aiohttp.ClientResponseError as e:
            if e.status in [401, 403]:
                return AuthenticationResult(
                    success=False,
                    error_message=f"Authentication failed: Server responded with status code {e.status}",
                )
            return AuthenticationResult(
                success=False, error_message=f"Server error: {e.message}"
            )

        except asyncio.TimeoutError:
            # Timeout errors
            return AuthenticationResult(
                success=False,
                error_message="Request timeout: Server took too long to respond",
            )

        except Exception as e:
            # Unknown errors
            if self.debug_log:
                print(f"Unknown error during authentication: {e}")
            return AuthenticationResult(
                success=False, error_message=f"An unexpected error occurred: {str(e)}"
            )

    def _parse_cookies(self, set_cookie_headers: list) -> Dict[str, str]:
        """
        Parse Set-Cookie headers into a dictionary.

        Matches Dart logic:
        setCookieHeaders.map((str) => str.split(';').first)
                       .map((str) => Cookie.fromSetCookieValue(str))

        Args:
            set_cookie_headers: List of Set-Cookie header values

        Returns:
            Dictionary of cookie name -> value
        """
        cookies = {}

        for header in set_cookie_headers:
            # Split on semicolon to get the cookie value part
            cookie_part = header.split(";")[0]

            # Parse cookie name and value
            if "=" in cookie_part:
                name, value = cookie_part.split("=", 1)
                cookies[name.strip()] = value.strip()

        return cookies

    def _get_primary_session_cookie(self) -> str:
        """
        Get the primary session cookie value.
        Common names: PHPSESSID, ASP.NET_SessionId, JSESSIONID

        Returns:
            Cookie value or empty string
        """
        # Try common session cookie names
        for cookie_name in [
            "ASP.NET_SessionId",
            "PHPSESSID",
            "JSESSIONID",
            ".AspNetCore.Session",
        ]:
            if cookie_name in self._cookies:
                return self._cookies[cookie_name]

        # Return first cookie if no standard session cookie found
        if self._cookies:
            return list(self._cookies.values())[0]

        return ""

    async def refresh_session(
        self, session_token: SessionToken
    ) -> AuthenticationResult:
        raise FeatureNotSupportedException()

    async def validate_session(self, session_token: SessionToken) -> bool:
        return False

    async def logout(self, session_token: SessionToken) -> bool:
        return True

    async def send_mfa_code(self, credentials: AuthCredentials, method: str) -> bool:
        """Daystar university does not support this feature"""
        raise FeatureNotSupportedException()

    async def verify_mfa_code(
        self, credentials: AuthCredentials
    ) -> AuthenticationResult:
        """Daystar university does not support this feature"""
        raise FeatureNotSupportedException()
