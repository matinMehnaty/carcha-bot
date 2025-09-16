from decouple import config
tkn = config("Token")
access_token = config("ACCES0S_TOKEN")
test = False
user_data_gender_speech_to_text = {} 

(START_MESSAGE, SMS, VIRUS, CREAT_PHOTO, FILE, SERVIC,
  GET_NUMBNER, GET_EMAIL_OK, GET_EMAIL, YOUTUBE, GET_FILE_LOTTARY,
    GET_FILE_LOTTARY_1, GET_FILE_LOTTARY_2, GET_FILE_LOTTARY_3, GET_FILE_LOTTARY_4,
      GET_QRCODE_TEXT, GET_JOIN_OK, INVITE_LINK,
      HELP, TIKTOK, GET_MESSAGE_TO_FORWARD, TEXT_TO_SPEECH, TEXT_TO_SPEECH_2) =  range(23)

from  telegram import Update, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import CommandHandler, ContextTypes, Application, MessageHandler, filters, ConversationHandler, CallbackQueryHandler, CallbackContext
from telegram.error import TelegramError
from random import sample, choice
from os import remove
import sqlite3
from datetime import datetime, timedelta
import pytz


from  time import sleep
import asyncio
import threading

from file_python_0_0.sms_bome_000 import *
from file_python_0_0.lotary_033 import *
from file_python_0_0.qrcode_031 import *
from file_python_0_0.youtub_down_030 import *
from file_python_0_0.tiktok_down import *
from file_python_0_0.dropbox import *
from file_python_0_0.text_to_speech_file import *
from file_python_0_0.uplode_to_drive_file import *
 
def download_youtube_tread(loop, update:Update, context:ContextTypes.DEFAULT_TYPE, link):
    global test
    chat_id = update.effective_chat.id
    file_name = donlowd_yootub(link)
    if file_name:
        future = asyncio.run_coroutine_threadsafe(context.bot.send_message(chat_id, "ویدیو دانلود شد.در حال ارسال  ویدیو..."), loop)
        future.result()
        try:
            if is_video_long_ytdlp(link):
                print("long")
                link_downloaded = upload_to_drive(file_name)
                future = asyncio.run_coroutine_threadsafe(context.bot.send_message(chat_id, f"لینک دانلود : {link_downloaded}\n\n@carchateambot"), loop)
                future.result()
            else:
                print("short")
                future = asyncio.run_coroutine_threadsafe(context.bot.send_video(chat_id, video=rf"{file_name}", caption=f"{file_name}\n\n@carchateambot"), loop)
                future.result()
        except Exception as e:
            print(e)
            future = asyncio.run_coroutine_threadsafe(context.bot.send_message(chat_id, "در ارسال ویدیو مشکلی پیش امده\nلطفا بعدا تلاش کید."), loop)
            future.result()
        finally:
            remove(rf"{file_name}")
            future = asyncio.run_coroutine_threadsafe(context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard), loop)
            future.result()
            test = True
            return START_MESSAGE
    else:
        future = asyncio.run_coroutine_threadsafe(context.bot.send_message(chat_id, "مشکلی در دانلود ویدیو پیش امده\nلطفا بعدا یا با لینک دیگری تلاش کید."), loop)
        future.result()
        future = asyncio.run_coroutine_threadsafe(context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard), loop)
        future.result()
        test = True
        return START_MESSAGE


   

#start and send first text and butten key
keys = [[KeyboardButton("📵اسمس بمبر💣✉️")],
        [KeyboardButton("❗️خدمات کوچک📲🛠"), KeyboardButton("‼️فایل های باحال💌🗂")],
        [KeyboardButton("🛑پیام ناشناس💬📱"), KeyboardButton("❌فان ویروس🦠💻")],
        [KeyboardButton("راهنما📖"), KeyboardButton("لینک من👤"), KeyboardButton("پشتیبانی🧑‍💻")]]
replykeyboard = ReplyKeyboardMarkup(keyboard=keys, resize_keyboard=True)

key_invite = ReplyKeyboardMarkup([[KeyboardButton("دریافت لینک دعوت👥")],
              [KeyboardButton("برگشت❌🔙")]], True)

link_channel = "https://t.me/carchateam"
link_bot_spanser = "http://t.me/HyperGapBot?start=X_76vRze"

#__________________make data base__________________
conn = sqlite3.connect("data_telegram.db")
cur = conn.cursor()

cur.execute(
    """CREATE TABLE IF NOT EXISTS invites(
    chat_id INTEGER,
    count INTEGER
    )"""
)
cur.execute(
    """CREATE TABLE IF NOT EXISTS last_use(
    user_id INTEGER,
    last_used TIMESTAMP
    )"""
)

conn.commit()

