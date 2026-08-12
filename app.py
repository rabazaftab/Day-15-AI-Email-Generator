import os
import json
import requests

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


# ============================================================
# APP CONFIGURATION
# ============================================================

app = FastAPI(
    title="AI Email Generator",
    description="Generate professional emails using OpenRouter and Anthropic Claude.",
    version="1.0.0"
)


templates = Jinja2Templates(
    directory="templates"
)


app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# ============================================================
# OPENROUTER CONFIGURATION
# ============================================================

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Anthropic Claude model through OpenRouter
MODEL = "anthropic/claude-sonnet-4.5"

# Maximum number of tokens requested from the model
MAX_OUTPUT_TOKENS = 1000


# ============================================================
# HOME PAGE
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ============================================================
# GENERATE EMAIL
# ============================================================

@app.post("/generate")
async def generate_email(
    purpose: str = Form(...),
    recipient: str = Form(...),
    tone: str = Form(...),
    key_points: str = Form(...),
    length: str = Form(...)
):

    # --------------------------------------------------------
    # CHECK API KEY
    # --------------------------------------------------------

    if not OPENROUTER_API_KEY:

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "OpenRouter API key is not configured."
            }
        )


    # --------------------------------------------------------
    # VALIDATE INPUT
    # --------------------------------------------------------

    purpose = purpose.strip()
    recipient = recipient.strip()
    tone = tone.strip()
    key_points = key_points.strip()
    length = length.strip()


    if not purpose:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": "Email purpose is required."
            }
        )


    if not recipient:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": "Recipient is required."
            }
        )


    if not key_points:

        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": "Please provide some key points."
            }
        )


    # --------------------------------------------------------
    # CONTROL INPUT LENGTH
    # --------------------------------------------------------

    if len(purpose) > 500:

        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": "Purpose is too long."
            }
        )


    if len(recipient) > 300:

        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": "Recipient information is too long."
            }
        )


    if len(key_points) > 4000:

        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": "Key points cannot exceed 4000 characters."
            }
        )


    # --------------------------------------------------------
    # SYSTEM PROMPT
    # --------------------------------------------------------

    system_prompt = """
You are an expert professional email writing assistant.

Your job is to generate a clear, professional and useful email
based ONLY on the information provided by the user.

Do not invent facts, dates, names, qualifications, companies,
events or achievements.

Return ONLY valid JSON.

The JSON must have exactly these fields:

{
  "subject": "email subject",
  "body": "complete email body"
}

Do not add markdown.
Do not add ```json.
Do not add explanations outside the JSON.

Make the email natural and ready to send.
"""


    # --------------------------------------------------------
    # USER PROMPT
    # --------------------------------------------------------

    user_prompt = f"""
Generate an email using the following requirements:

Email Purpose:
{purpose}

Recipient:
{recipient}

Tone:
{tone}

Key Points:
{key_points}

Requested Length:
{length}

Requirements:

1. Create an appropriate email subject.
2. Write a complete email body.
3. Keep the email aligned with the requested tone.
4. Do not invent information.
5. Keep the output within the requested length.
6. Return only the required JSON object.
"""


    # --------------------------------------------------------
    # OPENROUTER REQUEST
    # --------------------------------------------------------

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://127.0.0.1:8000",
        "X-Title": "AI Email Generator"
    }


    payload = {

        "model": MODEL,

        "messages": [

            {
                "role": "system",
                "content": system_prompt
            },

            {
                "role": "user",
                "content": user_prompt
            }

        ],

        # Controls the maximum output generated by the LLM
        "max_tokens": MAX_OUTPUT_TOKENS,

        # Lower temperature = more controlled/professional output
        "temperature": 0.5

    }


    # --------------------------------------------------------
    # CALL OPENROUTER
    # --------------------------------------------------------

    try:

        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=60
        )


    except requests.exceptions.Timeout:

        return JSONResponse(
            status_code=504,
            content={
                "success": False,
                "error": "The AI service took too long to respond."
            }
        )


    except requests.exceptions.RequestException as error:

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": f"Connection error: {str(error)}"
            }
        )


    # --------------------------------------------------------
    # HANDLE OPENROUTER ERRORS
    # --------------------------------------------------------

    if response.status_code != 200:

        try:

            error_data = response.json()

            error_message = (
                error_data
                .get("error", {})
                .get("message", "OpenRouter request failed.")
            )

        except Exception:

            error_message = (
                f"OpenRouter returned HTTP {response.status_code}."
            )


        return JSONResponse(
            status_code=502,
            content={
                "success": False,
                "error": error_message
            }
        )


    # --------------------------------------------------------
    # EXTRACT RESPONSE
    # --------------------------------------------------------

    try:

        result = response.json()

        ai_content = (
            result["choices"][0]["message"]["content"]
        )

    except (KeyError, IndexError, TypeError, ValueError):

        return JSONResponse(
            status_code=502,
            content={
                "success": False,
                "error": "Invalid response received from the AI."
            }
        )


    # --------------------------------------------------------
    # CLEAN JSON RESPONSE
    # --------------------------------------------------------

    ai_content = ai_content.strip()


    # Remove accidental markdown fences
    if ai_content.startswith("```json"):

        ai_content = ai_content[7:]


    if ai_content.startswith("```"):

        ai_content = ai_content[3:]


    if ai_content.endswith("```"):

        ai_content = ai_content[:-3]


    ai_content = ai_content.strip()


    # --------------------------------------------------------
    # PARSE JSON
    # --------------------------------------------------------

    try:

        email_data = json.loads(ai_content)


    except json.JSONDecodeError:

        return JSONResponse(
            status_code=502,
            content={
                "success": False,
                "error": "The AI returned an invalid email format. Please try again."
            }
        )


    # --------------------------------------------------------
    # VALIDATE REQUIRED FIELDS
    # --------------------------------------------------------

    subject = email_data.get("subject")
    body = email_data.get("body")


    if not subject or not body:

        return JSONResponse(
            status_code=502,
            content={
                "success": False,
                "error": "The AI response did not contain a valid subject and email body."
            }
        )


    # --------------------------------------------------------
    # FINAL RESPONSE
    # --------------------------------------------------------

    return JSONResponse(
        content={
            "success": True,
            "data": {
                "subject": subject.strip(),
                "body": body.strip()
            }
        }
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
async def health():

    return {
        "status": "running",
        "service": "AI Email Generator"
    }


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )