def true_tiktok(link:str):
    import yt_dlp
    #proxy = "http://95.111.199.248:2738"
    ydl_opts = {
     #   'proxy': proxy,  # تنظیم پروکسی
        'quiet': True,  # برای جلوگیری از خروجی اضافی
        'no_warnings': True,  # جلوگیری از نمایش هشدارها
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            # اطلاعات ویدیو را استخراج می‌کند
            info_dict = ydl.extract_info(link, download=False)
            return True
        except yt_dlp.utils.DownloadError as e:
            return False

def donlowd_tiktok(link:str):
    import yt_dlp
    #proxy = "http://95.111.199.248:2738"
    ydl_opts = {
    #    'proxy': proxy,  # تنظیم پروکسی
        'format': 'best',  # انتخاب بهترین کیفیت ویدیو
        'outtmpl': '%(title)s.%(ext)s',  # استفاده از عنوان ویدیو برای نام فایل خروجی
        'noplaylist': True,  # عدم دانلود پلی‌لیست‌ها
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(link, download=True)
            video_title = info_dict.get('title', None)
            return video_title
    except:
        None

