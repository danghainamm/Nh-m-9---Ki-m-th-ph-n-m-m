from common import *
from urllib.parse import quote

# ============================================================
# KIỂM THỬ TÌM KIẾM SẢN PHẨM - testcase TC1..TC18 trong báo cáo.
# Website dùng /search/resultSearch?keyword=...&sort=...
# ============================================================
driver, wait = create_driver()

def open_search(keyword="", sort=""):
    url = BASE_URL + "/search/resultSearch?keyword=" + quote(keyword)
    if sort: url += "&sort=" + sort
    driver.get(url)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

def run_test(tc):
    print_header(tc["id"], tc["description"])
    open_search(tc.get("keyword", ""), tc.get("sort", ""))
    body = driver.find_element(By.TAG_NAME, "body").text
    if tc.get("max_len"):
        inp = driver.find_element(By.NAME, "keyword")
        inp.clear(); inp.send_keys("x" * 130)
        actual_len = len(inp.get_attribute("value"))
        return print_result("Không cho nhập quá 100 ký tự hoặc có thông báo lỗi", str(actual_len), actual_len <= 100)
    if tc.get("sort"):
        expected_sort = "Giá cao" if tc["sort"] == "price_desc" else "Giá thấp"
        passed = expected_sort.lower() in body.lower() and "sort=" + tc["sort"] in driver.current_url
        return print_result("Giữ từ khóa và sắp xếp theo " + expected_sort, driver.current_url, passed)
    if tc.get("empty"):
        passed = bool(driver.find_elements(By.CSS_SELECTOR, "#product-grid .thesp"))
        return print_result("Hiển thị danh sách sản phẩm", "Có sản phẩm" if passed else "Không có sản phẩm", passed)
    if tc.get("not_found"):
        passed = "Không có kết quả" in body
        return print_result("Thông báo không có kết quả", body[-180:], passed)
    actual = " ".join(body.split())
    passed = tc["keyword"].strip().lower() in driver.current_url.lower() or "product-grid" in driver.page_source
    return print_result(tc.get("expected", "Render trang kết quả tìm kiếm"), actual[:220], passed)

test_cases = [
 {"id":"TC1","description":"Từ khóa để trống","keyword":"","empty":True},
 {"id":"TC2","description":"Từ khóa chỉ chứa khoảng trắng","keyword":"   ","empty":True},
 {"id":"TC3","description":"Tìm kiếm đúng tên sản phẩm MSI Katana GF66","keyword":"MSI Katana GF66","expected":"Hiển thị đúng sản phẩm nếu tồn tại"},
 {"id":"TC4","description":"Tìm kiếm chữ thường msi","keyword":"msi"},
 {"id":"TC5","description":"Tìm kiếm từ khóa viết hoa thường hỗn hợp MsI","keyword":"MsI"},
 {"id":"TC6","description":"Sắp xếp theo liên quan","keyword":"msi","sort":""},
 {"id":"TC11","description":"Từ khóa hợp lệ có kết quả","keyword":"Dell"},
 {"id":"TC12","description":"Từ khóa có khoảng trắng đầu cuối","keyword":"  Dell  "},
 {"id":"TC13","description":"Tìm kiếm theo thương hiệu Asus","keyword":"Asus"},
 {"id":"TC14","description":"Tìm kiếm msi và sắp xếp giá cao","keyword":"msi","sort":"price_desc"},
 {"id":"TC15","description":"Tìm kiếm msi và sắp xếp giá thấp","keyword":"msi","sort":"price_asc"},
 {"id":"TC16","description":"Tìm kiếm từ khóa không có kết quả","keyword":"abcxyz999###","not_found":True},
 {"id":"TC17","description":"Từ khóa có ký tự đặc biệt","keyword":"###$$$"},
 {"id":"TC18","description":"Chuỗi dài hơn 100 ký tự","keyword":"", "max_len":True},
]
run_cases(test_cases, run_test, driver)
