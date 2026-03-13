from datetime import datetime, timedelta, timezone
from uuid import UUID

from jwt import decode, encode

from match import UserID, UserRole
from match.modules.iam.application.ports.token_context import TokenContext


class JwtTokenContext(TokenContext):
    def __init__(self, secret: str, algorithm: str) -> None:
        self._secret = secret
        self._algorithm = algorithm

    def create_access_token(self, id: UserID, role: UserRole) -> str:
        expires_in = (datetime.now(tz=timezone.utc) + timedelta(minutes=5)).timestamp()
        return encode(
            payload={"user_id": str(id), "role": role, "exp": expires_in},
            key=self._secret,
            algorithm=self._algorithm,
        )

    def decode_access_token(self, token: str) -> tuple[UserID, UserRole]:
        payload = decode(jwt=token, key=self._secret, algorithms=[self._algorithm])
        return (UserID(UUID(payload["user_id"])), UserRole(payload["role"]))

    def create_refresh_token(self, id: UserID) -> str:
        expires_in = (datetime.now(tz=timezone.utc) + timedelta(days=7)).timestamp()
        return encode(
            payload={"user_id": str(id), "exp": expires_in},
            key=self._secret,
            algorithm=self._algorithm,
        )

    def decode_refresh_token(self, token: str) -> UserID:
        payload = decode(jwt=token, key=self._secret, algorithms=[self._algorithm])
        return UserID(UUID(payload["user_id"]))
