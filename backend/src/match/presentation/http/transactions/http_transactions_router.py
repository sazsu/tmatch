from csv import DictReader
from datetime import datetime
from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, Depends, Query, UploadFile
from starlette.status import HTTP_200_OK, HTTP_201_CREATED

from match import Sender
from match.modules.transactions.application.common.application_error import (
    ApplicationError,
    ErrorType,
)
from match.modules.transactions.application.models.pagination import Pagination
from match.modules.transactions.application.models.transaction import Transaction
from match.modules.transactions.application.operations.commands.create_batch_transactions import (  # noqa: E501
    CreateBatchTransactions,
    TransactionRequest,
)
from match.modules.transactions.application.operations.queries.get_transactions import (
    GetTransactions,
)
from match.presentation.http.http_auth_scheme import OAUTH2_SCHEME
from match.presentation.http.http_responses import OkResponse
from match.presentation.http.transactions.http_requests import CreateBatchTransactionsRequest

TRANSACTIONS_ROUTER = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
    dependencies=[Depends(OAUTH2_SCHEME)],
)

MAX_TRANSACTIONS = 1000


@TRANSACTIONS_ROUTER.post(
    "/batch",
    status_code=HTTP_201_CREATED,
    openapi_extra={
        "summary": "Create batch transactions",
        "description": (
            "Persists a batch of transactions in a single request. "
            f"Accepts between 1 and {MAX_TRANSACTIONS} transaction entries. "
            "The entire batch is committed atomically - if any transaction fails validation, none are saved."  # noqa: E501
        ),
        "responses": {
            "201": {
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


_CSV_REQUIRED_FIELDS = {
    "party_rk",
    "transaction_rk",
    "real_transaction_dttm",
    "merchant_type_code",
    "merchant_nm",
    "category_nm",
}


def _parse_csv_transactions(content: str) -> list[TransactionRequest]:
    reader = DictReader(content.splitlines())

    missing = _CSV_REQUIRED_FIELDS - set(reader.fieldnames or [])
    if missing:
        raise ApplicationError(
            message=f"CSV is missing required columns: {sorted(missing)}",
            error_type=ErrorType.VALIDATION_ERROR,
        )

    transactions: list[TransactionRequest] = []
    last_row = -1
    try:
        for i, row in enumerate(reader, start=2):
            last_row = i
            transactions.append(
                TransactionRequest(
                    party_rk=row["party_rk"],
                    transaction_rk=row["transaction_rk"],
                    real_transaction_datetime=datetime.fromisoformat(
                        row["real_transaction_dttm"]
                    ),
                    merchant_type_code=row["merchant_type_code"],
                    merchant=row["merchant_nm"],
                    category=row["category_nm"],
                )
            )
    except (ValueError, KeyError, TypeError) as e:
        raise ApplicationError(
            message=f"Invalid value on row {last_row}: {e}",
            error_type=ErrorType.VALIDATION_ERROR,
        ) from e

    if not transactions:
        raise ApplicationError(
            message="CSV must contain at least 1 transaction",
            error_type=ErrorType.VALIDATION_ERROR,
        )

    if len(transactions) > MAX_TRANSACTIONS:
        raise ApplicationError(
            message=f"CSV must contain at most {MAX_TRANSACTIONS} transactions",
            error_type=ErrorType.VALIDATION_ERROR,
        )

    return transactions


@TRANSACTIONS_ROUTER.post(
    "/batch/csv",
    status_code=HTTP_201_CREATED,
    openapi_extra={
        "summary": "Create batch transactions from CSV",
        "description": (
            "Uploads a CSV file containing a batch of transactions. "
            f"Accepts between 1 and {MAX_TRANSACTIONS} rows. "
            "Required columns: party_rk, transaction_rk, real_transaction_dttm, "
            "merchant_type_code, merchant_nm, category_nm. "
            "The entire batch is committed atomically - if any row fails validation, none are saved."  # noqa: E501
        ),
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "file": {"type": "string", "format": "binary"},
                        },
                        "required": ["file"],
                    }
                }
            },
        },
        "responses": {
            "201": {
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
                            "path": "/v1/transactions/batch/csv",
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
                            "path": "/v1/transactions/batch/csv",
                            "trace_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
                            "timestamp": "2026-03-16T12:00:00+00:00",
                        }
                    }
                },
            },
            "422": {
                "description": "Validation error - wrong content type, missing columns, or invalid row data",  # noqa: E501
                "content": {
                    "application/json": {
                        "example": {
                            "status": 422,
                            "error": {
                                "title": "Invalid value on row 3: time data '...'",
                                "data": None,
                            },
                            "path": "/v1/transactions/batch/csv",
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
                            "path": "/v1/transactions/batch/csv",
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
async def create_batch_transactions_from_csv(
    file: UploadFile,
    sender: FromDishka[Sender],
) -> OkResponse[None]:
    if file.content_type not in ("text/csv", "application/csv"):
        raise ApplicationError(
            message=f"Invalid content type: '{file.content_type}', expected 'text/csv'",
            error_type=ErrorType.VALIDATION_ERROR,
        )

    content = (await file.read()).decode(encoding="utf-8", errors="strict")
    transactions = _parse_csv_transactions(content)
    command = CreateBatchTransactions(transactions=transactions)
    await sender.send(command)
    return OkResponse(status=HTTP_201_CREATED, result=None)


TRANSACTIONS_PER_PAGE = 25


def _get_pagination(
    limit: Annotated[int, Query(ge=1, le=TRANSACTIONS_PER_PAGE)] = TRANSACTIONS_PER_PAGE,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    return Pagination(limit=limit, offset=offset)


@TRANSACTIONS_ROUTER.get(
    "",
    openapi_extra={
        "summary": "Get paginated transactions",
        "description": (
            "Returns a paginated list of transactions for the authenticated user. "
            f"Defaults to {TRANSACTIONS_PER_PAGE} results per page."
        ),
        "responses": {
            "200": {
                "description": "Paginated list of transactions",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 200,
                            "result": [
                                {
                                    "party_rk": "PARTY-001",
                                    "transaction_rk": "TXN-001",
                                    "real_transaction_datetime": "2026-03-16T12:00:00",
                                    "merchant_type_code": "5411",
                                    "merchant": "magnit",
                                    "category": "groceries",
                                }
                            ],
                        }
                    }
                },
            },
            "401": {
                "description": "Unauthenticated - bearer token missing or invalid",
                "content": {
                    "application/json": {
                        "example": {
                            "status": 401,
                            "error": {"title": "Authentication required", "data": None},
                            "path": "/v1/transactions",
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
                            "path": "/v1/transactions",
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
async def get_paginated_transactions(
    pagination: Annotated[Pagination, Depends(_get_pagination)],
    sender: FromDishka[Sender],
) -> OkResponse[list[Transaction]]:
    transactions = await sender.send(GetTransactions(pagination=pagination))
    return OkResponse(status=HTTP_200_OK, result=transactions)
