from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import Config

class BasePage:
    '''Base Page class that all page objects inherit from.
    Contains common wrappers for Selenium methods.'''
    
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)

    def find(self, locator: tuple):
        ''' Wrapper for finding an element with explicit wait. '''
        return self.wait.until(EC.presence_of_element_located(locator))

    def click(self, locator: tuple):
        '''Wrapper for clicking an element.'''
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def enter_text(self, locator: tuple, text: str):
        '''Wrapper for entering text.'''
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.clear()
        element.send_keys(text)

    def get_text(self, locator: tuple) -> str:
        ''' Wrapper for getting text from an element. '''
        return self.wait.until(EC.visibility_of_element_located(locator)).text


class LoginPage(BasePage):
    '''
    Page Object for the SauceDemo Login Page.
    '''
    # Locators
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BTN = (By.ID, "login-button")
    ERROR_MSG = (By.CSS_SELECTOR, "h3[data-test='error']")
    APP_LOGO = (By.CLASS_NAME, "app_logo")

    def login(self, username, password):
        '''Performs the login action.'''
        self.enter_text(self.USERNAME_INPUT, username)
        self.enter_text(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BTN)

    def is_login_successful(self) -> bool:
        '''Checks if the inventory page logo is visible.'''
        try:
            return "Swag Labs" == self.get_text(self.APP_LOGO)
        except:
            return False

    def get_error_message(self) -> str:
        '''Retrieves the login error text.'''
        return self.get_text(self.ERROR_MSG)