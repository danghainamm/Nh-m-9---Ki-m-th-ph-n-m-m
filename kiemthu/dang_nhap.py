from common import *

# ============================================================
# KIỂM THỬ ĐĂNG NHẬP - 10 TESTCASE theo báo cáo.
# Tài khoản mẫu lấy từ src/db/init_data.sql: user1/123456 và admin/123456.
# Báo cáo có đề cập admin/Admin@123, nhưng dữ liệu mẫu hiện tại dùng 123456.
# ============================================================
driver, wait = create_driver()

def open_login():
    driver.get(BASE_URL + "/login")
    wait.until(EC.presence_of_element_located((By.ID, "tendangnhap")))

def toggle_user1_status():
    login(driver, wait, "admin", "123456", "qtv")
    driver.get(BASE_URL + "/quanlytaikhoan")
    row = driver.find_element(By.XPATH, "//tr[.//text()[contains(.,'user1')]]")
    row.find_element(By.CSS_SELECTOR, ".dropbtn").click()
    row.find_element(By.XPATH, ".//a[contains(@href,'/quanlytaikhoan/trangthai/')]").click()
    try:
        driver.switch_to.alert.accept()
    except Exception:
        pass
    time.sleep(.4)

def run_test(tc):
    print_header(tc["id"], tc["description"])
    if tc.get("locked_test"):
        # Khóa user1 bằng giao diện admin, kiểm tra đăng nhập bị chặn, sau đó mở khóa lại.
        toggle_user1_status()
        open_login()
        driver.find_element(By.ID, "tendangnhap").send_keys("user1")
        driver.find_element(By.ID, "matkhau").send_keys("123456")
        driver.find_element(By.ID, "vt").send_keys("kh")
        driver.find_element(By.CSS_SELECTOR, "button.btn-login").click()
        time.sleep(.5)
        body = driver.find_element(By.TAG_NAME, "body").text
        passed = "đã bị khóa" in body.lower()
        # Mở khóa lại để không ảnh hưởng các lần chạy sau.
        toggle_user1_status()
        return print_result("Tài khoản đã bị khóa, không cho đăng nhập", body[-180:], passed)
    open_login()
    driver.find_element(By.ID, "tendangnhap").clear()
    driver.find_element(By.ID, "tendangnhap").send_keys(tc["username"])
    driver.find_element(By.ID, "matkhau").clear()
    driver.find_element(By.ID, "matkhau").send_keys(tc["password"])
    driver.find_element(By.ID, "vt").send_keys(tc["role"])
    driver.find_element(By.CSS_SELECTOR, "button.btn-login").click()
    time.sleep(.7)
    body = driver.find_element(By.TAG_NAME, "body").text
    if tc["success"]:
        expected_path = "/qtv/trangchu" if tc["role"] == "qtv" else "/kh/trangchu"
        passed = expected_path in driver.current_url
        return print_result("Đăng nhập thành công: " + expected_path, driver.current_url, passed)
    actual = " ".join(body.split())
    passed = any(x.lower() in actual.lower() for x in tc.get("error_words", ["sai", "đầy đủ", "không hợp lệ"]))
    return print_result(tc["expected"], actual[:200], passed)

test_cases = [
 {"id":"TC1","description":"Đăng nhập khách hàng đúng thông tin","username":"user1","password":"123456","role":"kh","success":True},
 {"id":"TC2","description":"Tên đăng nhập để trống","username":"","password":"123456","role":"kh","success":False,"expected":"Vui lòng nhập đầy đủ thông tin","error_words":["đầy đủ"]},
 {"id":"TC3","description":"Mật khẩu để trống","username":"user1","password":"","role":"kh","success":False,"expected":"Vui lòng nhập đầy đủ thông tin","error_words":["đầy đủ"]},
 {"id":"TC4","description":"Tên đăng nhập không tồn tại","username":"abcxyz","password":"123456","role":"kh","success":False,"expected":"Sai tên đăng nhập hoặc mật khẩu","error_words":["sai tên đăng nhập"]},
 {"id":"TC5","description":"Mật khẩu không đúng","username":"user1","password":"sai123","role":"kh","success":False,"expected":"Sai tên đăng nhập hoặc mật khẩu","error_words":["sai tên đăng nhập"]},
 {"id":"TC6","description":"Tài khoản khách hàng bị khóa không thể đăng nhập","locked_test":True,"username":"user1","password":"123456","role":"kh","success":False,"expected":"Tài khoản đã bị khóa"},
 {"id":"TC7","description":"Quản trị viên đăng nhập đúng thông tin","username":"admin","password":"123456","role":"qtv","success":True},
 {"id":"TC8","description":"Quản trị viên sai mật khẩu","username":"admin","password":"1234567","role":"qtv","success":False,"expected":"Sai tên đăng nhập hoặc mật khẩu","error_words":["sai tên đăng nhập"]},
 {"id":"TC9","description":"Tài khoản không tồn tại","username":"abcxyz","password":"Admin@123","role":"qtv","success":False,"expected":"Sai tên đăng nhập hoặc mật khẩu","error_words":["sai tên đăng nhập"]},
 {"id":"TC10","description":"Tài khoản admin chọn vai trò khách hàng","username":"admin","password":"123456","role":"kh","success":False,"expected":"Sai tên đăng nhập hoặc mật khẩu","error_words":["sai tên đăng nhập"]},
]
run_cases(test_cases, run_test, driver)
