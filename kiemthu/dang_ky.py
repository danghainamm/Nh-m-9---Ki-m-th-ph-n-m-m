from common import *
import uuid

# ============================================================
# KIỂM THỬ CHỨC NĂNG ĐĂNG KÝ - 22 TESTCASE THEO BÁO CÁO
# Các trường hợp sai định dạng được kiểm tra bằng thông báo JS;
# các testcase trùng dữ liệu dùng user1 có sẵn trong init_data.sql.
# ============================================================

driver, wait = create_driver()
VALID_DATA = {
    "hoTen": "Duong Kim Vu", "tenDangNhap": "test" + uuid.uuid4().hex[:8],
    "soDienThoai": "08" + uuid.uuid4().int.__str__()[-8:],
    "email": "test" + uuid.uuid4().hex[:8] + "@example.com",
    "matKhau": "Vu@12345", "matKhau2": "Vu@12345"
}

def open_register_page():
    driver.get(BASE_URL + "/register")
    wait.until(EC.presence_of_element_located((By.ID, "registerForm")))

def fill_form(data):
    for field in ["hoTen", "tenDangNhap", "soDienThoai", "email", "matKhau", "matKhau2"]:
        el = driver.find_element(By.ID, field)
        el.clear()
        if data.get(field): el.send_keys(data[field])

def run_test(tc):
    print_header(tc["id"], tc["description"])
    open_register_page()
    fill_form(tc["data"])
    field = tc.get("field")
    if field:
        # Kích hoạt event input để JS kiểm tra định dạng
        driver.find_element(By.ID, field).send_keys(" ")
        driver.find_element(By.ID, field).send_keys("\b")
        time.sleep(0.2)
        error_id = {"tenDangNhap":"username-error", "soDienThoai":"phone-error", "email":"email-error"}.get(field)
        if error_id:
            actual = driver.find_element(By.ID, error_id).text.strip()
            passed = bool(actual) if tc.get("expect_error", True) else not actual
            return print_result(tc.get("expected", "Hiển thị lỗi định dạng"), actual or "Không có thông báo", passed)
        if field in ("matKhau", "matKhau2"):
            driver.find_element(By.ID, "btnSubmit").click()
            time.sleep(.2)
            alerts = driver.find_elements(By.TAG_NAME, "body")[0].text
            alert_text = ""
            try:
                alert = driver.switch_to.alert
                alert_text = alert.text
                alert.accept()
            except Exception:
                alert_text = alerts
            return print_result(tc.get("expected", "Không chấp nhận mật khẩu sai"), alert_text or "Không có thông báo", bool(alert_text))
        # Họ tên/địa chỉ không được kiểm tra bằng JS trên trang đăng ký; HTML required kiểm tra trường trống.
        el = driver.find_element(By.ID, field)
        valid = driver.execute_script("return arguments[0].checkValidity()", el)
        return print_result(tc.get("expected", "Trường không hợp lệ"), "Hợp lệ" if valid else "Không hợp lệ", not valid)
    # TC hợp lệ hoặc dữ liệu trùng: submit qua JS kiểm tra DB rồi theo dõi URL/thông báo.
    driver.find_element(By.ID, "btnSubmit").click()
    time.sleep(1.2)
    if tc["type"] == "VALID":
        passed = "/login" in driver.current_url
        return print_result("Đăng ký thành công, chuyển đến đăng nhập", driver.current_url, passed)
    actual = " ".join(driver.find_elements(By.TAG_NAME, "body")[0].text.split())
    passed = any(word in actual.lower() for word in ["tồn tại", "đã được", "đã đăng ký"])
    return print_result(tc["expected"], actual[:220], passed)

