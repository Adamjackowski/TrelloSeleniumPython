"""Thin Selenium WebDriver wrappers shared by every page object."""

from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DEFAULT_TIMEOUT = 10


class BasePage:
    """Base class for all page objects. Wraps a Selenium ``WebDriver``."""

    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver

    def element(self, by: str, value: str, timeout: int = DEFAULT_TIMEOUT) -> WebElement:
        """Wait for an element to be visible, then return it."""
        WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located((by, value)))
        return self.driver.find_element(by, value)

    def elements(self, by: str, value: str) -> list[WebElement]:
        """Return every element matching the locator (no wait)."""
        return self.driver.find_elements(by, value)

    def type(self, element: WebElement, value: str) -> None:
        """Clear a text field and type into it."""
        element.clear()
        element.send_keys(value)

    def click(self, element: WebElement) -> None:
        """Click an element."""
        element.click()

    def get_input_value(self, element: WebElement, timeout: int = DEFAULT_TIMEOUT) -> str | None:
        """Wait until the input has a non-empty ``value``, then return it."""
        WebDriverWait(self.driver, timeout).until(lambda _: element.get_attribute("value") != "")
        return element.get_attribute("value")

    def get_input_empty_value(
        self, element: WebElement, timeout: int = DEFAULT_TIMEOUT
    ) -> str | None:
        """Wait until the input's ``value`` is empty, then return it."""
        WebDriverWait(self.driver, timeout).until(lambda _: element.get_attribute("value") == "")
        return element.get_attribute("value")

    def check_input_value(self, element: WebElement, expected: str) -> bool:
        """True if the input's ``value`` matches ``expected``."""
        if expected == "":
            return self.get_input_empty_value(element) == expected
        return self.get_input_value(element) == expected

    def is_element_displayed(self, by: str, value: str) -> bool:
        """True if the element exists and is displayed, else False."""
        try:
            return self.driver.find_element(by, value).is_displayed()
        except NoSuchElementException:
            return False
