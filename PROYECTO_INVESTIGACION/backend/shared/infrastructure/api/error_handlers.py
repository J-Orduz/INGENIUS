from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from backend.shared.domain.errors import DomainError

def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def handle_domain_error(_: Request, error: DomainError):
        return JSONResponse(status_code=400, content={"detail": str(error)})
