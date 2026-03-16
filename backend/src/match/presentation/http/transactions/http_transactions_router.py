from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Depends
from starlette.status import HTTP_201_CREATED

from match import Sender
from match.modules.transactions.application.operations.create_batch_transactions import (
    CreateBatchTransactions,
)
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.transactions.http_requests import CreateBatchTransactionsRequest

TRANSACTIONS_ROUTER = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)


@TRANSACTIONS_ROUTER.post(
    "/batch",
    openapi_extra={
        "summary": "Create batch transactions",
        "description": (
            "Persists a batch of transactions in a single request. "
            "Accepts between 1 and 1000 transaction entries. "
            "The entire batch is committed atomically - if any transaction fails validation, none are saved."  # noqa: E501
        ),
        "responses": {
            "200": {
                "description": "Batch created successfully",
                "content": {"application/json": {"example": {"status": 201, "result": None}}},
            },
            "401": {
                "description": "Unauthenticated - bearer token missing or invalid",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 401,
                            "error": {"title": "Authentication required", "data": None},
                            "path": "/v1/transactions/batch",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "404": {
                "description": "A referenced resource was not found",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 404,
                            "error": {"title": "Resource not found", "data": None},
                            "path": "/v1/transactions/batch",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "409": {
                "description": "One or more transactions already exist",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 409,
                            "error": {"title": "Transaction already exists", "data": None},
                            "path": "/v1/transactions/batch",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "422": {
                "description": "Validation error - empty batch or invalid transaction fields",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {
                                "title": "transactions must contain at least 1 item",
                                "data": None,
                            },
                            "path": "/v1/transactions/batch",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "500": {
                "description": "Internal server error",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 500,
                            "error": {"title": "An unexpected error occurred", "data": None},
                            "path": "/v1/transactions/batch",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
        },
    },
)
@inject
async def create_batch_transactions(
    request: CreateBatchTransactionsRequest, sender: FromDishka[Sender]
) -> OkResponse[None]:
    command = CreateBatchTransactions(transactions=request.transactions)
    await sender.send(command)
    return OkResponse(status=HTTP_201_CREATED, result=None)
