from typing import Any, Literal
from fastapi.responses import JSONResponse

from app.models.model import ResponseAPI


def create_json_responses(
    payload: ResponseAPI[Any],
    mode: Literal["json", "python"] = "json",
) -> JSONResponse:
    return JSONResponse(
        status_code=payload.status,
        content=payload.model_dump(mode=mode),
    )
