import discord
from discord.ext import commands
from flask import Flask, request
import threading
import os
from dotenv import load_dotenv

# ===== Setting =====
load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
DISCORD_CHANNEL_ID = int(os.getenv("DISCORD_CHANNEL_ID"))  # 공지 보낼 채널 ID

# ===== Discord =====
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

announce_channel: discord.TextChannel | None = None

@bot.event
async def on_ready():
    global announce_channel
    print(f"봇 로그인 완료: {bot.user}")

    try:
        announce_channel = await bot.fetch_channel(DISCORD_CHANNEL_ID)
        print(f"공지 채널 연결 완료: {announce_channel.name}")
    except Exception as e:
        print("채널을 찾지 못했습니다:", e)

# ===== Flask =====
app = Flask(__name__)

@app.route("/mattermost", methods=["POST"])
def from_mattermost():
    # JSON / form 자동 처리
    if request.is_json:
      data = request.get_json()
    else:
      data = request.form.to_dict()

    text = data.get("text", "(내용 없음)")
    username = data.get("user_name", "Mattermost")

    if announce_channel:
        bot.loop.create_task(
            announce_channel.send(
                f"@everyone\n"
                f"📢 **Mattermost 공지**\n"
                f"보낸 사람: `{username}`\n\n"
                f"{text}"
            )
        )
        return "ok", 200

    return "discord channel not ready", 500

def run_web():
    app.run(host="0.0.0.0", port=5001)

# Flask 서버를 디스코드 봇과 동시에 실행
threading.Thread(target=run_web, daemon=True).start()

# ===== Run =====
bot.run(DISCORD_TOKEN)