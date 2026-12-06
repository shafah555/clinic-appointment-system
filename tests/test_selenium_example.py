import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

@pytest.mark.skipif(os.getenv("RUN_SELENIUM") != "1",
                    reason="Set RUN_SELENIUM=1 to run browser tests.")
def test_home_page_opens_in_chrome():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(os.getenv("APP_URL", "http://127.0.0.1:5000"))
        assert "CarePoint" in driver.title
        assert driver.find_element(By.LINK_TEXT, "Book").is_displayed()
    finally:
        driver.quit()

@pytest.mark.skipif(os.getenv("RUN_SELENIUM") != "1",
                    reason="Set RUN_SELENIUM=1 to run browser tests.")
def test_doctor_search_and_booking_form():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")
    driver = webdriver.Chrome(options=options)
    base_url = os.getenv("APP_URL", "http://127.0.0.1:5000")
    try:
        driver.get(f"{base_url}/doctors")
        search = driver.find_element(By.NAME, "q")
        search.send_keys("Cardiology")
        search.submit()
        WebDriverWait(driver, 10).until(EC.url_contains("/doctors?q=Cardiology"))
        assert "Ayesha" in driver.page_source

        driver.get(f"{base_url}/book")
        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        driver.find_element(By.NAME, "email").send_keys("patient@carepoint.demo")
        driver.find_element(By.NAME, "password").send_keys("demo123")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        WebDriverWait(driver, 10).until(EC.url_contains("/book"))
        assert "Book an appointment" in driver.page_source
        assert "patient@carepoint.demo" in driver.page_source
        assert len(Select(driver.find_element(By.NAME, "doctor_id")).options) > 1
    finally:
        driver.quit()
