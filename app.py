import os
import requests
import sqlite3
import re
from flask import Flask, request, jsonify, send_from_directory, redirect, url_for, session, make_response
from flask_cors import CORS
from google.oauth2 import id_token
from google.auth.transport import requests as grequests
from cerebras.cloud.sdk import Cerebras
from database import init_db, save_settings_to_db

# ---------------- CONFIG & INIT ----------------

app = Flask(__name__)
app.secret_key = "FYP_SUPER_SECURE_KEY_123"
CORS(app)

# 🚀 ADDED LOGIC: Create Usage Table if not exists
def init_usage_db():
    conn = sqlite3.connect('project_data.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS user_usage
                      (email TEXT PRIMARY KEY, message_count INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

init_usage_db() # Run initialization
init_db()

ACCESS_TOKEN = #"EAAWUFlk549YBQ0DhuDO804hGAelwPdV3qaZAZAJhPhx6wDmKupaZCwKFJYyyp3hJuRqhjslOmytffYPFt1hZBP9o7UEEP46ZAVfmJkDkbrXKmCjTFDq61t3mkasETquT1Ru2Rm5c6ltUuJj4SjEoC56FZBu2IzVPcZAiy18doWAdQqMs0rpuwWZAMNNmgaZByr8RVZBDgZC3oNsPZAXwuGGdJwR5G5gOpA2lt0p6hCmTBaDjARaimIxQQNJkkg3pFZC8rYE20RDtkOW4zY0zitmKITsea"
PHONE_NUMBER_ID = #"985796771288730"
VERIFY_TOKEN = #"usman123"
SHOPIFY_ACCESS_TOKEN =# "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"

client = Cerebras(api_key=#"csk-pyhjp29mywrcp3kt3j36rtyemctp4n2pyex4xt54mve3m48h")

# ---------------- 🛡️ BROWSER CACHE CONTROL ----------------

def nocache(view):
    def no_cache_view(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '-1'
        return response
    no_cache_view.__name__ = view.__name__
    return no_cache_view

# ---------------- DATABASE FUNCTIONS ----------------

def save_chat(user_id, sender, message):
    try:
        conn = sqlite3.connect('project_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_history (user_id, sender, message)
            VALUES (?, ?, ?)
        ''', (user_id, sender, message))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"❌ Database Log Error: {e}")

# ---------------- SHOPIFY INTEGRATION ----------------

def fetch_shopify_products():
    shop_url = "https://fyp-ai-agent.myshopify.com/admin/api/2024-01/products.json"
    headers = {"X-Shopify-Access-Token": SHOPIFY_ACCESS_TOKEN}
    try:
        response = requests.get(shop_url, headers=headers)
        if response.status_code == 200:
            products = response.json().get('products', [])
            if not products:
                return "📦 Inventory Update\n\nOur catalog is empty right now. ✨"
            p_list = "|PRODUCT CATALOG|\n-------------------------\n\n"
            for p in products[:5]:
                title = p['title'].upper()
                price = p['variants'][0]['price']
                raw_desc = p['body_html'] if p['body_html'] else "No description."
                clean_desc = re.sub('<[^<]+?>', '', raw_desc)
                clean_desc = re.sub(r'\n\s*\n', '\n', clean_desc).strip()
                p_list += f"{title}\n📝 Description: {clean_desc[:100]}...\n💰 Price: {price} USD\n✅ Status: In Stock\n---------------------------\n\n"
            return p_list
        return "⚠️ System Notice: Unable to sync with store."
    except Exception as e:
        return f"❌ Connection Error: {str(e)}"

# ---------------- PAGE ROUTES (🛡️ Protected) ----------------

@app.route('/')
@nocache
def serve_login():
    session.clear()
    return send_from_directory('.', 'login.html')

@app.route('/dashboard')
@nocache
def serve_dashboard():
    if "user_id" not in session:
        return redirect(url_for('serve_login'))
    return send_from_directory('.', 'dashboard.html')

@app.route('/settings')
@nocache
def serve_settings():
    if "user_id" not in session:
        return redirect(url_for('serve_login'))
    return send_from_directory('.', 'settings.html')

# ---------------- API ROUTES ----------------

@app.route('/verify-token', methods=['POST'])
def verify_google_token():
    data = request.get_json()
    token = data.get("token")
    if not token:
        return jsonify({"status": "error", "message": "No token provided"}), 400
    try:
        idinfo = id_token.verify_oauth2_token(
            token,
            grequests.Request(),
            "705151495726-nttkqas9numoa651kpvp3tadaethpqkn.apps.googleusercontent.com"
        )
        session["user_id"] = idinfo.get("sub")
        # 🚀 ADDED: Store email in session to track usage by email
        session["user_email"] = idinfo.get("email")
        return jsonify({"status": "success", "email": idinfo.get("email"), "name": idinfo.get("name")})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

# 🚀 ADDED ROUTE: Fetch usage count for current user
@app.route('/get-usage', methods=['GET'])
def get_usage():
    email = session.get("user_email")
    if not email:
        return jsonify({"count": 0})

    conn = sqlite3.connect('project_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT message_count FROM user_usage WHERE email = ?", (email,))
    row = cursor.fetchone()
    conn.close()
    return jsonify({"count": row[0] if row else 0})

@app.route('/save-all-settings', methods=['POST'])
def save_all_settings():
    try:
        data = request.get_json()
        save_settings_to_db(
            data["whatsapp"]["wa_id"],
            data["whatsapp"]["wa_token"],
            data["ecommerce"]["store_type"],
            data["ecommerce"]["store_url"],
            data["ecommerce"]["store_key"]
        )
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/get-chat-history', methods=['GET'])
def get_history():
    conn = sqlite3.connect('project_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chat_history ORDER BY timestamp DESC")
    history = cursor.fetchall()
    conn.close()
    return jsonify(history)

@app.route("/chat", methods=["POST"])
def chat_with_ai():
    # 🚀 ADDED: Check usage by email from session
    email = session.get("user_email")
    if not email:
        return jsonify({"reply": "Session expired. Please login again."}), 401

    data = request.get_json()
    user_msg = data.get("message", "")
    if not user_msg:
        return jsonify({"reply": "Please type something!"})

    # 🚀 ADDED: Database Check for limit
    conn = sqlite3.connect('project_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT message_count FROM user_usage WHERE email = ?", (email,))
    row = cursor.fetchone()
    current_count = row[0] if row else 0

    if current_count >= 100:
        conn.close()
        return jsonify({"reply": "Your daily limit of 100 messages is over.", "limit_reached": True})

    try:
        save_chat("web_user", "user", user_msg)
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": user_msg}],
            model="llama3.1-8b",
        )
        ai_reply = response.choices[0].message.content
        save_chat("web_user", "bot", ai_reply)

        # 🚀 ADDED: Update usage count in Database
        new_count = current_count + 1
        cursor.execute("INSERT OR REPLACE INTO user_usage (email, message_count) VALUES (?, ?)", (email, new_count))
        conn.commit()
        conn.close()

        return jsonify({"reply": ai_reply, "new_count": new_count})
    except Exception as e:
        return jsonify({"reply": f"AI Error: {e}"})

# ---------------- WHATSAPP WEBHOOK (Aapka original code as it is) ----------------

@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403

@app.route("/webhook", methods=["POST"])
def receive_message():
    data = request.get_json()
    try:
        if data.get("object") == "whatsapp_business_account":
            for entry in data.get("entry", []):
                for change in entry.get("changes", []):
                    value = change.get("value", {})
                    if "messages" in value:
                        message = value["messages"][0]
                        from_number = message.get("from")
                        if message.get("type") == "text":
                            user_msg = message["text"]["body"]
                            user_msg_lower = user_msg.lower()
                            save_chat(from_number, "user", user_msg)
                            if any(word in user_msg_lower for word in ["product", "show", "shop", "items", "catalog"]):
                                ai_reply = fetch_shopify_products()
                            else:
                                response = client.chat.completions.create(messages=[{"role": "user", "content": user_msg}], model="llama3.1-8b")
                                ai_reply = response.choices[0].message.content
                            save_chat(from_number, "bot", ai_reply)
                            send_whatsapp_message(from_number, ai_reply)
    except Exception: pass
    return jsonify({"status": "ok"}), 200

def send_whatsapp_message(to_number, text):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to_number, "type": "text", "text": {"body": text}}
    requests.post(url, json=payload, headers=headers)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('serve_login'))

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)