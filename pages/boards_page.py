"""The authenticated Trello boards/home page."""

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.locators import BoardsPageLocators


class BoardsPage(BasePage):
    def is_opened(self) -> bool:
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(BoardsPageLocators.USER_ICON)
        )
        return self.is_element_displayed(*BoardsPageLocators.USER_ICON)

    def logout(self) -> None:
        """Open the member menu and log out."""
        self.click(self.element(*BoardsPageLocators.USER_ICON))
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(BoardsPageLocators.LOGOUT_BUTTON)
        )
        self.click(self.element(*BoardsPageLocators.LOGOUT_BUTTON))
