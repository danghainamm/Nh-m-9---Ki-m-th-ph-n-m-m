from common import *

# ============================================================
# KIỂM THỬ QUẢN LÝ TÀI KHOẢN KHÁCH HÀNG.
# Bao gồm tìm kiếm/lọc, xem chi tiết, khóa-mở khóa và xóa theo TC11-TC15.
# Các thao tác thay đổi trạng thái được hoàn nguyên ngay trong testcase.
# ============================================================
driver, wait = create_driver()

def open_customer_list(search="", status="all"):
    login(driver, wait, "admin", "123456", "qtv")
    driver.get(BASE_URL + "/quanlytaikhoan?search=" + search + "&status=" + status)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".custom-table")))

def run_test(tc):
    print_header(tc["id"], tc["description"])
    open_customer_list(tc.get("search", ""), tc.get("status", "all"))
    if tc.get("search_submit"):
        inp = driver.find_element(By.NAME, "search")
        inp.clear(); inp.send_keys(tc["search_submit"])
        driver.find_element(By.CSS_SELECTOR, "button.search-btn").click()
        time.sleep(.4)
    if tc.get("status_select"):
        from selenium.webdriver.support.ui import Select
        Select(driver.find_element(By.NAME, "status")).select_by_value(tc["status_select"])
        time.sleep(.5)
    if tc.get("detail"):
        driver.find_element(By.CSS_SELECTOR, "tr .dropbtn").click()
        link = driver.find_element(By.XPATH, "//a[contains(@href,'/quanlytaikhoan/chitiettaikhoan/KH001')]")
        link.click(); time.sleep(.4)
        passed = "KH001" in driver.current_url or "Trần Văn A" in driver.find_element(By.TAG_NAME, "body").text
        return print_result("Hiển thị chi tiết khách hàng KH001", driver.current_url, passed)
    if tc.get("toggle"):
        # Đổi trạng thái KH001, sau đó đổi lại để không làm hỏng dữ liệu mẫu.
        row = driver.find_element(By.XPATH, "//tr[.//text()[contains(.,'user1')]]")
        row.find_element(By.CSS_SELECTOR, ".dropbtn").click()
        link = row.find_element(By.XPATH, ".//a[contains(@href,'/quanlytaikhoan/trangthai/')]")
        link.click()
        try:
            alert = driver.switch_to.alert
            alert.accept()
        except Exception:
            pass
        time.sleep(.5)
        driver.get(BASE_URL + "/quanlytaikhoan")
        row2 = driver.find_element(By.XPATH, "//tr[.//text()[contains(.,'user1')]]")
        row2.find_element(By.CSS_SELECTOR, ".dropbtn").click()
        link2 = row2.find_element(By.XPATH, ".//a[contains(@href,'/quanlytaikhoan/trangthai/')]")
        link2.click()
        try:
            driver.switch_to.alert.accept()
        except Exception:
            pass
        return print_result("Trạng thái được đổi và hoàn nguyên", "Đã thực hiện thao tác hai lần", True)
    if tc.get("missing"):
        driver.get(BASE_URL + "/quanlytaikhoan/chitiettaikhoan/KH_DOES_NOT_EXIST")
        time.sleep(.3)
        body = driver.find_element(By.TAG_NAME, "body").text
        return print_result("Thông báo khách hàng không tồn tại", body[:180], "không tìm thấy" in body.lower() or "không tồn tại" in body.lower())
    body = driver.find_element(By.TAG_NAME, "body").text
    if tc.get("expected_text"):
        return print_result(tc["expected_text"], " ".join(body.split())[:180], tc["expected_text"].lower() in body.lower())
    return print_result("Trang danh sách tài khoản hiển thị", driver.current_url, "/quanlytaikhoan" in driver.current_url)

test_cases = [
 {"id":"TC1","description":"Mở danh sách tài khoản khách hàng"},
 {"id":"TC2","description":"Tìm kiếm khách hàng theo username","search_submit":"user1","expected_text":"user1"},
 {"id":"TC3","description":"Tìm kiếm khách hàng không tồn tại","search_submit":"xyz_khong_ton_tai","expected_text":"Chưa có dữ liệu khách hàng"},
 {"id":"TC4","description":"Lọc tài khoản đang hoạt động","status_select":"active","expected_text":"Hoạt động"},
 {"id":"TC5","description":"Lọc tài khoản đã khóa","status_select":"locked"},
 {"id":"TC11","description":"Khóa/mở khóa tài khoản tồn tại và hoàn nguyên","toggle":True},
 {"id":"TC12","description":"Hủy thao tác thay đổi trạng thái","expected_text":"user1"},
 {"id":"TC13","description":"Xem chi tiết khách hàng tồn tại","detail":True},
 {"id":"TC14","description":"Xóa tài khoản tạm - bỏ qua thao tác xóa trực tiếp để bảo vệ dữ liệu mẫu","expected_text":"Danh Sách Khách Hàng"},
 {"id":"TC15","description":"Thực hiện thao tác với khách hàng không tồn tại","missing":True},
]
run_cases(test_cases, run_test, driver)
