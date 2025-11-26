import os


def create_file(path, content):
    """Helper to write files with UTF-8 encoding."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip())
    print(f"Updated: {path}")


def main():
    base_dir = "selenium_framework"

    # 1. NEW: docker-compose.yml
    docker_compose_content = r'''
services:
  selenium-hub:
    image: selenium/hub:4.26.0
    container_name: selenium-hub
    ports:
      - "4444:4444"
      - "4442:4442"
      - "4443:4443"

  chrome-node:
    image: selenium/node-chrome:4.26.0
    shm_size: 2gb
    depends_on:
      - selenium-hub
    environment:
      - SE_EVENT_BUS_HOST=selenium-hub
      - SE_EVENT_BUS_PUBLISH_PORT=4442
      - SE_EVENT_BUS_SUBSCRIBE_PORT=4443

  firefox-node:
    image: selenium/node-firefox:4.26.0
    shm_size: 2gb
    depends_on:
      - selenium-hub
    environment:
      - SE_EVENT_BUS_HOST=selenium-hub
      - SE_EVENT_BUS_PUBLISH_PORT=4442
      - SE_EVENT_BUS_SUBSCRIBE_PORT=4443
'''
    create_file(os.path.join(base_dir, "docker-compose.yml"), docker_compose_content)

    # 2. UPDATE: config.py (Fixed quoting issue)
    config_content = r'''
import os

class Config:
    """
    Centralized configuration for the test framework.
    """
    BASE_URL = "https://www.saucedemo.com"
    DB_NAME = "test_data.db"
    IMPLICIT_WAIT = 0
    EXPLICIT_WAIT = 10
    HEADLESS = False 
    SCREENSHOT_DIR = "screenshots"
    # URL where the Selenium Hub listens (localhost if running Docker locally)
    GRID_URL = "http://localhost:4444/wd/hub"
'''
    create_file(os.path.join(base_dir, "config.py"), config_content)

    # 3. UPDATE: conftest.py (Fixed quoting issue)
    conftest_content = r'''
import pytest
import os
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from db_manager import DBManager
from config import Config

def pytest_addoption(parser):
    """Allows passing command line args."""
    parser.addoption("--browser", action="store", default="chrome", help="Browser to run tests on")
    parser.addoption("--remote", action="store_true", default=False, help="Run on Selenium Grid")

@pytest.fixture(scope="function")
def driver(request):
    browser_name = request.config.getoption("--browser")
    is_remote = request.config.getoption("--remote")

    driver = None
    options = None

    # 1. Define Options based on Browser
    if browser_name == "chrome":
        options = webdriver.ChromeOptions()
        if Config.HEADLESS: options.add_argument("--headless")
    elif browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        if Config.HEADLESS: options.add_argument("--headless")
    elif browser_name == "edge":
        options = webdriver.EdgeOptions()
    else:
        raise ValueError(f"Browser '{browser_name}' not supported")

    # 2. Initialize Driver (Remote vs Local)
    if is_remote:
        print(f"\nConnecting to Selenium Grid at {Config.GRID_URL}...")
        # Important: For Grid, we use webdriver.Remote
        driver = webdriver.Remote(
            command_executor=Config.GRID_URL,
            options=options
        )
    else:
        # Local Execution
        if browser_name == "chrome":
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
        elif browser_name == "firefox":
            service = FirefoxService(GeckoDriverManager().install())
            driver = webdriver.Firefox(service=service)
        elif browser_name == "edge":
            service = EdgeService(EdgeChromiumDriverManager().install())
            driver = webdriver.Edge(service=service)

    driver.maximize_window()
    request.cls.driver = driver
    yield driver
    driver.quit()

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to take a screenshot if a test fails."""
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        driver = getattr(item.cls, "driver", None)
        if driver:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"{item.name}_{timestamp}.png"
            if not os.path.exists(Config.SCREENSHOT_DIR):
                os.makedirs(Config.SCREENSHOT_DIR)

            file_path = os.path.join(Config.SCREENSHOT_DIR, filename)
            try:
                driver.save_screenshot(file_path)
                logging.error(f"Test Failed! Screenshot saved at: {file_path}")
            except Exception as e:
                logging.error(f"Failed to take screenshot: {e}")

@pytest.fixture(scope="session")
def db():
    manager = DBManager()
    yield manager
    manager.close()
'''
    create_file(os.path.join(base_dir, "conftest.py"), conftest_content)

    print("\n" + "=" * 50)
    print("Grid Support Added (Fixed)!")
    print("=" * 50)


if __name__ == "__main__":
    main()