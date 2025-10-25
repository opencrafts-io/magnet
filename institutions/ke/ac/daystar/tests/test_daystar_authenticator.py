import os
import pytest
from dotenv import load_dotenv
from base.exeptions import FeatureNotSupportedException
from institutions.ke.ac.daystar.authenticator import DaystarAuthenticator
from base.data_models import AuthCredentials

load_dotenv()


async def test_daystar_authentication():
    """Tests Daystar university's authenticator"""
    daystar_authenticator: DaystarAuthenticator = DaystarAuthenticator(config={})

    username = os.getenv("KE_AC_DAYSTAR_USERNAME")
    password = os.getenv("KE_AC_DAYSTAR_PASSWORD")

    if not username or not password:
        pytest.fail("KE_AC_DAYSTAR_USERNAME and KE_AC_DAYSTAR_PASSWORD not set in .env")

    result = await daystar_authenticator.authenticate(
        AuthCredentials(username=username, password=password)
    )

    assert result.success == True
    assert result.error_message == None


async def test_daystar_does_not_use_mfa():

    daystar_authenticator: DaystarAuthenticator = DaystarAuthenticator(config={})

    with pytest.raises(FeatureNotSupportedException):
        username = os.getenv("KE_AC_DAYSTAR_USERNAME")
        password = os.getenv("KE_AC_DAYSTAR_PASSWORD")

        if not username or not password:
            pytest.fail(
                "KE_AC_DAYSTAR_USERNAME and KE_AC_DAYSTAR_PASSWORD not set in .env"
            )

        _ = await daystar_authenticator.send_mfa_code(
            AuthCredentials(username=username, password=password), method=""
        )

async def test_daystar_does_not_verify_mfa():

    daystar_authenticator: DaystarAuthenticator = DaystarAuthenticator(config={})

    with pytest.raises(FeatureNotSupportedException):
        username = os.getenv("KE_AC_DAYSTAR_USERNAME")
        password = os.getenv("KE_AC_DAYSTAR_PASSWORD")

        if not username or not password:
            pytest.fail(
                "KE_AC_DAYSTAR_USERNAME and KE_AC_DAYSTAR_PASSWORD not set in .env"
            )

        _ = await daystar_authenticator.verify_mfa_code(
            AuthCredentials(username=username, password=password)
        )
