import dropbox

def upload_to_dropbox(file_path, access_token):
    """
    آپلود فایل به Dropbox و تولید لینک دانلود مستقیم

    :param file_path: مسیر فایل محلی برای آپلود
    :param access_token: توکن دسترسی Dropbox
    :return: لینک دانلود مستقیم فایل
    """
    try:
        # اتصال به Dropbox
        dbx = dropbox.Dropbox(access_token)

        # خواندن فایل
        with open(file_path, "rb") as f:
            file_name = file_path.split('/')[-1]  # استخراج نام فایل

            # آپلود فایل به Dropbox
            dbx.files_upload(f.read(), f"/{file_name}")

        try:
            # ایجاد لینک اشتراک‌گذاری
            shared_link_metadata = dbx.sharing_create_shared_link_with_settings(f"/{file_name}")
        except dropbox.exceptions.ApiError as e:
            if isinstance(e.error, dropbox.sharing.CreateSharedLinkWithSettingsError) and e.error.is_shared_link_already_exists():
                # اگر لینک قبلاً وجود داشته باشد، لینک موجود را دریافت کنید
                shared_link_metadata = dbx.sharing_list_shared_links(path=f"/{file_name}").links[0]
            else:
                raise e

        # اطمینان از درست بودن لینک اشتراک‌گذاری
        shared_url = shared_link_metadata.url

        # تبدیل لینک به لینک دانلود مستقیم
        if shared_url.endswith("?dl=0"):
            direct_download_link = shared_url.replace("?dl=0", "?dl=1")
        else:
            direct_download_link = shared_url + "?dl=1"

        print("File uploaded successfully!")
        print("Direct download link:", direct_download_link)

        return direct_download_link

    except dropbox.exceptions.ApiError as e:
        print("Dropbox API error:", e)
        return None

# مثال
#ACCESS_TOKEN = "YOUR_DROPBOX_ACCESS_TOKEN"
#link = upload_to_dropbox("video.mp4", ACCESS_TOKEN)
#print(f"Download Link: {link}")
