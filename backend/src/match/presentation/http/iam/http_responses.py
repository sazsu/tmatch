from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class LoginUserResponse:
    access_token: str
    refresh_token: str


@dataclass(slots=True, frozen=True)
class GetAccessTokenResponse:
    access_token: str
