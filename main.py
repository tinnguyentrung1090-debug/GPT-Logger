from fastapi import FastAPI, Request
from google.oauth2 import service_account
from googleapiclient.discovery import build
import os

app = FastAPI()

# Biến môi trường
SPREADSHEET_ID = os.environ.get("SPREADSHEET_ID")
SHEET_NAME = "ChatHistory"
RANGE_NAME = f"{SHEET_NAME}!A:E"

# Load credentials từ file JSON (khi chạy local)
if os.path.exists("service_account.json"):
    creds = service_account.Credentials.from_service_account_file(
        "service_account.json",
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
else:
    # Dùng biến môi trường trên Render
    import json
    creds_dict = json.loads(os.environ["GOOGLE_CREDS_JSON"])
    creds = service_account.Credentials.from_service_account_info(
        creds_dict,
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )

@app.post("/log")
async def log_chat(request: Request):
    data = await request.json()

    values = [[
        "",  # Google Sheet sẽ tự ghi thời gian nếu bạn dùng hàm =NOW() ở cột A
        data.get("sessionId", ""),
        data.get("userMessage", ""),
        data.get("gptReply", ""),
        data.get("intent", "")
    ]]

    service = build("sheets", "v4", credentials=creds)
    sheet = service.spreadsheets()

    sheet.values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=RANGE_NAME,
        valueInputOption="RAW",
        body={"values": values}
    ).execute()

    return {"status": "success"}
