"""Login flows for Trello via the Atlassian ID provider."""

import os

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from pages.after_logout_page import AfterLogoutPage
from pages.boards_page import BoardsPage
from pages.login_page import LoginPage
from pages.objects.user import User
from pages.welcome_page import WelcomePage

# Trello/Atlassian gates logins from new automation contexts behind an emailed
# one-time code (MFA), which cannot be completed unattended. The authenticated
# happy path is therefore opt-in: set TRELLO_RUN_AUTH=1 and be ready to handle
# the OTP (e.g. a headed run).
requires_auth = pytest.mark.skipif(
    os.environ.get("TRELLO_RUN_AUTH") != "1",
    reason="Authenticated login needs Atlassian email-OTP; set TRELLO_RUN_AUTH=1 to run.",
)


class TestLogin:
    @requires_auth
    @pytest.mark.e2e
    def test_login_success(self, driver: WebDriver, valid_user: User) -> None:
        welcome_page = WelcomePage(driver)
        login_page = LoginPage(driver)
        boards_page = BoardsPage(driver)

        assert welcome_page.is_opened()
        welcome_page.login()
        assert login_page.is_opened()
        assert login_page.login(valid_user)
        assert boards_page.is_opened()

    @requires_auth
    @pytest.mark.e2e
    def test_logout(self, driver: WebDriver, valid_user: User) -> None:
        welcome_page = WelcomePage(driver)
        login_page = LoginPage(driver)
        boards_page = BoardsPage(driver)
        after_logout_page = AfterLogoutPage(driver)

        welcome_page.login()
        login_page.login(valid_user)
        assert boards_page.is_opened()
        boards_page.logout()
        assert after_logout_page.is_opened()

    @pytest.mark.login_failed
    @pytest.mark.parametrize("user_fixture", ["empty_user", "wrong_password_user"])
    def test_login_fail(
        self, driver: WebDriver, request: pytest.FixtureRequest, user_fixture: str
    ) -> None:
        user: User = request.getfixturevalue(user_fixture)
        welcome_page = WelcomePage(driver)
        login_page = LoginPage(driver)

        assert welcome_page.is_opened()
        welcome_page.login()
        assert login_page.is_opened()
        login_page.login(user)
        assert login_page.is_login_failed()
