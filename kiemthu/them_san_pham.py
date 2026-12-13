from common import *
import uuid

# ============================================================
# KIỂM THỬ THÊM SẢN PHẨM - TC1..TC4 PHÂN VÙNG TƯƠNG ĐƯƠNG,
# TC16..TC19 BẢNG QUYẾT ĐỊNH TRONG BÁO CÁO.
# ============================================================
driver, wait = create_driver()

def open_product_form():
    login(driver, wait, "admin", "123456", "qtv")
    driver.get(BASE_URL + "/quanlysanpham/create")
    wait.until(EC.presence_of_element_located((By.ID, "maSanPham")))

def fill_product(data):
    for field, value in data.items():
        el = driver.find_element(By.ID, field)
        if field == "maDanhMuc" and value == "NOT_EXIST":
            driver.execute_script("const s=arguments[0]; const o=document.createElement('option'); o.value='NOT_EXIST'; o.text='Danh muc khong ton tai'; s.add(o); s.value='NOT_EXIST';", el)
        elif el.tag_name == "select":
            el.send_keys(value)
        else:
            el.clear()
            if value != "": el.send_keys(str(value))

def run_test(tc):
    print_header(tc["id"], tc["description"])
    open_product_form()
    fill_product(tc["data"])
    if tc.get("check_only"):
        field = driver.find_element(By.ID, tc["check_only"])
        valid = driver.execute_script("return arguments[0].checkValidity()", field)
        return print_result(tc["expected"], "Hợp lệ" if valid else "Không hợp lệ", not valid)
    driver.find_element(By.CSS_SELECTOR, "form button[type='submit']").click()
    time.sleep(1)
    body = driver.find_element(By.TAG_NAME, "body").text
    current = driver.current_url
    if tc["expect_success"]:
        passed = "/quanlysanpham/create" not in current and "Thêm sản phẩm mới" not in body
        return print_result("Thêm sản phẩm thành công", current, passed)
    passed = ("đã tồn tại" in body.lower() or "không tồn tại" in body.lower() or "lỗi" in body.lower() or "/quanlysanpham/create" in current)
    return print_result(tc["expected"], " ".join(body.split())[:250], passed)

# Mã sản phẩm SPA01 có thể đã tồn tại theo dữ liệu mẫu; các testcase thêm mới dùng mã ngẫu nhiên.
base = {"maSanPham":"TMP"+uuid.uuid4().hex[:6].upper(), "tenSanPham":"Laptop Selenium Test", "thuonghieu":"Dell", "tinhTrang":"Mới", "soLuongTon":"10", "giaBan":"15000000", "moTa":"San pham kiem thu", "anhMinhHoaSP":"", "maDanhMuc":"DM03", "cpu":"Intel Core i5", "ram":"16GB"}
test_cases = [
 {"id":"TC1","description":"Thêm sản phẩm với dữ liệu hợp lệ","data":base.copy(),"expect_success":True},
 {"id":"TC2","description":"Mã sản phẩm để trống","data":{**base,"maSanPham":""},"check_only":"maSanPham","expected":"Không cho phép mã sản phẩm trống","expect_success":False},
 {"id":"TC3","description":"Danh mục chưa chọn","data":{**base,"maDanhMuc":""},"check_only":"maDanhMuc","expected":"Không cho phép bỏ trống danh mục","expect_success":False},
 {"id":"TC4","description":"Số lượng tồn âm","data":{**base,"soLuongTon":"-1"},"check_only":"soLuongTon","expected":"Số lượng tồn không được âm","expect_success":False},
 {"id":"TC16","description":"Mã sản phẩm SPA01 trùng và danh mục không tồn tại","data":{**base,"maSanPham":"SPA01","maDanhMuc":""},"expect_success":False,"expected":"Sản phẩm bị trùng hoặc danh mục không tồn tại"},
 {"id":"TC17","description":"Mã sản phẩm đã tồn tại","data":{**base,"maSanPham":"SPA01","maDanhMuc":"DM03"},"expect_success":False,"expected":"Mã sản phẩm đã tồn tại"},
 {"id":"TC18","description":"Danh mục không tồn tại","data":{**base,"maSanPham":"TMP18"+uuid.uuid4().hex[:3].upper(),"maDanhMuc":"NOT_EXIST"},"expect_success":False,"expected":"Danh mục không tồn tại"},
 {"id":"TC19","description":"Mã sản phẩm mới và danh mục Laptop AI hợp lệ","data":{**base,"maSanPham":"TMP19"+uuid.uuid4().hex[:4].upper(),"maDanhMuc":"DM03"},"expect_success":True},
]
run_cases(test_cases, run_test, driver)
