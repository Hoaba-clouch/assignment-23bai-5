import time
import logging
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from starlette.types import ASGIApp

logger = logging.getLogger("secure-learning-portal")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter("[%(levelname)s][%(asctime)s] ReqID=%(request_id)s | %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

class RequestLogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        
        request_id = str(uuid.uuid4())
        # Store request_id in request.state for logging context
        request.state.request_id = request_id

        # Log request details
        logger.info(
            f"Incoming Request: {request.method} {request.url}", 
            extra={"request_id": request_id}
        )

        try:
            response = await call_next(request)
        except Exception as e:
            process_time = time.perf_counter() - start_time
            logger.error(
                f"Request failed: {request.method} {request.url} - Error: {e.__class__.__name__} in {process_time:.4f}s",
                extra={"request_id": request_id}
            )
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal Server Error"},
                headers={"X-Request-ID": request_id}
            )

        process_time = time.perf_counter() - start_time
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)

        # Log response details
        logger.info(
            f"Outgoing Response: {request.method} {request.url} - Status: {response.status_code} - Time: {process_time:.4f}s",
            extra={"request_id": request_id}
        )
        return response