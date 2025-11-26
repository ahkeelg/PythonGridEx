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