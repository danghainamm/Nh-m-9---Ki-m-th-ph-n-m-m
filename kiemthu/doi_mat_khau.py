from common import *
import uuid

# ============================================================
# KIỂM THỬ ĐỔI MẬT KHẨU - 4 testcase theo Bảng 4.34.
# Dùng tài khoản kiểm thử mới tạo để không thay đổi mật khẩu user1.
# ============================================================
driver, wait = create_driver()
TEST_USER = "pwtest" + uuid.uuid4().hex[:6]
TEST_PHONE = "08" + str(uuid.uuid4().int)[-8:]
TEST_EMAIL = TEST_USER + "@example.com"
OLD_PASSWORD = "123456"
NEW_PASSWORD = "New@12345"

def create_test_account():
    driver.get(BASE_URL + "/register")
    wait.until(EC.presence_of_element_located((By.ID, "registerForm")))
    data = {"hoTen":"Selenium Test", "tenDangNhap":TEST_USER, "soDienThoai":TEST_PHONE, "email":TEST_EMAIL, "matKhau":OLD_PASSWORD, "matKhau2":OLD_PASSWORD}
    for field, value in data.items():
        el = driver.find_element(By.ID, field); el.clear(); el.send_keys(value)
    driver.find_element(By.ID, "btnSubmit").click()
    time.sleep(1)
    # Nếu JS validation/đăng ký không thành công, testcase sẽ báo lỗi ở bước login.

def open_change_password():
    login(driver, wait, TEST_USER, OLD_PASSWORD if "/kh/doimatkhau" not in driver.current_url else NEW_PASSWORD, "kh")
    driver.get(BASE_URL + "/kh/doimatkhau")
    wait.until(EC.presence_of_element_located((By.ID, "changePasswordForm")))

def run_test(tc):
    print_header(tc["id"], tc["description"])
    # TC1 đổi thành công trước; các TC sau dùng mật khẩu mới hiện tại.
    current = NEW_PASSWORD if tc.get("current_new") else OLD_PASSWORD
    login(driver, wait, TEST_USER, current, "kh")
    driver.get(BASE_URL + "/kh/doimatkhau")
    wait.until(EC.presence_of_element_located((By.ID, "changePasswordForm")))
    driver.find_element(By.ID, "currentPassword").send_keys(tc["current"])
    driver.find_element(By.ID, "newPassword").send_keys(tc["new"])
    driver.find_element(By.ID, "confirmPassword").send_keys(tc["confirm"])
    driver.find_element(By.CSS_SELECTOR, "#changePasswordForm button[type='submit']").click()
    time.sleep(.5)
    body = driver.find_element(By.TAG_NAME, "body").text
    if tc["success"]:
        passed = "Đổi mật khẩu thành công" in body
        return print_result("Đổi mật khẩu thành công", body[-180:], passed)
    passed = tc["expected"].lower() in body.lower()
    return print_result(tc["expected"], body[-220:], passed)

test_cases = [
 {"id":"TC1","description":"Mật khẩu hiện tại đúng, mật khẩu mới hợp lệ và xác nhận khớp","current":OLD_PASSWORD,"new":NEW_PASSWORD,"confirm":NEW_PASSWORD,"success":True},
 {"id":"TC2","description":"Mật khẩu mới và xác nhận không khớp","current":NEW_PASSWORD,"new":"Next@12345","confirm":"Other@12345","current_new":True,"success":False,"expected":"không khớp"},
 {"id":"TC3","description":"Mật khẩu mới không hợp lệ theo regex","current":NEW_PASSWORD,"new":"newpass1","confirm":"newpass1","current_new":True,"success":False,"expected":"Mật khẩu mới phải có ít nhất 8 ký tự"},
 {"id":"TC4","description":"Mật khẩu hiện tại không đúng","current":"Wrong@123","new":"Next@12345","confirm":"Next@12345","current_new":True,"success":False,"expected":"Mật khẩu hiện tại không đúng"},
]
try:
    create_test_account()
    run_cases(test_cases, run_test, driver)
except Exception as exc:
    print("Không thể chạy bộ testcase đổi mật khẩu:", repr(exc))
    driver.quit()
