import requests
import time
from concurrent.futures import ThreadPoolExecutor

# لیست پراکسی‌ها (فرمت IP:PORT)
proxies = [
"5.106.6.235:80", "185.105.102.179:80", "80.249.112.162:80"
    # پراکسی‌های دیگر را اضافه کنید
]

# تابع برای تست پراکسی
def test_proxy(proxy):
    try:
        proxies_dict = {
            "http": f"http://{proxy}",
            "https": f"http://{proxy}",
        }
        start_time = time.time()
        response = requests.get("http://www.google.com", proxies=proxies_dict, timeout=5)
        latency = time.time() - start_time

        if response.status_code == 200:
            return f"✅ Proxy {proxy} is working. Latency: {latency:.2f}s"
        else:
            return f"❌ Proxy {proxy} failed. Status code: {response.status_code}"
    except Exception as e:
        return f"❌ Proxy {proxy} failed. Error: {e}"

# تست پراکسی‌ها به صورت همزمان
with ThreadPoolExecutor(max_workers=10) as executor:
    results = list(executor.map(test_proxy, proxies))

# نمایش نتایج
for result in results:
    print(result)
