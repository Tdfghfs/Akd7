import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "7751115733:AAE5s_LjZfXtJlNm25J6cmdrGosJ-CFJZnQ"
GITHUB_USER = "YOUR_USERNAME"
GITHUB_REPO = "YOUR_REPO"
GITHUB_TOKEN = "YOUR_GITHUB_TOKEN"  # أنشئ Token على GitHub بصلاحيات repo

def github_upload(file_path, commit_msg):
    import base64
    file_name = os.path.basename(file_path)
    url = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/contents/files/{file_name}"
    with open(file_path,"rb") as f:
        content = f.read()
    data = {"message": commit_msg, "content": base64.b64encode(content).decode("utf-8")}
    headers = {"Authorization": f"token {GITHUB_TOKEN}"}
    r = requests.put(url,json=data,headers=headers)
    if r.status_code in [200,201]:
        return f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/main/files/{file_name}"
    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أرسل لي أي ملف ليتم رفعه على الموقع.")

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = update.message.document
    file_name = file.file_name
    file_desc = "لا يوجد وصف"
    file_path = f"/tmp/{file_name}"
    await file.get_file().download_to_drive(file_path)
    
    url = github_upload(file_path, f"Upload {file_name}")
    if url:
        data_url = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/contents/data.json"
        headers = {"Authorization": f"token {GITHUB_TOKEN}"}
        r = requests.get(data_url, headers=headers).json()
        import json, base64
        content = base64.b64decode(r["content"]).decode("utf-8")
        files = json.loads(content)
        files.append({"name": file_name, "desc": file_desc, "url": url})
        update_data = {"message": f"Add {file_name}", "content": base64.b64encode(json.dumps(files,indent=2).encode()).decode("utf-8"), "sha": r["sha"]}
        requests.put(data_url, headers=headers, json=update_data)
        await update.message.reply_text(f"تم رفع الملف! رابط التحميل المباشر:\n{url}")
    else:
        await update.message.reply_text("فشل رفع الملف!")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
app.run_polling()