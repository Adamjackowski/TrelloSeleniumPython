"""The Trello marketing landing page (entry point to login)."""

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.locators import WelcomePageLocators

TRELLO_URL = "https://trello.com"


class WelcomePage(BasePage):
    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)
        self.driver.get(TRELLO_URL)

    def login(self) -> None:
        """Follow the welcome page's login link to the Atlassian ID screen."""
        self.click(self.element(*WelcomePageLocators.LOGIN_BUTTON))

    def open(self) -> bool:
        """Re-open Trello and report whether the welcome page is shown."""
        self.driver.get(TRELLO_URL)
        return self.is_opened()

    def is_opened(self) -> bool:
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(WelcomePageLocators.LOGIN_BUTTON)
        )
        return self.is_element_displayed(*WelcomePageLocators.LOGIN_BUTTON)
