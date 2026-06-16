"""The Atlassian ID login screen used by Trello."""

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.locators import LoginPageLocators
from pages.objects.user import User


class LoginPage(BasePage):
    def is_opened(self) -> bool:
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(LoginPageLocators.EMAIL_INPUT)
        )
        return self.is_element_displayed(*LoginPageLocators.EMAIL_INPUT)

    def fill_fields(self, user: User) -> bool:
        """Enter the email, advance, then enter the password if prompted.

        Returns whether the visible fields hold the expected values (so the
        caller gets real state instead of an unconditional ``True``). With
        empty/invalid credentials Atlassian rejects the email step and never
        reveals the password field; that is reflected in the return value.
        """
        self.type(self.element(*LoginPageLocators.EMAIL_INPUT), user.email)
        self.click(self.element(*LoginPageLocators.LOGIN_BUTTON))
        if self._password_step_visible():
            self.type(self.element(*LoginPageLocators.PASSWORD_INPUT), user.password)
        return self.check_filled_fields(user)

    def login(self, user: User) -> bool:
        """Fill the form and submit. Returns whether the form was filled."""
        fields_ready = self.fill_fields(user)
        self.click(self.element(*LoginPageLocators.LOGIN_BUTTON))
        return fields_ready

    def check_filled_fields(self, user: User) -> bool:
        email_ok = self.check_input_value(self.element(*LoginPageLocators.EMAIL_INPUT), user.email)
        if not self._password_step_visible():
            return email_ok
        password_ok = self.check_input_value(
            self.element(*LoginPageLocators.PASSWORD_INPUT), user.password
        )
        return email_ok and password_ok

    def is_error_message(self) -> bool:
        try:
            WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located(LoginPageLocators.ERROR_MESSAGE)
            )
        except TimeoutException:
            return False
        return self.is_element_displayed(*LoginPageLocators.ERROR_MESSAGE)

    def is_login_failed(self) -> bool:
        """True when the login screen is still shown with an error message."""
        return self.is_opened() and self.is_error_message()

    def _password_step_visible(self) -> bool:
        try:
            WebDriverWait(self.driver, 5).until(
                EC.visibility_of_element_located(LoginPageLocators.PASSWORD_INPUT)
            )
        except TimeoutException:
            return False
        return True
