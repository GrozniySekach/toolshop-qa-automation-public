from http import HTTPStatus

import pytest
from pydantic import BaseModel, ValidationError
from requests import Response


def expect_json[ModelT: BaseModel](
    response: Response, expected_status: HTTPStatus, model: type[ModelT]
) -> ModelT:
    status = response.status_code
    assert status == expected_status, f"Expected HTTP {expected_status.value}, got {status}"
    media_type = response.headers.get("Content-Type", "").partition(";")[0].strip().lower()
    if media_type != "application/json":
        pytest.fail("The response did not declare application/json", pytrace=False)
    try:
        return model.model_validate_json(response.content)
    except ValidationError as error:
        details = [
            f"{'.'.join(map(str, issue['loc'])) or '<body>'} ({issue['type']})"
            for issue in error.errors(
                include_url=False, include_context=False, include_input=False
            )
        ]
    pytest.fail(f"{model.__name__} schema mismatch: {', '.join(details)}", pytrace=False)
