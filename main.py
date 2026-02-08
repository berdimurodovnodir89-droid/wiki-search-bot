from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from telegram import Update
import requests

TOKEN = "8298552761:AAFZOFA4kqoRlEfR4a1TfqTfRsnRnxv5-E0"  # BotFather'dan olgan tokeningizni shu yerga qo'ying

def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "Assalom aleykum! Wikipedia botga xush kelibsiz.\n"
        "Qidirish uchun yozing: /search Python"
    )

def search(update: Update, context: CallbackContext, search_text=None):
    """
    Wikipedia qidiruv funksiyasi.
    search_text berilsa shuni qidiradi, aks holda foydalanuvchi xabaridan oladi.
    """
    if search_text is None:
        text = update.message.text.strip()
        if text.lower().startswith("/search"):
            search_text = text[len("/search"):].strip()
        else:
            search_text = text

    if not search_text:
        update.message.reply_text("So'z yozing! Misol: /search Python")
        return

    url = "https://uz.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": search_text,
        "format": "json"
    }
    headers = {"User-Agent": "WikipediaSearchBot/1.0"}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        result = response.json()
        links = result.get("query", {}).get("search", [])

        if not links:
            update.message.reply_text("Hech narsa topilmadi. /search bilan yana urinib ko‘ring.")
            return

        title = links[0]["title"]
        snippet = links[0]["snippet"].replace("<span class=\"searchmatch\">", "").replace("</span>", "")
        page_url = f"https://uz.wikipedia.org/wiki/{title.replace(' ', '_')}"

        # Matn xabari
        update.message.reply_text(f"Topildi: {title}\n\n{snippet}\n\n🔗 {page_url}")

        # Maqola media (rasm va video)
        media_params = {
            "action": "query",
            "titles": title,
            "prop": "pageimages|images",
            "format": "json",
            "pithumbsize": 500
        }
        media_response = requests.get(url, params=media_params, headers=headers, timeout=10).json()
        pages = media_response.get("query", {}).get("pages", {})

        image_sent = False
        for page_id in pages:
            page = pages[page_id]
            # Rasm yuborish
            if "thumbnail" in page:
                update.message.reply_photo(photo=page["thumbnail"]["source"])
                image_sent = True
            # Video yuborish
            if "images" in page:
                for img in page["images"]:
                    if img["title"].lower().endswith((".mp4", ".webm", ".ogg")):
                        video_file = f"https://upload.wikimedia.org/wikipedia/commons/{img['title'].split(':')[1]}"
                        update.message.reply_video(video=video_file)
                        break  # faqat birinchi video
            break  # faqat birinchi page

        # Agar rasm yoki video bo'lmasa, hech nima yubormaydi, faqat matn va havola
    except requests.exceptions.RequestException:
        update.message.reply_text("Internetga ulanishda xatolik yuz berdi.")

def handle_message(update: Update, context: CallbackContext):
    """
    Oddiy xabarlar uchun handler.
    /search yoki boshqa komandalar bilan to'qnashmaydi.
    """
    text = update.message.text.strip()
    if text.startswith("/"):
        return  # komandalar uchun hech narsa qilmaymiz
    search(update, context, search_text=text)

def main():
    updater = Updater(TOKEN, use_context=True)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("search", search))
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
