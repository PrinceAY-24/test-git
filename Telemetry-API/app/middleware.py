import re
import uuid

from fastapi import Request

REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,64}")


async def add_request_id(request: Request, call_next):
    supplied = request.headers.get("x-request-id", "")
    if REQUEST_ID_PATTERN.fullmatch(supplied):
        request_id = supplied
    else:
        request_id = uuid.uuid4().hex

    request.state.request_id = request_id

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response