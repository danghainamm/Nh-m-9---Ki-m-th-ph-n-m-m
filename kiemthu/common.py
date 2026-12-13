from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
BASE_URL = "http://localhost:8888"
WAIT_TIME = 5


def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # Bỏ comment nếu muốn chạy Chrome không giao diện
    # options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)  # Selenium Manager tự tìm driver
    driver.set_page_load_timeout(25)
    return driver, WebDriverWait(driver, WAIT_TIME)


def login(driver, wait, username="user1", password="123456", role="kh"):
    driver.get(BASE_URL + "/login")
    wait.until(EC.presence_of_element_located((By.ID, "tendangnhap"))).send_keys(username)
    driver.find_element(By.ID, "matkhau").send_keys(password)
    driver.find_element(By.ID, "vt").send_keys(role)
    driver.find_element(By.CSS_SELECTOR, "button.btn-login").click()
    wait.until(lambda d: d.current_url != BASE_URL + "/login" or bool(d.find_elements(By.CSS_SELECTOR, ".error")))
    return driver.current_url


def print_header(test_id, description):
    print("\n" + "=" * 76)
    print(f"{test_id} - {description}")
    print("=" * 76)


def print_result(expected, actual, passed):
    print("Expected :", expected)
    print("Actual   :", actual)
    print("Result   :", "PASS" if passed else "FAIL")
    return "PASS" if passed else "FAIL"


def run_cases(test_cases, run_one, driver):
    results = []
    try:
        for testcase in test_cases:
            try:
                result = run_one(testcase)
            except Exception as exc:
                print("Result   : ERROR")
                print("Error    :", repr(exc))
                result = "ERROR"
            results.append({"id": testcase["id"], "description": testcase["description"], "result": result})
    finally:
        print("\n" + "=" * 86)
        print("                         KẾT QUẢ KIỂM THỬ")
        print("=" * 86)
        for item in results:
            print(f"{item['id']:6} | {item['result']:7} | {item['description']}")
        print("=" * 86)
        print("Tổng số TestCase :", len(results))
        print("PASS              :", sum(x["result"] == "PASS" for x in results))
        print("FAIL              :", sum(x["result"] == "FAIL" for x in results))
        print("ERROR             :", sum(x["result"] == "ERROR" for x in results))
        print("=" * 86)
        driver.quit()
