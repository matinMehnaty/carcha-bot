import yt_dlp
from pytube import YouTube
def true_yootub(link:str):
    try:
        yt = YouTube(link)
        return True
    except:
        return False

    
def donlowd_yootub(link:str):
    
    # تنظیمات دانلود
    ydl_opts = {
        'outtmpl': '%(title)s - %(id)s.%(ext)s', # الگوی نام فایل
        'noplaylist': True, # فقط دانلود ویدیو (نه لیست پخش)
        'quiet': True, # خاموش کردن خروجی‌های غیرضروری
    }
    try:
        print("me")
        # دانلود ویدیو و دریافت اطلاعات آن
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # استخراج اطلاعات ویدیو بدون دانلود
            info_dict = ydl.extract_info(link, download=True)
            # دریافت نام فایل دانلود شده
            filename = ydl.prepare_filename(info_dict)
        return filename
    
    except:
        try:
            print("maa")
            yt = YouTube(link)
            title = yt.title
            yt.streams.first().download(r"viduo_youtube",filename=f"{title}.mp4")
            return title
        except:
            return None
        
def file_name_youtube(link:str):
    ydl_opts = {
        'outtmpl': '%(title)s - %(id)s.%(ext)s', # الگوی نام فایل
        'noplaylist': True, # فقط دانلود ویدیو (نه لیست پخش)
        'quiet': True, # خاموش کردن خروجی‌های غیرضروری
    }
    
    # دانلود ویدیو و دریافت اطلاعات آن
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # استخراج اطلاعات ویدیو بدون دانلود
        info_dict = ydl.extract_info(link, download=False)
        # دریافت نام فایل دانلود شده
        filename = ydl.prepare_filename(info_dict)
    return filename


def is_video_long_ytdlp(url: str) -> bool:
    try:
        ydl_opts = {"quiet": True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            duration = info.get("duration", 0)  # مدت زمان بر حسب ثانیه
            return duration > 240  # 4 دقیقه
    except Exception as e:
        print(f"خطا در دریافت اطلاعات ویدیو: {e}")
        return False
