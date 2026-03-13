from typing import Annotated

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Body, Depends, Query
from starlette.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
)

from match import Sender, UserID, UserRole
from match.modules.iam.application.models.filters import SORT, UserFilters
from match.modules.iam.application.models.pagination import Pagination
from match.modules.iam.application.models.user import User
from match.modules.iam.application.operations.commands.create_user import CreateUser
from match.modules.iam.application.operations.commands.update_user import UpdateUser
from match.modules.iam.application.operations.queries.get_all_users import GetAllUsers
from match.modules.iam.application.operations.queries.get_current_user import GetCurrentUser
from match.modules.iam.application.operations.queries.get_user_by_id import GetUseById
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.iam.http_requests import UpdateUserHttpRequest

USERS_ROUTER = APIRouter(
    prefix="/users", tags=["IAM: Users"], dependencies=[Depends(OAUTH2_SCHEME)]
)


@USERS_ROUTER.post("", status_code=HTTP_201_CREATED)
@inject
async def create_user(
    request: Annotated[CreateUser, Body()], sender: FromDishka[Sender]
) -> OkResponse[UserID]:
    user_id: UserID = await sender.send(request=request)
    return OkResponse(status=HTTP_201_CREATED, result=user_id)


@USERS_ROUTER.get("/me", status_code=HTTP_200_OK)
@inject
async def get_current_user(sender: FromDishka[Sender]) -> OkResponse[User]:
    user = await sender.send(GetCurrentUser())
    return OkResponse(status=HTTP_200_OK, result=user)


@USERS_ROUTER.get("", status_code=HTTP_200_OK)
@inject
async def get_all_users(
    sender: FromDishka[Sender],
    sort: Annotated[SORT, Query(alias="sort")],
    offset: Annotated[int, Query(alias="offset", ge=0)] = 0,
    limit: Annotated[int, Query(alias="limit", gt=0, le=1000)] = 100,
    role: Annotated[UserRole | None, Query(alias="role")] = None,
) -> OkResponse[list[User]]:
    pagination = Pagination(limit=limit, offset=offset)
    filters = UserFilters(sort=sort, role=role)
    query = GetAllUsers(pagination=pagination, filters=filters)
    users = await sender.send(query)
    return OkResponse(status=HTTP_200_OK, result=users)


@USERS_ROUTER.get("/{user_id}", status_code=HTTP_200_OK)
@inject
async def get_user_by_id(user_id: UserID, sender: FromDishka[Sender]) -> OkResponse[User]:
    query = GetUseById(id=user_id)
    user = await sender.send(query)
    return OkResponse(status=HTTP_200_OK, result=user)


@USERS_ROUTER.patch("/{user_id}", status_code=HTTP_200_OK)
@inject
async def update_user(
    user_id: UserID,
    request: Annotated[UpdateUserHttpRequest, Body()],
    sender: FromDishka[Sender],
) -> OkResponse[User]:
    command = UpdateUser(id=user_id, role=request.role, password=request.password)
    await sender.send(command)
    return OkResponse(status=HTTP_200_OK, result=None)
