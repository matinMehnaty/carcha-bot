import requests
import random

def text_to_speech_api(gender:str, tts_text:str):
    api_key = "DbSC9vo8Te45fcd4a4f19408a61d96718c1804273kTFUlYfEZ"
    url = "https://www.speakatoo.com/api/v1/voiceapi"
    if gender == "male":
        resource_ids = "J12Oga5TK89b0c29fbff4cf7c8c97d2d8bd0818afVJEx2NO7L"
    elif gender == "female":
        resource_ids = "a14S8unZm89b0c29fbff4cf7c8c97d2d8bd0818afB7kVAvU6P"
    else:
        return False, "خطایی در انتخاب جنسیت به وجود امده است.", ""
    
    data = {
        "username": "carchabotsend@gmail.com",
        "password": "Carcha.1245",
        "tts_title": "Test Speech",
        "ssml_mode": "0",
        "tts_engine": "neural",
        "tts_format": "mp3",
        "tts_text": tts_text,
        "tts_resource_ids": resource_ids,
        "synthesize_type": "save"
    }

    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            response_json = response.json()
            
            if response_json.get("result") and "tts_uri" in response_json:
                tts_uri = response_json["tts_uri"]

                # 🔹 دریافت gender و name از voice_name
                voice_name = response_json.get("voice_name", "Unknown").split(", ")
                gender = voice_name[0] if len(voice_name) > 0 else "Unknown"
                name = voice_name[1] if len(voice_name) > 1 else "Unknown"

                # 🔹 تولید شماره رندوم سه‌رقمی
                random_id = random.randint(100, 999)

                # 🔹 نام فایل با فرمت gender_name_id.mp3
                output_file = f"{gender}_{name}_{random_id}.mp3"

                # 🔹 دانلود فایل صوتی از لینک
                audio_response = requests.get(tts_uri)

                if audio_response.status_code == 200:
                    with open(output_file, "wb") as file:
                        file.write(audio_response.content)
                    print(f"✅ Speech synthesis successful! File saved as: {output_file}")
                    return True, "", output_file
                else:
                    print(f"❌ Error downloading file: {audio_response.status_code}")
                    return False, "در دانلود صدا مشکلی پیش امده است.\nلطفا بعدا تلاش کنید."
            else:
                print(f"❌ Error: API response does not contain 'tts_uri'. Full response: {response_json}")
                return False, "مشکلی پیش امده است.\nلطفا بعدا تلاش کنید ", ""
        else:
            print(f"❌ Error: {response.status_code} - {response.json()}")
            return False, "مشکلی پیش امده است.\nلطفا بعدا تلاش کنید ", ""
    
    except requests.exceptions.RequestException as e:
        print(f"⚠️ An error occurred: {e}")
        return False, "مشکلی پیش امده است.\nلطفا بعدا تلاش کنید ", ""


