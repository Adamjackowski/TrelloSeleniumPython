"""Shared pytest fixtures for the Selenium Trello suite.

Credentials are resolved once per session from environment variables (used in
CI) or, failing that, ``data/config.json`` (used locally). User objects are
exposed as small factory fixtures so tests stay declarative. The WebDriver is
function-scoped so every test gets a fresh, isolated browser session.
"""

import json
import os
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.remote.webdriver import WebDriver

from pages.objects.user import User

ROOT_DIR = Path(__file__).parent
CONFIG_PATH = ROOT_DIR / "data" / "config.json"
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"

_CREDENTIAL_KEYS = (
    "existing_login",
    "existing_password",
    "not_existing_login",
    "not_existing_password",
)


def _load_credentials() -> dict[str, str]:
    """Load credentials from ``TRELLO_*`` env vars, else ``data/config.json``."""
    env = {key: os.environ.get(f"TRELLO_{key.upper()}") for key in _CREDENTIAL_KEYS}
    if all(env.values()):
        return {key: value for key, value in env.items() if value is not None}
    if CONFIG_PATH.exists():
        with CONFIG_PATH.open(encoding="utf-8") as config_file:
            return json.load(config_file)
    raise RuntimeError(
        "No credentials found. Set TRELLO_* environment variables or create "
        f"{CONFIG_PATH} (copy data/config.example.json and fill it in)."
    )


@pytest.fixture(scope="session")
def credentials() -> dict[str, str]:
    """Resolved credential dictionary for the test session."""
    return _load_credentials()


@pytest.fixture
def valid_user(credentials: dict[str, str]) -> User:
    """A user with valid login credentials."""
    return User(credentials["existing_login"], credentials["existing_password"])


@pytest.fixture
def empty_user() -> User:
    """A user with empty credentials (triggers a validation error)."""
    return User("", "")


@pytest.fixture
def wrong_password_user(credentials: dict[str, str]) -> User:
    """A user with a valid login but an incorrect password."""
    return User(credentials["existing_login"], credentials["not_existing_password"])


def _build_driver() -> WebDriver:
    """Create a Selenium 4 WebDriver (Selenium Manager resolves the binary).

    Browser is selected with ``BROWSER`` (chrome/firefox, default chrome) and
    runs headless when ``HEADLESS`` is set to 1/true/yes.
    """
    browser = os.environ.get("BROWSER", "chrome").lower()
    headless = os.environ.get("HEADLESS", "").lower() in {"1", "true", "yes"}
    if browser == "firefox":
        firefox_options = FirefoxOptions()
        firefox_options.add_argument("-private")
        if headless:
            firefox_options.add_argument("-headless")
        return webdriver.Firefox(service=FirefoxService(), options=firefox_options)
    chrome_options = ChromeOptions()
    chrome_options.add_argument("--incognito")
    if headless:
        chrome_options.add_argument("--headless=new")
    return webdriver.Chrome(service=ChromeService(), options=chrome_options)


@pytest.fixture
def driver(request: pytest.FixtureRequest) -> Iterator[WebDriver]:
    """A fresh, function-scoped WebDriver; screenshots saved on test failure."""
    web_driver = _build_driver()
    web_driver.maximize_window()
    try:
        yield web_driver
    finally:
        report = getattr(request.node, "rep_call", None)
        if report is not None and report.failed:
            SCREENSHOTS_DIR.mkdir(exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot = SCREENSHOTS_DIR / f"{request.node.name}_{timestamp}.png"
            web_driver.save_screenshot(str(screenshot))
        web_driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Stash each phase's report on the item so fixtures can see pass/fail."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
