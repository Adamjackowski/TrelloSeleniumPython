"""Centralised selectors.

Prefer stable attributes (``name``, element ``id``, ``data-testid``, roles)
over hashed/generated CSS classes, which Trello and Atlassian rotate
frequently. Each locator is a ``(By, value)`` tuple, ready to splat into the
``BasePage`` helpers (e.g. ``self.element(*LoginPageLocators.EMAIL_INPUT)``).
"""

from selenium.webdriver.common.by import By


class WelcomePageLocators:
    # The Trello marketing page rotates hashed button classes; target the
    # stable login link via its href instead.
    LOGIN_BUTTON = (By.CSS_SELECTOR, "a[href*='login']")


class LoginPageLocators:
    # Login is delegated to Atlassian ID. The email field id is
    # ``username-uid<N>`` (the uid rotates), so target the stable ``name``.
    EMAIL_INPUT = (By.NAME, "username")
    PASSWORD_INPUT = (By.ID, "password")
    # Atlassian renders a single submit button for both the email and password
    # steps.
    LOGIN_BUTTON = (By.ID, "login-submit")
    # Error element id is ``username-uid<N>-error`` -- match the stable suffix.
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[id$='-error']")
    DISMISS_2FA = (By.ID, "mfa-promote-dismiss")


class BoardsPageLocators:
    # Stable ``data-testid`` attributes survive Trello's class rotation.
    USER_ICON = (By.CSS_SELECTOR, "[data-testid='header-member-menu-button']")
    BOARDS_SECTION = (By.CSS_SELECTOR, "[data-testid='home-left-sidebar']")
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "[data-testid='account-menu-logout']")
    # Trello's logout redirects to the Atlassian ID logout-confirmation screen.
    LOGOUT_BUTTON_ATLASSIAN = (By.ID, "logout-submit")


class AfterLogoutPageLocators:
    LOGIN_REGISTER_BUTTONS = (By.CSS_SELECTOR, "a[href*='login'], a[href*='signup']")
