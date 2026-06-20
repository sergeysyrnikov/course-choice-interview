import pytest
from fastapi import HTTPException

from app.interfaces.api.dependencies.api_key import verify_api_key


@pytest.mark.asyncio
async def test_verify_api_key_accepts_valid_key(mocker) -> None:
    mocker.patch(
        "app.interfaces.api.dependencies.api_key._expected_api_key",
        return_value="secret-key",
    )

    await verify_api_key(x_api_key="secret-key")


@pytest.mark.asyncio
async def test_verify_api_key_rejects_invalid_key(mocker) -> None:
    mocker.patch(
        "app.interfaces.api.dependencies.api_key._expected_api_key",
        return_value="secret-key",
    )

    with pytest.raises(HTTPException) as error:
        await verify_api_key(x_api_key="wrong-key")

    assert error.value.status_code == 401


@pytest.mark.asyncio
async def test_verify_api_key_skips_check_when_key_not_configured(mocker) -> None:
    mocker.patch(
        "app.interfaces.api.dependencies.api_key._expected_api_key",
        return_value="",
    )

    await verify_api_key(x_api_key=None)
