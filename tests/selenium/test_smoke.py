"""Critical user-journey checks. A failed assertion blocks promotion."""

import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def _wait_for(driver, by, value):
    return WebDriverWait(driver, 10).until(EC.presence_of_element_located((by, value)))


def test_home_page_loads_with_seed_items(driver, base_url):
    driver.get(base_url + "/")
    items = driver.find_elements(By.CSS_SELECTOR, "[data-testid='item']")
    assert len(items) >= 1
    assert "CanaryLoop" in driver.title


def test_add_and_delete_item_journey(driver, base_url):
    driver.get(base_url + "/")
    name = f"e2e-{uuid.uuid4().hex[:8]}"

    driver.find_element(By.ID, "item-name").send_keys(name)
    driver.find_element(By.CSS_SELECTOR, "#item-channel option[value='canary'], #item-channel").click()
    driver.find_element(By.ID, "add-btn").click()

    WebDriverWait(driver, 10).until(
        lambda d: name in d.find_element(By.ID, "item-list").text
    )

    # Delete the item we just created via its row button.
    rows = driver.find_elements(By.CSS_SELECTOR, "[data-testid='item']")
    for row in rows:
        if name in row.text:
            row.find_element(By.CSS_SELECTOR, ".delete-btn").click()
            break
    WebDriverWait(driver, 10).until(lambda d: name not in d.find_element(By.ID, "item-list").text)


def test_health_and_version_pages(driver, base_url):
    driver.get(base_url + "/healthz")
    body = driver.find_element(By.TAG_NAME, "pre").text
    assert '"status": "ok"' in body or "ok" in body

    driver.get(base_url + "/version")
    assert "version" in driver.find_element(By.TAG_NAME, "pre").text
