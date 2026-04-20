import sys
import traceback
import os
from dotenv import load_dotenv

from aiohttp import web
from botbuilder.core import (
    BotFrameworkAdapter,
    BotFrameworkAdapterSettings,
    TurnContext,
)
from botbuilder.schema import Activity
from bot import MyRagBot

# Load environment variables
load_dotenv()

# ------------------------------------------------------------------------
# 1. CREDENTIALS (UPDATED - SECURE)
# ------------------------------------------------------------------------
CONFIG = {
    "MicrosoftAppId": os.getenv("APP_ID"),
    "MicrosoftAppPassword": os.getenv("APP_PASSWORD"),
    "MicrosoftAppTenantId": os.getenv("APP_TENANT_ID")
}

print("=== BOT STARTUP CHECK ===")
print(f"App ID: {CONFIG['MicrosoftAppId']}")
print(f"Tenant ID: {CONFIG['MicrosoftAppTenantId']}")
print("========================")

# ------------------------------------------------------------------------
# 2. ADAPTER SETUP (NO CHANGE)
# ------------------------------------------------------------------------
settings = BotFrameworkAdapterSettings(
    app_id=CONFIG["MicrosoftAppId"],
    app_password=CONFIG["MicrosoftAppPassword"],
    channel_auth_tenant=CONFIG["MicrosoftAppTenantId"]
)

ADAPTER = BotFrameworkAdapter(settings)
BOT = MyRagBot()

# ------------------------------------------------------------------------
# 3. HTTP ENDPOINT (NO CHANGE)
# ------------------------------------------------------------------------
async def messages(req: web.Request) -> web.Response:
    if "application/json" not in req.headers.get("Content-Type", ""):
        return web.Response(status=415)

    try:
        body = await req.json()
        activity = Activity().deserialize(body)
        auth_header = req.headers.get("Authorization", "")

        await ADAPTER.process_activity(activity, auth_header, BOT.on_turn)
        
        return web.Response(status=200)

    except Exception as e:
        print("❌ Error handling request")
        traceback.print_exc(file=sys.stderr)
        return web.Response(status=500, text=str(e))

# ------------------------------------------------------------------------
# 4. SERVER SETUP (NO CHANGE)
# ------------------------------------------------------------------------
def main():
    app = web.Application()
    app.router.add_post("/api/messages", messages)
    
    print("Bot running on http://0.0.0.0:3978")
    web.run_app(app, host="0.0.0.0", port=3978)

if __name__ == "__main__":
    main()