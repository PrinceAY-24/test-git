import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.errors import (
    AppError,
    ConflictError,
    InvalidDataError,
    NotFoundError,
    UnavailableError,
)

logger = logging.getLogger("telemetry.errors")

# The domain says WHAT happened. This table decides HOW it is said over HTTP.
STATUS_BY_CATEGORY = [
    (NotFoundError, 404),
    (ConflictError, 409),
    (InvalidDataError, 422),
    (UnavailableError, 503),
]

CODE_BY_STATUS = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "payload_too_large",
    415: "unsupported_media_type",
    422: "unprocessable",
    429: "too_many_requests",
}


def status_for(error):
    for category, status_code in STATUS_BY_CATEGORY:
        if isinstance(error, category):
            return status_code
    return 500


def get_request_id(request):
    return getattr(request.state, "request_id", None)


def error_response(request, status_code, code, message, details=None, headers=None):
    request_id = get_request_id(request)

    body = {
        "error": {
            "code": code,
            "message": message,
            "status": status_code,
            "request_id": request_id,
        }
    }
    if details:
        body["error"]["details"] = details

    response_headers = dict(headers or {})
    if request_id:
        response_headers["X-Request-ID"] = request_id

    return JSONResponse(status_code=status_code, content=body, headers=response_headers)


async def app_error_handler(request: Request, exc: AppError):
    status_code = status_for(exc)
    level = logging.ERROR if status_code >= 500 else logging.INFO
    logger.log(
        level,
        "[%s] %s %s -> %s %s: %s",
        get_request_id(request),
        request.method,
        request.url.path,
        status_code,
        exc.code,
        exc.message,
    )
    return error_response(
        request, status_code, exc.code, exc.message, exc.details, exc.headers
    )


async def http_error_handler(request: Request, exc: StarletteHTTPException):
    code = CODE_BY_STATUS.get(exc.status_code, "http_error")

    if isinstance(exc.detail, str):
        message, details = exc.detail, None
    else:
        message = "The request could not be completed"
        details = [{"message": str(exc.detail)}]

    level = logging.ERROR if exc.status_code >= 500 else logging.INFO
    logger.log(
        level,
        "[%s] %s %s -> %s %s",
        get_request_id(request),
        request.method,
        request.url.path,
        exc.status_code,
        code,
    )
    return error_response(
        request, exc.status_code, code, message, details, getattr(exc, "headers", None)
    )


async def validation_error_handler(request: Request, exc: RequestValidationError):
    details = [
        {
            "field": ".".join(str(part) for part in problem["loc"]),
            "message": problem["msg"],
            "type": problem["type"],
        }
        for problem in exc.errors()
    ]
    logger.info(
        "[%s] %s %s -> 422 validation_error (%d problem(s))",
        get_request_id(request),
        request.method,
        request.url.path,
        len(details),
    )
    return error_response(
        request, 422, "validation_error", "The request data is invalid", details
    )


async def unhandled_error_handler(request: Request, exc: Exception):
    logger.error(
        "[%s] Unhandled error during %s %s",
        get_request_id(request),
        request.method,
        request.url.path,
        exc_info=exc,
    )
    return error_response(
        request,
        500,
        "internal_error",
        "Something went wrong on our side. Please try again, and quote the "
        "request id if it keeps happening.",
    )


def register_error_handlers(app: FastAPI):
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)