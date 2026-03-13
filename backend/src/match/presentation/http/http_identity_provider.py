import re

from fastapi import Request
from jwt.exceptions import PyJWTError

from match import IdenityProvder, UserID, UserRole
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.application.ports.token_context import TokenContext


class HttpIdentityProvider(IdenityProvder):
    def __init__(self, request: Request, token_context: TokenContext) -> None:
        self._request, self._token_context = request, token_context

    def get_current_user_id(self) -> UserID:
        try:
            token = self.get_access_token()
            if not token:
                message = "Unauthenticated: Missing access token"
                raise ApplicationError(message=message, error_type=ErrorType.UNAUTHENTICATED)

            user_id, _ = self._token_context.decode_access_token(token=token)
        except PyJWTError as e:
            message = "Unauthenticated: Invalid access token"
            raise ApplicationError(
                message=message, error_type=ErrorType.UNAUTHENTICATED
            ) from e
        else:
            return user_id

    def get_current_user_role(self) -> UserRole:
        try:
            token = self.get_access_token()
            if not token:
                message = "Unauthenticated: Missing access token"
                raise ApplicationError(message=message, error_type=ErrorType.UNAUTHENTICATED)

            _, role = self._token_context.decode_access_token(token=token)
        except PyJWTError as e:
            message = "Unauthenticated: Invalid access token"
            raise ApplicationError(
                message=message, error_type=ErrorType.UNAUTHENTICATED
            ) from e
        else:
            return role

    def require_authentication(self) -> None:
        token = self.get_access_token()
        if not token:
            message = "Unathenticated: Missing access token"
            raise ApplicationError(message=message, error_type=ErrorType.UNAUTHENTICATED)

        try:
            self._token_context.decode_access_token(token=token)
        except PyJWTError as e:
            message = "Unauthenticated: Invalid access token"
            raise ApplicationError(
                message=message, error_type=ErrorType.UNAUTHENTICATED
            ) from e

    def get_access_token(self) -> str | None:
        auth_header = self._request.headers.get("Authorization")
        if not auth_header:
            return None

        match = re.match(r"^[Bb]earer\s+(.+)$", auth_header)
        return match.group(1) if match else None
