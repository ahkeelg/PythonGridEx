import pytest
import logging
from pages import LoginPage
from config import Config

# Configure logger
logger = logging.getLogger(__name__)

class TestSauceDemoE2E:
    '''
    End-to-End Test Suite for SauceDemo.
    Demonstrates Data-Driven Testing using SQL.
    '''

    def test_valid_login_from_db(self, driver, db):
        '''
        TC-01: Verify login with valid credentials fetched from DB.
        '''
        # 1. Arrange: Fetch test data from SQL
        user_data = db.get_test_user('standard_user')
        assert user_data is not None, "Test data not found in DB!"
        username, password = user_data

        logger.info(f"Starting Test TC-01 with user: {username}")

        # 2. Act: Perform Login
        driver.get(Config.BASE_URL)
        login_page = LoginPage(driver)
        login_page.login(username, password)

        # 3. Assert: Verify Login Success
        is_success = login_page.is_login_successful()

        # 4. Log Result to DB
        status = "PASS" if is_success else "FAIL"
        db.log_result("test_valid_login_from_db", status)

        assert is_success, "Login failed for a valid user!"

    def test_invalid_login(self, driver, db):
        '''
        TC-02: Verify error message for locked out user.
        '''
        # 1. Arrange: Fetch locked out user from DB
        user_data = db.get_test_user('locked_out_user')
        username, password = user_data

        # 2. Act
        driver.get(Config.BASE_URL)
        login_page = LoginPage(driver)
        login_page.login(username, password)

        # 3. Assert
        error_msg = login_page.get_error_message()
        expected_error = "Epic sadface: Sorry, this user has been locked out."

        # 4. Log Result
        status = "PASS" if expected_error in error_msg else "FAIL"
        db.log_result("test_invalid_login", status)

        assert expected_error in error_msg