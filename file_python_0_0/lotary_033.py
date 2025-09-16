import random
from pdfminer.high_level import extract_text

def random_winner(path:str, num:int):
    if path.split(".")[1] == "txt":
        try:
            with open(path, "r", encoding="utf-8") as file:
                lines = file.readlines()
        except:
            return 1, "در فایل فرستاده شده مشکل پیش امده.\n لطفا یک فایل دگر ارسان کنید."
        lines = [line.strip() for line in lines]
        if len(lines) < num:
            return 2, "تعداد برنده ها بیشتر از تعداد خط های فایل است.\nلطفا یک عدد کوچک تر وارد کنید."
        if num > 30:
            return 4, "عدد وارد شده منطقی نیست.\nلطفا عدد جدید وارد کنید:"
        win_line = random.sample(lines, num)
        return 3, win_line
    
    elif path.split(".")[1] == "pdf":
        try:
            text = extract_text(path)
            lines = text.split("\n")
        except:
            return 1, "در فایل فرستاده شده مشکل پیش امده.\n لطفا یک فایل دگر ارسان کنید."
        
        lines = [line for line in lines if line.strip()]

        if len(lines) < num:
            return 2, "تعداد برنده ها بیشتر از تعداد خط های فایل است.\nلطفا یک عدد کوچک تر وارد کنید."
        
        if num > 30:
            return 4, "عدد وارد شده منطقی نیست.\nلطفا عدد جدید وارد کنید:"
        
        win_line = random.sample(lines, num)
        return 3, win_line
    else:
       1, "در فایل فرستاده شده مشکل پیش امده.\n لطفا یک فایل دگر ارسان کنید." 