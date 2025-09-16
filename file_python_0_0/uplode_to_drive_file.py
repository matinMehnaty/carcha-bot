from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2 import service_account

def upload_to_drive(file_path):
    """
    این تابع یک فایل ویدیویی را به Google Drive آپلود می‌کند و لینک دانلود مستقیم را برمی‌گرداند.

    :param file_path: مسیر فایل ویدیویی
    :return: لینک دانلود مستقیم فایل در Google Drive
    """
    try:
        # ✅ 1. مشخص کردن محدوده دسترسی (فقط امکان آپلود فایل)
        SCOPES = ["https://www.googleapis.com/auth/drive.file"]
        
        # ✅ 2. فایل اعتبارسنجی (مسیر JSON را مشخص کنید)
        SERVICE_ACCOUNT_FILE = "quiet-enigma-449015-d4-80020417d18b.json"

        # ✅ 3. احراز هویت و ایجاد سرویس Google Drive
        creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        service = build("drive", "v3", credentials=creds)

        # ✅ 4. تنظیم اطلاعات فایل
        file_metadata = {"name": file_path.split("/")[-1]}
        
        # ✅ 5. آماده‌سازی آپلود به صورت **Chunked Upload** برای جلوگیری از پر شدن RAM
        media = MediaFileUpload(file_path, mimetype="video/mp4", resumable=True)

        # ✅ 6. ارسال درخواست آپلود
        request = service.files().create(body=file_metadata, media_body=media, fields="id")
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"⚡ آپلود {int(status.progress() * 100)}% انجام شد.")

        file_id = response.get("id")

        # ✅ 7. عمومی کردن فایل برای همه
        service.permissions().create(fileId=file_id, body={"role": "reader", "type": "anyone"}).execute()

        # ✅ 8. تولید لینک دانلود مستقیم
        return f"https://drive.google.com/uc?id={file_id}&export=download"

    except Exception as e:
        print(f"❌ خطا در آپلود: {e}")
        return None

# 🛠 تست آپلود
#video_path = "video.mp4"
#download_link = upload_to_drive(video_path)
#
#if download_link:
#    print("🎯 لینک دانلود ویدیو:", download_link)
#