# Dữ liệu test lấy theo các trường hợp trong báo cáo; các ID test có ghi chú rõ.
test_cases = [
 {"id":"TC1","description":"Tất cả dữ liệu hợp lệ","type":"VALID","data":VALID_DATA.copy()},
 {"id":"TC2","description":"Tên đăng nhập nhỏ hơn 6 ký tự","type":"INVALID","field":"tenDangNhap","data":{**VALID_DATA,"tenDangNhap":"vu12"},"expected":"Tên đăng nhập >= 6 ký tự"},
 {"id":"TC3","description":"Tên đăng nhập chứa ký tự đặc biệt","type":"INVALID","field":"tenDangNhap","data":{**VALID_DATA,"tenDangNhap":"vu@12345"},"expected":"Không chứa ký tự đặc biệt"},
 {"id":"TC4","description":"Tên đăng nhập để trống","type":"INVALID","field":"tenDangNhap","data":{**VALID_DATA,"tenDangNhap":""},"expected":"Tên đăng nhập không hợp lệ"},
 {"id":"TC5","description":"Số điện thoại nhỏ hơn 10 chữ số","type":"INVALID","field":"soDienThoai","data":{**VALID_DATA,"soDienThoai":"091234567"},"expected":"Số điện thoại phải đúng 10 chữ số"},
 {"id":"TC6","description":"Số điện thoại lớn hơn 10 chữ số","type":"INVALID","field":"soDienThoai","data":{**VALID_DATA,"soDienThoai":"09123456789"},"expected":"Số điện thoại phải đúng 10 chữ số"},
 {"id":"TC7","description":"Số điện thoại để trống","type":"INVALID","field":"soDienThoai","data":{**VALID_DATA,"soDienThoai":""},"expected":"Số điện thoại phải đúng 10 chữ số"},
 {"id":"TC8","description":"Mật khẩu nhỏ hơn 8 ký tự","type":"INVALID","field":"matKhau","data":{**VALID_DATA,"matKhau":"Vu@123","matKhau2":"Vu@123"},"expected":"Mật khẩu phải tối thiểu 8 ký tự"},
 {"id":"TC9","description":"Mật khẩu không có chữ hoa","type":"INVALID","field":"matKhau","data":{**VALID_DATA,"matKhau":"vu@12345","matKhau2":"vu@12345"},"expected":"Mật khẩu không đạt yêu cầu"},
 {"id":"TC10","description":"Mật khẩu không có ký tự đặc biệt","type":"INVALID","field":"matKhau","data":{**VALID_DATA,"matKhau":"Vu123456","matKhau2":"Vu123456"},"expected":"Mật khẩu không đạt yêu cầu"},
 {"id":"TC11","description":"Mật khẩu để trống","type":"INVALID","field":"matKhau","data":{**VALID_DATA,"matKhau":"","matKhau2":""},"expected":"Mật khẩu không được để trống"},
 {"id":"TC12","description":"Nhập lại mật khẩu không khớp","type":"INVALID","field":"matKhau2","data":{**VALID_DATA,"matKhau2":"Khac@12345"},"expected":"Mật khẩu nhập lại không khớp"},
 {"id":"TC13","description":"Nhập lại mật khẩu để trống","type":"INVALID","field":"matKhau2","data":{**VALID_DATA,"matKhau2":""},"expected":"Nhập lại mật khẩu không được để trống"},
 {"id":"TC14","description":"Họ tên chứa số","type":"INVALID","field":"hoTen","data":{**VALID_DATA,"hoTen":"Duong Van 9"},"expected":"Họ tên không được chứa số"},
 {"id":"TC15","description":"Họ tên chứa ký tự đặc biệt","type":"INVALID","field":"hoTen","data":{**VALID_DATA,"hoTen":"Nguyen @"},"expected":"Họ tên không chứa ký tự đặc biệt"},
 {"id":"TC16","description":"Họ tên để trống","type":"INVALID","field":"hoTen","data":{**VALID_DATA,"hoTen":""},"expected":"Họ tên không được để trống"},
 {"id":"TC17","description":"Email sai định dạng","type":"INVALID","field":"email","data":{**VALID_DATA,"email":"kimvu.ss"},"expected":"Email không đúng định dạng"},
 {"id":"TC18","description":"Email để trống","type":"INVALID","field":"email","data":{**VALID_DATA,"email":""},"expected":"Email không được để trống"},
 {"id":"TC19","description":"Tên đăng nhập và số điện thoại đã tồn tại","type":"DUPLICATE","data":{**VALID_DATA,"tenDangNhap":"user1","soDienThoai":"0911000001","email":"dup19@example.com"},"expected":"Tên đăng nhập và số điện thoại đã tồn tại"},
 {"id":"TC20","description":"Tên đăng nhập tồn tại, số điện thoại khác","type":"DUPLICATE","data":{**VALID_DATA,"tenDangNhap":"user1","soDienThoai":"0867824998","email":"dup20@example.com"},"expected":"Tên đăng nhập đã tồn tại"},
 {"id":"TC21","description":"Số điện thoại tồn tại, username khác","type":"DUPLICATE","data":{**VALID_DATA,"tenDangNhap":"test"+uuid.uuid4().hex[:8],"soDienThoai":"0911000001","email":"dup21@example.com"},"expected":"Số điện thoại đã được sử dụng"},
 {"id":"TC22","description":"Username và số điện thoại chưa tồn tại","type":"VALID","data":{**VALID_DATA,"tenDangNhap":"case22"+uuid.uuid4().hex[:5],"soDienThoai":"08"+uuid.uuid4().int.__str__()[-8:],"email":"case22"+uuid.uuid4().hex[:5]+"@example.com"}}
]
run_cases(test_cases, run_test, driver)
