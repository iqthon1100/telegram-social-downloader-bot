
import os
import re
import http.client
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load environment variables
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
RAPIDAPI_KEY = os.environ.get('RAPIDAPI_KEY')

if not TELEGRAM_BOT_TOKEN or not RAPIDAPI_KEY:
    print("Error: TELEGRAM_BOT_TOKEN or RAPIDAPI_KEY not set in environment variables.")
    exit(1)

# RapidAPI Host for Social Media Downloader
RAPIDAPI_HOST = "social-media-video-downloader-social-media-video-downloader-default.p.rapidapi.com"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text('مرحباً بك! أرسل لي رابط فيديو من TikTok, Instagram, YouTube, أو Pinterest وسأقوم بتحميله لك.')

async def download_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    url = update.message.text
    chat_id = update.message.chat_id

    await update.message.reply_text('جاري معالجة الرابط، يرجى الانتظار...')

    try:
        # Determine platform and call appropriate RapidAPI endpoint
        if "tiktok.com" in url:
            endpoint = "tiktok"
        elif "instagram.com" in url:
            endpoint = "instagram"
        elif "youtube.com" in url or "youtu.be" in url:
            endpoint = "youtube"
        elif "pinterest.com" in url or "pin.it" in url:
            endpoint = "pinterest"
        else:
            await update.message.reply_text('الرابط غير مدعوم. يرجى إرسال رابط من TikTok, Instagram, YouTube, أو Pinterest.')
            return

        conn = http.client.HTTPSConnection(RAPIDAPI_HOST)
        headers = {
            'x-rapidapi-key': RAPIDAPI_KEY,
            'x-rapidapi-host': RAPIDAPI_HOST
        }

        # For simplicity, we'll use a generic download endpoint if available or the specific one
        # The original bot used different endpoints for each, but this API might consolidate
        # We'll try a general approach first, then refine if needed.
        # The API documentation suggests a 'video-info' endpoint for all platforms.
        
        conn.request("GET", f"/video-info?url={url}", headers=headers)
        res = conn.getresponse()
        data = res.read()
        result = json.loads(data.decode("utf-8"))

        if result and result.get('status') == 'success' and result.get('data'):
            media_data = result['data']
            download_url = None
            
            # Prioritize video, then image
            if media_data.get('video'):
                download_url = media_data['video']
            elif media_data.get('image'):
                download_url = media_data['image']
            elif media_data.get('url'): # Some APIs might return a direct 'url' field
                download_url = media_data['url']
            
            if download_url:
                await update.message.reply_text(f"تم العثور على رابط التحميل:\n{download_url}")
            else:
                await update.message.reply_text('لم يتم العثور على رابط تحميل مباشر لهذا الفيديو/الصورة.')
        else:
            error_message = result.get('message', 'حدث خطأ أثناء معالجة الرابط.')
            await update.message.reply_text(f"عذراً، حدث خطأ: {error_message}")

    except Exception as e:
        print(f"Error: {e}")
        await update.message.reply_text(f"عذراً، حدث خطأ غير متوقع: {e}")

def main() -> None:
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_media))

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
