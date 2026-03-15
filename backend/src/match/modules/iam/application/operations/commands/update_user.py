from dataclasses import dataclass

from match import Commiter, IdenityProvder, Publisher, Request, RequestHandler, UserGender
from match.modules.iam.application.common.application_error import ApplicationError, ErrorType
from match.modules.iam.domain.user_repository import UserRepository


@dataclass(slots=True, frozen=True)
class UpdateUser(Request[None]):
    fullname: str | None
    age: int | None
    interests: list[str]
    city: str | None
    gender: UserGender | None = None


class UpdateUserHandler(RequestHandler[UpdateUser, None]):
    def __init__(
        self,
        commiter: Commiter,
        publisher: Publisher,
        user_repository: UserRepository,
        identity_provider: IdenityProvder,
    ) -> None:
        self._commiter = commiter
        self._publisher = publisher
        self._user_repository = user_repository
        self._identity_provider = identity_provider

    async def handle(self, request: UpdateUser) -> None:
        current_user_id = self._identity_provider.get_current_user_id()
        user = await self._user_repository.find_by_id(id=current_user_id)
        if user is None:
            message = f"User with id: '{current_user_id}' not found"
            raise ApplicationError(message=message, error_type=ErrorType.NOT_FOUND)

        user.change_fullname(fullname=request.fullname)
        user.change_interests(interests=request.interests)
        user.change_age(age=request.age)
        user.change_city(city=request.city)
        user.change_gender(gender=request.gender)

        for user_notification in user.raise_notifications():
            await self._publisher.publish(notification=user_notification)

        await self._commiter.commit()