async def start_command(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    first_name = update.effective_chat.first_name

    try:
        cur.execute("SELECT count FROM invites WHERE chat_id = ?", (chat_id,))
        result = cur.fetchone()
        count = result[0] if result else None

        # بررسی پیام با شناسه Wx_ و جلوگیری از ارسال به خود
        if context.args and context.args[0].startswith("Wx_") and context.args[0].count("_") == 1:
            message_id = context.args[0].split("_")[1]
            if message_id.isdigit() and int(message_id) != chat_id:
                bot = Bot(tkn)
                chat = await bot.get_chat(int(message_id))
                keys5 = [[KeyboardButton("برگشت❌🔙")]]
                replykeys5 = ReplyKeyboardMarkup(keyboard=keys5, resize_keyboard=True)

                await context.bot.send_message(
                    chat_id, 
                    f"شما در حال ارسال پیام به {chat.first_name} هستید. لطفا پیام خود را ارسال کنید :", 
                    reply_markup=replykeys5
                )
                context.chat_data["target_chat_id"] = int(message_id)
                
                if count is None:  # فقط اگر کاربر در دیتابیس نباشد
                    initial_count = 10 if chat_id == 6506662987 else 0
                    cur.execute("INSERT INTO invites (chat_id, count) VALUES (?, ?)", (chat_id, initial_count))
                    conn.commit()
                return GET_MESSAGE_TO_FORWARD

        # حالت دعوت با لینک و جلوگیری از دعوت خود
        elif context.args:
            inviter_id = int(context.args[0])
            if inviter_id == chat_id:
                await update.message.reply_text("شما نمی‌توانید خودتان را دعوت کنید.")
                return

            cur.execute("SELECT count FROM invites WHERE chat_id = ?", (inviter_id,))
            inviter_result = cur.fetchone()

            if inviter_result:
                inviter_count = inviter_result[0]
                if count is None:  # فقط اگر کاربر جدید باشد
                    # ثبت کاربر جدید و افزایش امتیاز دعوت‌کننده
                    cur.execute("UPDATE invites SET count = ? WHERE chat_id = ?", (inviter_count + 1, inviter_id))
                    cur.execute("INSERT INTO invites (chat_id, count) VALUES (?, ?)", (chat_id, 0))
                    conn.commit()
                    await update.message.reply_text("خوش آمدید!")
                    await context.bot.send_message(inviter_id, f"{first_name} از طریق لینک دعوت شما به بات پیوست ✅")
                    return

        # ثبت کاربر جدید
        if count is None:  # فقط اگر کاربر در دیتابیس نباشد
            initial_count = 10 if chat_id == 6506662987 else 0
            cur.execute("INSERT INTO invites (chat_id, count) VALUES (?, ?)", (chat_id, initial_count))
            conn.commit()

        # پیام خوش آمدگویی
        await context.bot.send_message(
            chat_id, 
            f"سلام {first_name} عزیز 👋👋👋\n\nچه کاری می‌توانم برایت انجام دهم؟ 😊", reply_markup=replykeyboard)
        await context.bot.send_message(6506662987, update.effective_user)
        return START_MESSAGE

    except sqlite3.Error as e:
        print(f"Database Error: {e}")
        await update.message.reply_text("خطایی در سرور رخ داده است. لطفاً بعداً امتحان کنید.")


async def message_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    global replykeys5
    chat_id = update.effective_chat.id
    txt = update.effective_message.text
    messageid = update.effective_message.id
    #اسمس بمبر1
    keys1 = [[KeyboardButton("اسمس بمبر💣✉️")],
             [KeyboardButton("⭕️اسمس بمبر ویژه💣⭕️")],
             [KeyboardButton("برگشت❌🔙")]]
    replykeys1 = ReplyKeyboardMarkup(keyboard=keys1, resize_keyboard=True, one_time_keyboard=True)
    #ویروس2
    keys2 = [#[KeyboardButton("❌ویروس گرفتن پسوردهای کوروم❌")],
             [KeyboardButton("🔓بازکردن وب های مختلف🔓")],
             [KeyboardButton("🔄باز کردن برنامه🔄"), KeyboardButton("🗂ساخت فولدر🗂")],
             [KeyboardButton("💻خاموش روشن مانيتور🖥"), KeyboardButton("🔁چرخش صفحه🔁")],
             [KeyboardButton("برگشت❌🔙")]]
    replykeys2 = ReplyKeyboardMarkup(keyboard=keys2, resize_keyboard=True, one_time_keyboard=True)
    #درست کردن عکس
    keys5 = [[KeyboardButton("برگشت❌🔙")]]
    replykeys5 = ReplyKeyboardMarkup(keyboard=keys5, resize_keyboard=True)
    #فایل3
    keys3 = [[KeyboardButton("🥳🤩برنامه قرعه کشی🥳🤩")],
              #[KeyboardButton("👨‍❤️‍👨✅برنامه ایا تو گی هستی؟👨‍❤️‍👨✅")],
              #[KeyboardButton("✏️❤️کشیدن قلب✏️❤️")],
             [KeyboardButton("🗂💣فایل اسمس بمبر💣🗂")],
             [KeyboardButton("برگشت❌🔙")]]
    replykeys3 = ReplyKeyboardMarkup(keyboard=keys3, resize_keyboard=True)
    #خدملت کوچک4
    keys4 = [[KeyboardButton("📲🔄دانلود از یوتیوب📲🔄"), KeyboardButton("📲🔄دانلود از تیک تاک📲🔄")],
              [KeyboardButton("🎙📝تبدیل متن به صدا🎙📝")],
              [KeyboardButton("⛏💿تولید QRCODE⛏💿")],
              [KeyboardButton("🎉📦دریافت فایل قرعه کشی🎉📦")],
              [KeyboardButton("برگشت❌🔙")]]
    replykeys4 = ReplyKeyboardMarkup(keyboard=keys4, resize_keyboard=True, one_time_keyboard=True)

    if txt == "📵اسمس بمبر💣✉️":
        await context.bot.send_message(chat_id, "💣نوع اس ام اس بمبر را انتخاب کید:" , reply_markup=replykeys1, reply_to_message_id=messageid)
        return SMS
    elif txt == "❌فان ویروس🦠💻":
        await context.bot.send_message(chat_id, "🟢در این قسمت چند ویروس فان برای شوخی با دوستانتان وجود دارد\n\n⚠️این ویروس ها فایل هایی هستند فقط برای اجرا روی کامپیوتر⚠️\n\n\nیک کدام از موارد را انتخاب کنید:",
                                        reply_markup=replykeys2, reply_to_message_id=messageid)
        return VIRUS
    elif txt == "‼️فایل های باحال💌🗂":
        await context.bot.send_message(chat_id, "⚠️❌تمام فایل های دریافتی فقط برای اجرا روی کامپیوتر است❌⚠️\n\n\nلطفا یک کدام از موارد را انتخاب کنید:",
                                        reply_markup=replykeys3, reply_to_message_id=messageid)
        return FILE
    elif txt == "❗️خدمات کوچک📲🛠":
        await context.bot.send_message(chat_id, "لطفا یک کدام از موارد زیر را انتخاب کنید:", reply_markup=replykeys4, reply_to_message_id=messageid)
        return SERVIC
    elif txt == "🛑پیام ناشناس💬📱":
        await context.bot.send_message(chat_id, "🟢لینک خود را برای دوستانتان ارسال کنید تا به شما پیام دهند و شما پیام را به صورت ناشناس از بات دریافت می کنید ", reply_to_message_id=messageid)
        await context.bot.send_message(chat_id, f"👤 لینک من :\nhttps://t.me/{context.bot.username}?start=Wx_{chat_id}\nهر حرفی و انتقادی داری می تونی به صورت ناشناس با استفاده از این لینک به من بگی💬", reply_to_message_id=messageid)
#________________________________________________
    elif txt == "راهنما📖":
        await context.bot.send_message(chat_id, "✅دوست عزیز برای استفاده از راهنمایی ها، کافیه موضوع مورد نظر را انتخاب کرده و روی کلمه ابی کلیک کنید ⬇️\n\n🔴اسمس بمبر /sms\n\n🔴فایل های باحال /file\n\n🔴خدمات /service\n\n🔴 پیام ناشناس /unknownMessage\n\n🔴ویروس /virus\n\n🔴لینک من /link\n\n🔴پشتیبانی /support", reply_to_message_id=messageid)
        return HELP
    elif txt == "لینک من👤":
        
        await context.bot.send_message(chat_id, "🔥با ارسال لینک برای دوستات می تونی از بخش های ویژه بات استفاده کنی 🔥\n\nلینک دعوت شما 👇")
        await context.bot.send_photo(chat_id ,"photo.jpg", caption=f"🔥چه کاری دوست داری برات انجام دهم🤨\n\nبا (( کارچا )) می تونی :\n\n🟠اس ام اس بمبر برای شوخی با دوستات 💣\n\n🟢لینک بده ویدیو یوتیوب بگیر🎥\n\n🟡متن بده صدا بگیر🎙\n\n🟣پیام ناشناس💬\n\n🔵لینک بده qrcode بگیر⚒\n\nهمین الان روی لینک بزن 👇\nhttps://t.me/{context.bot.username}?start={chat_id}")
        return START_MESSAGE
    elif txt == "پشتیبانی🧑‍💻":
        await update.message.reply_text("دوست عزیز 👋\n\n\n🔴شما می توانید نظرات ,پیشنهادات ,مشکلات و یا خطاهای ایجاد شده را با استفاده از ایدی زیر به تیم ما ارسال کنید🔴\n\nid :@carchasupport\n\n⚠️لطفا صبور باشید حجم پیام ها بالا است")
        return START_MESSAGE
    else:
        await context.bot.send_message(chat_id, f"سلام{update.effective_chat.first_name} عزیز.👋👋👋\nچه کاری می توانم برایت انجام دهم؟",
                                       reply_markup=replykeyboard, reply_to_message_id=messageid)
        return START_MESSAGE


#___________________joinnnnnnnnnnnnnnn________
async def get_join(update:Update, context:ContextTypes.DEFAULT_TYPE):
    global link_channel_keys
    link_channel_keys = InlineKeyboardMarkup([[InlineKeyboardButton("ربات هایپر چت", url=link_bot_spanser)], [InlineKeyboardButton("کانال", url=link_channel)], [InlineKeyboardButton("عضو شدن✅", callback_data=5)]])
    await context.bot.send_message(update.effective_chat.id, "⚠️برای استفاده از بات لطفا عضو کانال ما شوید تا از بروزرسانی ها و نحوه استفاده از بات مطلع  شوید⚠️\n\n🟢پس از عضویت روی دکمه عضو شدن بزنید:", reply_markup=link_channel_keys)
    return True

async def get_join_ok(update:Update, context:ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    chat_id = update.effective_chat.id
    await query.answer()
    if query.data ==  "5":
        try:
            st = await context.bot.get_chat_member(chat_id="-1002161378777", user_id=chat_id)
            if st.status == "member":
                await context.bot.send_message(chat_id, "عضویت شما تایید شد✅")
                await query.delete_message()
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            elif st.status == "creator":
                await context.bot.send_message(chat_id, "عضویت شما تایید شد✅")
                await query.delete_message()
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await query.delete_message()
                await get_join(update, context)
                return GET_JOIN_OK                
        except TelegramError:
            await query.delete_message()
            await get_join(update, context)
            return GET_JOIN_OK
    else:
        pass


async def get_join_ok_2(update:Update, context:ContextTypes.DEFAULT_TYPE):
    try:
        st = await context.bot.get_chat_member(chat_id="-1002161378777", user_id=update.effective_chat.id)   
        if st.status == "member":
            return True
        elif st.status == "creator":
            return True
        else:
            return False
    except Exception as e:
        return False
    
#__________________invite____________________________________
async def send_invite(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    chatid = update.effective_chat.id
    if txt == "دریافت لینک دعوت👥":
        await context.bot.send_photo(chatid ,"photo.jpg", caption=f"🔥چه کاری دوست داری برات انجام دهم🤨\n\nبا (( کارچا )) می تونی :\n\n🟠اس ام اس بمبر برای شوخی با دوستات 💣\n\n🟢لینک بده ویدیو یوتیوب بگیر🎥\n\n🟡متن بده صدا بگیر🎙\n\n🟣پیام ناشناس💬\n\n🔵لینک بده qrcode بگیر⚒\n\nهمین الان روی لینک بزن 👇\nhttps://t.me/{context.bot.username}?start={chatid}")
        await context.bot.send_message(chatid, " منوی اصلی:", reply_markup=replykeyboard)
        return START_MESSAGE
    elif txt == "برگشت❌🔙":
        await context.bot.send_message(chatid, " منوی اصلی:", reply_markup=replykeyboard)
        return START_MESSAGE
    else:
        await context.bot.send_message(chatid, f"سلام{update.effective_chat.first_name} عزیز.👋👋👋\nچه کاری می توانم برایت انجام دهم؟",
                                       reply_markup=replykeyboard, reply_to_message_id=update.effective_message.id)
        return START_MESSAGE
    
def chaeck(chat_id):
    cur = conn.cursor()
    cur.execute("SELECT count FROM invites WHERE chat_id = ?", (chat_id,))
    return cur.fetchone()[0]

#__________________________can use sm _______________________________
def can_use_command(user_id):
    global conn
    with conn as conn:
        c = conn.cursor()
        c.execute('SELECT last_used FROM last_use WHERE user_id = ?', (user_id,))
        row = c.fetchone()
        if row:
            tehran_tz = pytz.timezone('Asia/Tehran')
            last_used = datetime.fromisoformat(row[0])
            if datetime.now(tehran_tz) - last_used < timedelta(minutes=15):
                return False, last_used + timedelta(minutes=15)
        return True, None
    
def update_last_use(user_id):
    global conn
    with conn as conn:
        c = conn.cursor()
        tehran_tz = pytz.timezone('Asia/Tehran')
        now = datetime.now(tehran_tz).isoformat()
        c.execute('SELECT last_used FROM last_use WHERE user_id = ?', (user_id,))
        row = c.fetchone()

        if row:
            c.execute('UPDATE last_use SET last_used = ? WHERE user_id = ?', (now, user_id))
        else:
            c.execute("INSERT INTO last_use (user_id, last_used) VALUES (?, ?)", (user_id, now))
        conn.commit() 

#______________sms bomber__________________
async def sms_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    txtid = update.effective_message.id
    chatid = update.effective_chat.id
    if await get_join_ok_2(update, context):
        if txt == "اسمس بمبر💣✉️":
            if chaeck(chatid) >= 2:
                can_use, wait_until = can_use_command(chatid)
                if not can_use:
                    wait_time = wait_until.strftime("%H:%M:%S") 
                    await context.bot.send_message(chatid, f"شما تا زمان{wait_time} نمی توانید از اسمس بمبر استفاده کنید.")
                    await context.bot.send_message(chatid, " منوی اصلی:", reply_markup=replykeyboard)
                    return START_MESSAGE
                else:
                    await context.bot.send_message(chatid, "حداقل پیامک ارسالی : 20\nلطفا شماره مورد نظر را با صفر وارد کنید:\nمانند : 09903344224", reply_to_message_id=txtid)
                    return GET_NUMBNER
            else:
                await context.bot.send_message(chatid, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای دو نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK

        elif txt == "⭕️اسمس بمبر ویژه💣⭕️":
            if chaeck(chatid) >= 5:
                await context.bot.send_message(chatid, "🛑🛑در اس ام اس بمبر ویژه فایلی به شما داده می شود که با اجرای ان  روی سیستم هر چند بار و با هر شماره ای که وارد کنید اس ام اس بمبر فعال می شود و به شماره مورد نظر حداقل ۳۰ پیام ارسال می کند🛑🛑")
                await context.bot.send_message(chatid, "📲درحال ارسال برنامه...", reply_to_message_id=txtid)
                await asyncio.create_task(context.bot.send_document(chatid, r"file_exe_1_0/carcha sms bomber.exe", "برنامه اسمس بمبر کارچا💣⭕️\n@carchateambot"))
                await context.bot.send_message(chatid, "⚠️⚠️لطفا چندبار پشت سرهم از یک شماره تکراری استفاده نکنید زیرا از طرف سایت ها آن شماره بلاک خواهد شد .همچنین اتصال اینترنت بدون فیلتر نیز مهم است⚠️⚠️")
                await context.bot.send_message(chatid, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chatid, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای پنج نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
            
        elif txt == "برگشت❌🔙":
            await context.bot.send_message(chatid, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            await context.bot.send_message(chatid, f"متن {txt} تنظیم نشده است.❌")
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
    


async def send_sms_bomder(update:Update, context:ContextTypes.DEFAULT_TYPE):
    update_last_use(update.effective_chat.id)
    txt = update.effective_message.text
    await context.bot.send_message(update.effective_chat.id, f"در حال ارسال پیام ها به شماره {txt}...")
    asyncio.create_task(sms_thread(txt, 2))
    await context.bot.send_message(update.effective_chat.id, "اتمام اس ام اس بمبر🛑")
    await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
    return START_MESSAGE



#_____________________virus________________
async def virus_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    chat_id = update.effective_chat.id
    if await get_join_ok_2(update, context):
        if txt == "❌ویروس گرفتن پسوردهای کوروم❌":
            if chaeck(chat_id) >= 5:
                keys = InlineKeyboardMarkup([[InlineKeyboardButton("متوجه شدم.ارسال ایمیل", callback_data=1)]])
                await update.message.reply_text("با اجرای فایل روی کامپیوتر پسورد های ذخیره شده روی سیستم به ایمیل ارسالی فرستاده میشود.", reply_markup=keys)
                return GET_EMAIL
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای پنج نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "🔁چرخش صفحه🔁":
            if chaeck(chat_id) >= 1:
                await context.bot.send_message(chat_id, "🔁با اجرای فایل روی کامپیوتر صفحه مانیتور به چرخش در می اید")
                await context.bot.send_message(chat_id, "درحال ارسال فایل ویروس...🦠")
                await asyncio.create_task(update.message.reply_document(r"file_exe_1_0/ostrichvpn11.exe", "🔁چرخش صفحه🔁\n@carchateambot"))
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "🗂ساخت فولدر🗂":
            await context.bot.send_message(chat_id, "با اجرای فایل روی کامپیوتر ویروس ۱۰۰۰ پوشه روی دسکتاپ درست می کند🗂")
            await context.bot.send_message(chat_id, "درحال ارسال فایل ویروس...🦠")
            await asyncio.create_task(update.message.reply_document(r"file_exe_1_0/psiphon4.exe", "🗂ساخت فولدر🗂\n@carchateambot"))
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        elif txt == "🔄باز کردن برنامه🔄":
            if chaeck(chat_id) >= 1:
                await context.bot.send_message(chat_id, "🔄با اجرای این فایل در کامپیوتر حدود 300 برنامه به سرعت باز می شود")
                await context.bot.send_message(chat_id, "درحال ارسال فایل ویروس...🦠")
                await asyncio.create_task(update.message.reply_document(r"file_exe_1_0/tunnelbear13.exe", "🔄باز کردن برنامه🔄\n@carchateambot"))
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "🔓بازکردن وب های مختلف🔓":
            if chaeck(chat_id) >= 1:
                await context.bot.send_message(chat_id, "با اجرای این فایل روی کامپیوتر گوگل را باز می کند و به ۶۰۰ صفحه وب مختلف می رود 📱💻\n⚠️اتصال اینترنت به کامپیوتر مهم است")
                await context.bot.send_message(chat_id, "درحال ارسال فایل ویروس...🦠")
                await asyncio.create_task(update.message.reply_document(r"file_exe_1_0/auto clicker.exe", "🔓بازکردن وب های مختلف🔓\n@carchateambot"))
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "💻خاموش روشن مانيتور🖥":
            if chaeck(chat_id) >= 2:
                await context.bot.send_message(chat_id, "با اجرای این ویروس در کامپیوتر صفحه مانیتور خاموش شده و به صفحه رمز می رود و با زدن دوباره رمز دوباره این روند تا ۵۰۰ بار تکرار می شود 🖥🔐")
                await context.bot.send_message(chat_id, "درحال ارسال فایل ویروس...🦠")
                await asyncio.create_task(update.message.reply_document(r"file_exe_1_0/blue screen recorder.exe", "💻خاموش روشن مانيتور🖥\n@carchateambot"))
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای دو نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "برگشت❌🔙":
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            await context.bot.send_message(chat_id, f"متن {txt} تنظیم نشده است❌")
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
        
#chroom
async def make_virus_chrom(update:Update,context:ContextTypes.DEFAULT_TYPE):
    pass
    query = update.callback_query
    chat_id = update.effective_chat.id
    if await get_join_ok_2(update, context):
        await query.answer()
        if query.data == "1" or query.data == "3":
            await query.delete_message()
            await context.bot.send_message(chat_id, "لطفا ایمیل خود را وارد کنید:", reply_markup=replykeys5)
            return GET_EMAIL_OK

        elif query.data == "2":
            await query.delete_message()
            await context.bot.send_message(chat_id, "در حال ساخت فایل...")
            try:
                namefile = ""#write_file(emailok)
                name_new_file = ""#convert_to_exe(namefile)
                await context.bot.send_message(chat_id, "فایل شما ساخته شد ")
            except:
                await context.bot.send_message(chat_id, "در ساخت فایل مشکلی پیش امده لطفا بعدا تلاش کنید.")
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            await context.bot.send_document(chat_id, rf"dist/{name_new_file}", "فایل ویروس شما")
            await context.bot.send_message(chat_id, "در ارسال فایل مشکلی پیش امده\nلطفا بعد تلاش کنید.")
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
       
            remove(rf"dist/{name_new_file}")
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE

        elif query.data == "4":
            await query.delete_message()
            keys_lottary = ReplyKeyboardMarkup([[KeyboardButton("ارسال فایل pdf یا txt ➡️")],
                                                [KeyboardButton("ارسال پیام متنی📝")],
                                                [KeyboardButton("برگشت❌🔙")]],resize_keyboard=True, one_time_keyboard=True)

            await context.bot.send_message(chat_id, "لطفا یک کدام از موارد را انتخاب  کنید:", reply_markup=keys_lottary)
            return GET_FILE_LOTTARY
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK

async def get_ok_eamil(update:Update, context:ContextTypes.DEFAULT_TYPE):
    global emailok
    emailok = update.effective_message.text
    keys = InlineKeyboardMarkup([[InlineKeyboardButton("تایید",  callback_data=2)], [InlineKeyboardButton("خیر اشتباه است", callback_data=3)]])
    if emailok == "برگشت❌🔙":
        await update.message.reply_text(" منوی اصلی:", reply_markup=replykeyboard)
        return START_MESSAGE
    else:
        await update.message.reply_text(f"ایا {emailok} ایمیل شما است؟", reply_markup=keys)
        return GET_EMAIL



#_____________________files_____________
async def files_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    txt_id = update.effective_message.id
    chat_id = update.effective_chat.id
    if await get_join_ok_2(update, context):
        if txt == "🥳🤩برنامه قرعه کشی🥳🤩":
            if chaeck(chat_id) >= 3:
                await update.message.reply_text("🛑با اجرای این فایل روی کامپیوتر می توان فایل اسامی افراد را وارده کرده و نیز تعداد برندگان را و برنامه به طور تصادفی برندگان را انتخابب کرده.🛑")
                await context.bot.send_message(chat_id, "📲درحال ارسال برنامه...", reply_to_message_id=txt_id)
                await asyncio.create_task(context.bot.send_document(chat_id, r"file_exe_1_0/lottary.exe", "برنامه قرعه کشی\n@carchateambot"))
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای 3 نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "👨‍❤️‍👨✅برنامه ایا تو گی هستی؟👨‍❤️‍👨✅":
            if chaeck(chat_id) >= 1:
                await update.message.reply_text("📲در حال ارسال فایل...", reply_to_message_id=txt_id)
                await context.bot.send_document(chat_id, r"file_exe_1_0/are you gay.exe", "😂👨‍❤️‍👨فایل فان ایا تو گی هستی")
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
            
        elif txt == "🗂💣فایل اسمس بمبر💣🗂":
            if chaeck(chat_id) >= 5:
                await context.bot.send_message(chat_id, "🛑🛑در اس ام اس بمبر ویژه فایلی به شما داده می شود که با اجرای ان  روی سیستم هر چند بار و با هر شماره ای که وارد کنید اس ام اس بمبر فعال می شود و به شماره مورد نظر حداقل ۳۰ پیام ارسال می کند🛑🛑")
                await context.bot.send_message(chat_id, "📲درحال ارسال برنامه...", reply_to_message_id=txt_id)
                await asyncio.create_task(context.bot.send_document(chat_id, r"file_exe_1_0/carcha sms bomber.exe", "برنامه اسمس بمبر کارچا💣⭕️\n@carchateambot"))
                await context.bot.send_message(chat_id, "⚠️⚠️لطفا چندبار پشت سرهم از یک شماره تکراری استفاده نکنید زیرا از طرف سایت ها آن شماره بلاک خواهد شد .همچنین اتصال اینترنت بدون فیلتر نیز مهم است⚠️⚠️")
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                await context.bot.send_message(chat_id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای پنج نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
            
        elif txt == "برگشت❌🔙":
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            await context.bot.send_message(chat_id, f"سلام{update.effective_chat.first_name} عزیز.👋👋👋\nچه کاری می توانم برایت انجام دهم؟",
                                           reply_markup=replykeyboard, reply_to_message_id=update.effective_message.id)
            return START_MESSAGE 
    elif txt == "برگشت❌🔙":
        await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
        return START_MESSAGE
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK        

#_____________________servic______________________
async def servic_handler(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    if await get_join_ok_2(update, context):
        if txt == "📲🔄دانلود از یوتیوب📲🔄":
            if chaeck(update.effective_chat.id) >= 0:
                await update.message.reply_text("لطفا لینک ویدیوی یوتیوب را وارد کنید:", reply_markup=replykeys5)
                return YOUTUBE
            else:
                await context.bot.send_message(update.effective_chat.id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "📲🔄دانلود از تیک تاک📲🔄":
            if chaeck(update.effective_chat.id) >= 0:
                await update.message.reply_text("لطفا لینک ویدیوی تیک تاک را وارد کنید:", reply_markup=replykeys5)
                return TIKTOK
            else:
                await context.bot.send_message(update.effective_chat.id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK
        elif txt == "🎙📝تبدیل متن به صدا🎙📝":
            keys_Text_to_speech = ReplyKeyboardMarkup([[KeyboardButton("صدای خانم 🔊")],
                                                       [KeyboardButton("صدای آقا 🔊")],
                                                       ["برگشت❌🔙"]])
            await update.message.reply_text("لطفا یکی از موارد زیر را انتخاب کنید:", reply_markup=keys_Text_to_speech)
            return TEXT_TO_SPEECH
        elif txt == "⛏💿تولید QRCODE⛏💿":
            keys_qrcode = ReplyKeyboardMarkup([[KeyboardButton("⚫️qrcode ⚫️ساده")],
                                               [KeyboardButton("برگشت❌🔙")]], resize_keyboard=True)
            await update.message.reply_text("لطفا یکی از موارد زیر را انتخاب کنید:", reply_markup=keys_qrcode)
            return SERVIC
        elif txt == "🎉📦دریافت فایل قرعه کشی🎉📦":
            if chaeck(update.effective_chat.id) >= 1:
                keys_lottary = InlineKeyboardMarkup([[InlineKeyboardButton("متوجه شدم\nارسال فایل", callback_data=4)]])
                await update.message.reply_text("🎊🔴در این قسمت فایلی از نوع txt یا pdf و یا پیام متنی وارد کرده.\nربات خط به خط متن را جدا کرده و برابر تعداد برندگان اسامی شانسی را انتخاب می کند.🔴🎊", reply_markup=keys_lottary)
                return GET_EMAIL #make_virus_chrom
            else:
                await context.bot.send_message(update.effective_chat.id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای یک نفر ارسال کنید", reply_markup=key_invite)
                return INVITE_LINK  
                   
        elif txt == "⚫️qrcode ⚫️ساده": 
            await update.message.reply_text("لطفا متن یا لینک qrcode خود را وارد کنید:", reply_markup=ReplyKeyboardRemove())
            return GET_QRCODE_TEXT
        elif txt == "🟢qrcode 🟢رنگی":
            await update.message.reply_text("این سرویس هنوز درست نیست.")
            await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        elif txt == "برگشت❌🔙":
            await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            await context.bot.send_message(update.effective_chat.id, f"سلام{update.effective_chat.first_name} عزیز.👋👋👋\nچه کاری می توانم برایت انجام دهم؟",
                                           reply_markup=replykeyboard, reply_to_message_id=update.effective_message.id)
            return START_MESSAGE
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK        
  
#qrcode
async def get_textqrcode(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if await get_join_ok_2(update, context):
        txt = update.effective_message.text
        if len(txt) < 1000:
            try:
                name_qrcode = qrcode(txt)
                await update.message.reply_photo(name_qrcode, "\n@carchateambot")
                remove(name_qrcode)
            except:
                await update.message.reply_text("مشکلی پیش امده\nلطفا بعدا تلاش کنید")
            finally:
                await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
        else:
            await update.message.reply_text("لطفا متنی کوتا تر وارد کنید:")
            return GET_QRCODE_TEXT
    else:
       x = await get_join(update, context)
       if x :
           return GET_JOIN_OK   
#youtube
async def get_link_youtube(update:Update, context:ContextTypes.DEFAULT_TYPE):
    global test
    if test:
        answer = await message_handler(update, context)
        test = False
        return answer
    link = update.effective_message.text
    chat_id =update.effective_chat.id
    if await get_join_ok_2(update, context):
        if link == "برگشت❌🔙":
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            if true_yootub(link):
                await update.message.reply_text("...در حال دانلود ویدیو")
                loop = asyncio.get_running_loop()
                thread = threading.Thread(target=download_youtube_tread, args=(loop, update, context, link))
                thread.start()
            else:
                await update.message.reply_text("لینک ارسالی در یوتیوب موجود نیست.\nلطفا لینک جدید وارد کنید:")
                return YOUTUBE
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
#tik tok
async def get_link_tiktok(update:Update, context:ContextTypes.DEFAULT_TYPE):
    link = update.effective_message.text
    chat_id =update.effective_chat.id
    if await get_join_ok_2(update, context):
        if link == "برگشت❌🔙":
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            if true_tiktok(link):
                await update.message.reply_text("...در حال دانلود ویدیو")
                file_name = donlowd_tiktok(link)
                if file_name:
                    await context.bot.send_message(chat_id, "ویدیو دانلود شد.در حال ارسال  ویدیو...")
                    try:
                        await context.bot.send_video(chat_id, video=rf"{file_name}.mp4", caption=f"{file_name}\n\n@carchateambot")
                    except:
                        await context.bot.send_message(chat_id, "در ارسال ویدیو مشکلی پیش امده\nلطفا بعدا تلاش کید.")
                    finally:
                        remove(rf"{file_name}.mp4")
                        await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                        return START_MESSAGE
                else:
                    await context.bot.send_message(chat_id, "مشکلی در دانلود ویدیو پیش امده\nلطفا بعدا یا با لینک دیگری تلاش کید.")
                    await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                    return START_MESSAGE
            else:
                await update.message.reply_text("لینک ارسالی در تیک تاک موجود نیست.\nلطفا لینک جدید وارد کنید:")
                return TIKTOK
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK     
#text to speech
async def text_to_speech(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    chat_id =update.effective_chat.id
    if await get_join_ok_2(update, context):
        if chaeck(chat_id) >= 3:
            if txt == "برگشت❌🔙":
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            elif txt == "صدای خانم 🔊":
                await update.message.reply_text("لطفا متن خود را ارسال کنید:", reply_markup=replykeys5)
                user_data_gender_speech_to_text[chat_id] = "female"
                return TEXT_TO_SPEECH_2
            elif txt == "صدای آقا 🔊":
                await update.message.reply_text("لطفا متن خود را ارسال کنید:", reply_markup=replykeys5)
                user_data_gender_speech_to_text[chat_id] = "male"
                return TEXT_TO_SPEECH_2
            else:
                await context.bot.send_message(update.effective_chat.id, f"سلام{update.effective_chat.first_name} عزیز.👋👋👋\nچه کاری می توانم برایت انجام دهم؟",
                                               reply_markup=replykeyboard, reply_to_message_id=update.effective_message.id)
                return START_MESSAGE
        else:
            await context.bot.send_message(update.effective_chat.id, "🟢دوست عزیز\n⚠️برای استفاده از این بخش باید لینک دعوت خود را برای 3 نفر ارسال کنید", reply_markup=key_invite)
            return INVITE_LINK  
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK    
#text to speech 2
async def text_to_speech2(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    chat_id =update.effective_chat.id
    if await get_join_ok_2(update, context):
        if txt == "برگشت❌🔙":
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            try:
                await update.message.reply_text("درحال تبدیل به صدا...")
                gender = user_data_gender_speech_to_text[chat_id]
                response = text_to_speech_api(gender, txt)
                if response[0]:
                    file_path = response[2]
                    await context.bot.send_audio(chat_id, file_path)
                    remove(file_path)
                else:
                    await context.bot.send_message(chat_id, response[1], reply_markup=replykeyboard)

                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            except:
                await context.bot.send_message(chat_id, "مشکلی در تولید صدا و یا ارسال صدا به وجود امده است . لطفا به پشتیبانی مراجعه کنید.", reply_markup=replykeyboard)
                await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK  
#lottary
async def get_file_lottary(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    chat_id = update.effective_chat.id
    if await get_join_ok_2(update, context):
        if txt == "ارسال فایل pdf یا txt ➡️":
            await update.message.reply_text("لطفا فایل را ارسال کنید:")
            return GET_FILE_LOTTARY_1
        elif txt == "ارسال پیام متنی📝":
            await update.message.reply_text("لطفا پیام متنی را ارسال کنید:", reply_markup=replykeys5)
            return GET_FILE_LOTTARY_3 
        elif txt == "برگشت❌🔙":
            await context.bot.send_message(chat_id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            await update.message.reply_text(f"متن {txt} تنظیم نشده است.❌")
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
#file lottary
async def get_file_lottary_1(update:Update, context:ContextTypes.DEFAULT_TYPE):
    global file_name_lotary_dow
    if await get_join_ok_2(update, context):
        try:
            file_name_lotary_dow = update.message.document.file_name
            format_file = file_name_lotary_dow.split(".")[1]
            if format_file == "txt" or format_file == "pdf":
                a = await update.message.document.get_file()
                await a.download_to_drive(file_name_lotary_dow)
                await update.message.reply_text("فایل دریافت شد\nلطفاتعداد برندگان را وارد کنید.")
                return GET_FILE_LOTTARY_2
            else:
                await update.message.reply_text("فورمت فایل ارسال اشتباه می باشد.\nلطفا فابل را دوباره ارسال کنید:")
                return GET_FILE_LOTTARY_1
        except:
            await update.message.reply_text("فورمت فایل ارسال اشتباه می باشد.\nلطفا فابل را دوباره ارسال کنید:")
            return GET_FILE_LOTTARY_1
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
 
async def get_file_lottary_2(update:Update, context:ContextTypes.DEFAULT_TYPE):
    num = update.effective_message.text
    if await get_join_ok_2(update, context):
        if num.isdigit() and int(num) != 0:
            code , winner = random_winner(file_name_lotary_dow, int(num))
            if code == 1:
                await context.bot.send_message(update.effective_chat.id, winner)
                return  GET_FILE_LOTTARY_1
            elif code == 2 :
                await context.bot.send_message(update.effective_chat.id, winner)
                return GET_FILE_LOTTARY_2
            elif code == 4:
                await context.bot.send_message(update.effective_chat.id, winner)
                return GET_FILE_LOTTARY_2
            else:
                await update.message.reply_text("در حال انتخاب برندگان...")
                await context.bot.send_message(update.effective_chat.id, "برندگان 🎉🎉: ")
                for i, win in enumerate(winner):
                    await context.bot.send_message(update.effective_chat.id, f"{i}_"+win)
                remove(file_name_lotary_dow)
                await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
        else:
            await update.message.reply_text("عدد وارد شده صحیح نمی باشد.\nلطفا دوباره تعداد برندگان را وارد کنید.")
            return GET_FILE_LOTTARY_2
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
#message lottary    
async def get_file_lottary_3(update:Update, context:ContextTypes.DEFAULT_TYPE):
    global new_name_of_lottary
    if await get_join_ok_2(update, context):
        try:
            txt = update.effective_message.text
            if txt ==  "برگشت❌🔙":
                await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            else:
                new_name_of_lottary  = txt.split("\n")
                new_name_of_lottary = [line for line in new_name_of_lottary if line.strip()]
                await update.message.reply_text("لطفا تعداد برندگان را وارد کنید:")
                return GET_FILE_LOTTARY_4
        except:
            await update.message.reply_text("مشکلی پیش امده \nلطفا دوباره پیام متنی حاوی برندگان را ارسال کنید:")
            return GET_FILE_LOTTARY_3
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
                
async def get_file_lottary_4(update:Update, context:ContextTypes.DEFAULT_TYPE):
    num = update.effective_message.text
    if await get_join_ok_2(update, context):
        if num.isdigit() and int(num) != 0:
            num=int(num)
            if num <= len(new_name_of_lottary):
                if num < 30:
                    await update.message.reply_text("در حال انتخاب برندگان...")
                    winner = sample(new_name_of_lottary, int(num))
                    await context.bot.send_message(update.effective_chat.id, "برندگان 🎉🎉: ")
                    for i, win in enumerate(winner):
                        await context.bot.send_message(update.effective_chat.id, f"{i+1}_"+win)
                    await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
                    return START_MESSAGE
                else:
                    await update.message.reply_text("عدد وارد شده منطقی نیست.\nلطفا عدد جدید وارد کنید:")
            else:
                await update.message.reply_text("عدد وارد شده بزرگ تر از تعداد خط ها متن است.\nلطفا مجدد عدد را وارد کنید:")
                return GET_FILE_LOTTARY_4
        elif num == "برگشت❌🔙":
            await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
            return START_MESSAGE
        else:
            await update.message.reply_text("عدد وارد شده صحیح نمی باشد.\nلطفا دوباره تعداد برندگان را وارد کنید.")
            return GET_FILE_LOTTARY_4
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK
        
async def bog(update:Update, context:ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(update.effective_chat.id , "🤨", reply_to_message_id=update.effective_message.id)



#______________________unknown message____________________
async def unknown_message(update:Update, context:ContextTypes.DEFAULT_TYPE):
    if await get_join_ok_2(update, context):
        target_chat_id = context.chat_data.get("target_chat_id")


        if target_chat_id:
            if update.message.text == "برگشت❌🔙":
                await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
                return START_MESSAGE
            
            await context.bot.send_message(chat_id=target_chat_id, text="پیام برای شما از طرف یک ناشناس :")
            # ارسال پیام متنی
            if update.message.text:
                await context.bot.send_message(chat_id=target_chat_id, text=update.message.text)

            # ارسال عکس
            elif update.message.photo:
                photo_file_id = update.message.photo[-1].file_id  # بزرگ‌ترین کیفیت عکس
                await context.bot.send_photo(chat_id=target_chat_id, photo=photo_file_id, caption=update.message.caption)

            # ارسال ویدئو
            elif update.message.video:
                video_file_id = update.message.video.file_id
                await context.bot.send_video(chat_id=target_chat_id, video=video_file_id, caption=update.message.caption)

            # ارسال سند (فایل)
            elif update.message.document:
                document_file_id = update.message.document.file_id
                await context.bot.send_document(chat_id=target_chat_id, document=document_file_id, caption=update.message.caption)

            # ارسال صدای صوتی
            elif update.message.audio:
                audio_file_id = update.message.audio.file_id
                await context.bot.send_audio(chat_id=target_chat_id, audio=audio_file_id, caption=update.message.caption)

            # ارسال صدای ضبط شده (voice message)
            elif update.message.voice:
                voice_file_id = update.message.voice.file_id
                await context.bot.send_voice(chat_id=target_chat_id, voice=voice_file_id)

        else:
            await update.message.reply_text("Target chat ID is not set.")

        await context.bot.send_message(update.effective_chat.id, "پیام شما با موفقیت ارسال شد.✅", reply_to_message_id=update.effective_message.id)
        await context.bot.send_message(update.effective_chat.id, " منوی اصلی:", reply_markup=replykeyboard)
        return START_MESSAGE
    else:
        x = await get_join(update, context)
        if x :
            return GET_JOIN_OK

#___________help__________
async def help_handlr(update:Update, context:ContextTypes.DEFAULT_TYPE):
    txt = update.effective_message.text
    if txt == "/sms":
        await update.message.reply_text("""⚠️هر گونه استفاده نادرست از این بخش مانند مزاحمت، ازار ،اذیت و....تیم ما هیچ مسئولیتی را نمی پذیرد و فقط این بات جنبه شوخی دارد ⚠️\n\n\n🔴اسمس بمبر ⬅️ پس از ارسال شماره صحیح به بات که با صفر شروع شود بین ۲۰ تا۲۵ پیامک به سرعت شروع به ارسال به آن شماره می شود.\n\n\n\n🔴اسمس بمبر ویژه ⬅️ در این بخش فایلی برای شما ارسال می شود که با اجرای روی کامپیوتر یک شماره از شما می گیرد و سپس شروع به ارسال پیام به آن شماره می کند و دگر این فایل دست شما است و هر چند بار با هر شماره ای بدون شلوغ بودن سرور می توانید این کار را انجام دهید⚠️البته سرعت اینترنت شما در ارسال پیام نیز مهم می باشد⚠️""")
    elif txt == "/file":
        await update.message.reply_text("""🟢در این بخش چند فایل ساده فان یا کاربردی برای اجرای روی سیستم ارسال می شود🟢\n\n\n🔴برنامه قرعه‌کشی ⬅️ پس از ارسال فایل و اجرای آن می توان فایل مورد نظر(با فرمت txt) را روی سیستم انتخاب کرد و سپس تعداد برندگان خواسته شده را نیز وارد کرد و بات هر خط را یک اسم در نظر گرفته و از بین خط ها برابر تعداد برندگان به صورت شانسی برنده را مشخص کرده. این فایل برای کسانی که پیچ اینستگرام و یا ... دارند توصیه می شود\n\n\n🔴فایل اسمس بمبر ⬅️ در این بخش فایلی برای شما ارسال می شود که با اجرای روی کامپیوتر یک شماره از شما می گیرد و سپس شروع به ارسال پیام به آن شماره می کند و دگر این فایل دست شما است و هر چند بار با هر شماره ای بدون شلوغ بودن سرور می توانید این کار را انجام دهید⚠️البته سرعت اینترنت شما در ارسال پیام نیز مهم می باشد⚠️""")
    elif txt == "/service":
        await update.message.reply_text("""🔴دانلود از یوتیوب ⬅️ با ارسال لینک ویدیو در یوتیوب فایل دانلود شده و سپس ارسال شده\n\n\n🔴دانلود از تیک تاک ⬅️ با ارسال لینک ویدیو، در تیک تاک فایل دانلود می شود و برای شما ارسال می شود\n\n\n🔴تبدیل متن به صدا ⬅️ شما می توانید با انتخاب جنسیت مورد نظر و سپس ارسال متن خود ،آن متن را با استفاده از هوش مصنوعی به صدا تبدیل کنید.\n\n\n🔴تولید qrcode ⬅️ متن یا لینک را ارسال کرده و سپس qrcode را تحویل گرفته\n\n\n🔴دریافت فایل قرعه‌کشی ⬅️ در این بخش یا با ارسال فایل (txt یا pdf) و یا به صورت پیام متنی ، در هر کدام متن خط به خط جدا شده و سپس با وارد کردن تعداد برندگان خواسته شده، از بین خط ها به صورت شانسی برنده انتخاب می شود""")
    elif txt == "/virus":
        await update.message.reply_text("🔴در این بخش چند ویروس برای اجرای روی کامپیوتر ارسال می شود که جنبه فان دارد🔴\n\n⚠️⛔️هر گونه استفاده نادرست از این ویروس ها به خصوص ویروس کروم مانند ازار ،اذیت، سواستفاده و ... به عهده تیم ما نمی باشد و فقط جنبه سرگرمی و فان دارد⛔️⚠️\n\n\n🛑چرخش صفحه ⬅️ با اجرای این فایل روی سیستم صفحه مانیتور برای ۱۰۰ برای شروع و چرخش می کند\n\n\n 🛑ساخت فولدر ⬅️ با اجرای فایل روی سیستم ۱۰۰۰ پوشه خالی ایجاد می شود\n\n\n🛑باز کردن برنامه ⬅️ با اجرای این فایل روی سیستم ۳۰۰ برنامه به سرعت باز می شود و کامپیوتر فرد هنگ می کند\n\n\n🛑خاموش روشن مانيتور ⬅️ با اجرای این فایل صفحه دسکتاپ خاموش می شود و سپس به صفحه رمز می رود و با زدن رمز دوباره صفحه قفل می شود و باید رمز را زد ، این روند ۵۰۰ بار تکرار می شود\n\n\n🔴باز کردن وب های مختلف ⬅️ با اجرای این فایل روی کامپیوتر، صفحه گوگل باز می شود و سپس ۶۰۰ صفحه وب مختلف با محتوای فان باز می شود")
    elif txt == "/link":
        await update.message.reply_text("🟢لینک دعوتی به شما ارسال می شود و با ارسال آن برای دوستانتان و سپس با کلیک دوستانتان روی آن و start زدن ، شما می توانید از بعضی قابلیت های ویژه بات استفاده کنید")
    elif txt == "/support":
        await update.message.reply_text("🟢ای دی تلگرام به شما داده می شود که با پیام دادن به ان می توانید مشکلات پیش آمده در فایل ها یا بات را پیگیری کنید و نیز می توانید پیشنهادات و نظرات خود را به تیم ما بدهید.")
    elif txt == "/unknownMessage":
        await update.message.reply_text("🔴پیام‌ ناشناس ⬅️ در این بخش به شما لینکی داده می شود که با ارسال آن به افراد موردنظرتان ، افراد می توانند به صورت ناشناس پیام مورد نظرشان را به شما از طریق لینک دریافتی به شما بدهند.")
    else:
        await context.bot.send_message(update.effective_chat.id, f"سلام{update.effective_chat.first_name} عزیز.👋👋👋\nچه کاری می توانم برایت انجام دهم؟",
                                       reply_markup=replykeyboard, reply_to_message_id=update.effective_message.id)
        return START_MESSAGE


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "مشکلی پیش امده لطفا بعدا تلاش کنید", reply_markup=ReplyKeyboardRemove()
    )
    

def main():
    app = Application.builder().token(tkn).build()
    
    conv_handler = ConversationHandler(entry_points=[CommandHandler("start", start_command), MessageHandler(filters.TEXT, message_handler)], 
                                       states={START_MESSAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               SMS: [MessageHandler(filters.TEXT & ~filters.COMMAND, sms_handler), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)], 
                                               GET_NUMBNER: [MessageHandler(filters.Regex(r'^\+?[\d\s\-()+.]{10,14}$') & ~filters.COMMAND, send_sms_bomder), CommandHandler("start", start_command), MessageHandler(filters.TEXT, sms_handler), MessageHandler(filters.ALL, bog)],
                                               VIRUS: [MessageHandler(filters.TEXT & ~filters.COMMAND, virus_handler), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_EMAIL: [CallbackQueryHandler(make_virus_chrom), MessageHandler(filters.TEXT & ~filters.COMMAND, virus_handler), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_EMAIL_OK: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_ok_eamil), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
#                                               CREAT_PHOTO: [MessageHandler(filters.TEXT & ~filters.COMMAND, create_photo), CommandHandler("start", start_command)],
                                               FILE: [MessageHandler(filters.TEXT & ~filters.COMMAND, files_handler), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               SERVIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, servic_handler), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               YOUTUBE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_link_youtube), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)], 
                                               TIKTOK: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_link_tiktok), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)], 
                                               TEXT_TO_SPEECH: [MessageHandler(filters.TEXT & ~filters.COMMAND, text_to_speech), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)], 
                                               TEXT_TO_SPEECH_2: [MessageHandler(filters.TEXT & ~filters.COMMAND, text_to_speech2), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)], 
                                               GET_FILE_LOTTARY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_file_lottary), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)], 
                                               GET_FILE_LOTTARY_1: [MessageHandler(filters.Document.ALL & ~filters.COMMAND, get_file_lottary_1), CommandHandler("start", start_command), MessageHandler(filters.TEXT, get_file_lottary), MessageHandler(filters.ALL, bog)],
                                               GET_FILE_LOTTARY_2: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_file_lottary_2), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_FILE_LOTTARY_3: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_file_lottary_3), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_FILE_LOTTARY_4: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_file_lottary_4), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_QRCODE_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_textqrcode), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_JOIN_OK: [CallbackQueryHandler(get_join_ok), MessageHandler(filters.ALL & ~filters.COMMAND, get_join)],
                                               INVITE_LINK: [MessageHandler(filters.TEXT, send_invite), CommandHandler("start", start_command), MessageHandler(filters.ALL, bog)],
                                               GET_MESSAGE_TO_FORWARD: [MessageHandler(filters.ALL & ~filters.COMMAND, unknown_message), CommandHandler("start", start_command)],
                                               HELP: [CommandHandler("sms", help_handlr), CommandHandler("file", help_handlr), CommandHandler("service", help_handlr), CommandHandler("virus", help_handlr), CommandHandler("unknownMessage", help_handlr), CommandHandler("support", help_handlr), CommandHandler("link", help_handlr), CommandHandler("start", start_command),MessageHandler(filters.TEXT, message_handler), MessageHandler(filters.ALL, bog)]},
                                               fallbacks=[CommandHandler("cancel", cancel)])
    app.add_handler(conv_handler)
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ =="__main__":
    main()
