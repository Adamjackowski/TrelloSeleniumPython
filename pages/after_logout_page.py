"""The logged-out landing page shown after a successful logout."""

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.locators import AfterLogoutPageLocators


class AfterLogoutPage(BasePage):
    def is_opened(self) -> bool:
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(AfterLogoutPageLocators.LOGIN_REGISTER_BUTTONS)
        )
        return len(self.elements(*AfterLogoutPageLocators.LOGIN_REGISTER_BUTTONS)) > 0
