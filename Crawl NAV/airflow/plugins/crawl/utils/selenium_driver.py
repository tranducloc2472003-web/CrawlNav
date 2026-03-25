from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def create_chrome_driver():
    options = Options()

    # BẮT BUỘC khi chạy trong Docker
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    # Chrome đã cài trong Dockerfile
    options.binary_location = "/usr/bin/google-chrome"

    driver = webdriver.Chrome(options=options)
    return driver
