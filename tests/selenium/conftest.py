"""Selenium fixtures: headless Chrome against CANARYLOOP_BASE_URL.

CI spins an ephemeral staging service from the just-built image and points
this suite at it; any failure blocks promotion (Jenkins `Selenium Gate`).
"""

import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_URL = os.environ.get("CANARYLOOP_BASE_URL", "http://127.0.0.1:5000")


@pytest.fixture()
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")
    drv = webdriver.Chrome(options=options)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


@pytest.fixture()
def base_url():
    return BASE_URL
