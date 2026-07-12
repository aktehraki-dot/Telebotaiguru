import os
import telebot
from flask import Flask
from openai import OpenAI
from threading import Thread

# 1. Setup Environment Variables
BOT_TOKEN = os.getenv('BOT_TOKEN')
HF_TOKEN = os.getenv('HF_TOKEN')

# 2. Initialize AI Client (DeepSeek via Hugging Face Router)
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)

# 3. Initialize Telegram Bot
bot = telebot.TeleBot(BOT_TOKEN)

# 4. Flask Web Server (To keep Render happy)
app = Flask(__name__)

@app.route('/')
def home():
    return "Ajay Bot is running 24/7!"

def run_flask():
    # Render uses port 10000 by default or provides a PORT env
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# 5. AI Chat Function
def get_ai_response(user_input):
    try:
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {"role": "user", "content": user_input},
            ],
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        print(f"Error: {e}")
        return "I am currently busy, please try again in a moment."

# 6. Telegram Handlers

# Logic for "Hello" and general chatting
@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    text = message.text.lower().strip()
    
    # Specific response for 'hello'
    if text == "hello":
        bot.reply_to(message, "hi my name is ajay and how can I help you.")
        return

    # Logic for Groups: Respond if mentioned or if it's a private chat
    bot_username = bot.get_me().username
    is_private = message.chat.type == 'private'
    is_mentioned = f"@{bot_username}" in message.text

    if is_private or is_mentioned:
        # Remove the bot's tag from the message for the AI
        clean_text = message.text.replace(f"@{bot_username}", "").strip()
        
        bot.send_chat_action(message.chat.id, 'typing')
        response = get_ai_response(clean_text)
        bot.reply_to(message, response)

# Handle Channel Posts
@bot.channel_post_handler(func=lambda post: True)
def handle_channels(post):
    text = post.text.lower().strip()
    
    if text == "hello":
        bot.send_message(post.chat.id, "hi my name is ajay and how can I help you.")
    else:
        bot.send_chat_action(post.chat.id, 'typing')
        response = get_ai_response(post.text)
        bot.send_message(post.chat.id, response)

# 7. Run Bot and Server
if __name__ == "__main__":
    # Start the Flask server in a separate thread
    flask_thread = Thread(target=run_flask)
    flask_thread.start()

    # Start the Telegram Bot
    print("Ajay bot is starting...")
    bot.infinity_polling(allowed_updates=['message', 'channel_post'])
