"""Safe local verification probe for Google Gemini API integration.

Checks whether GEMINI_API_KEY is configured locally in .env.
If configured with a real key, performs 1 minimal test probe to verify live model availability.
Never prints, displays, or logs secrets or API credentials.
"""

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from google import genai
from google.genai import errors, types

from app.core.config import get_settings
from app.core.logging import get_logger, redact_sensitive_text

logger = get_logger("verify_gemini_live")


def main() -> int:
    settings = get_settings()
    raw_key = settings.GEMINI_API_KEY.get_secret_value() if settings.GEMINI_API_KEY else ""
    model = settings.GEMINI_MODEL

    print("=" * 70)
    print("GovSchemes AI Agent - Google Gemini Live Integration Probe")
    print("=" * 70)
    print(f"Configured Model : {model}")
    print(f"Configured Provider : {settings.LLM_PROVIDER}")

    # Check key presence and placeholder status
    if not raw_key or raw_key.strip() in ("", "your_gemini_api_key_here"):
        print("\n[STATUS: BLOCKED - HUMAN ACTION REQUIRED]")
        print("GEMINI_API_KEY is currently missing or set to the default placeholder.")
        print("\nRequired Local Action:")
        print("1. Open your local '.env' file in the project root.")
        print("2. Set GEMINI_API_KEY to your valid Google AI Studio Gemini API key:")
        print("   GEMINI_API_KEY=AIzaSy...")
        print("3. Ensure GEMINI_MODEL is set to your desired model (e.g. gemini-3.1-flash-lite).")
        print("4. Re-run this verification probe: python scripts/verify_gemini_live.py")
        print("=" * 70)
        return 2

    print("\nLocal GEMINI_API_KEY detected. Initiating single minimal live probe call...")

    try:
        client = genai.Client(api_key=raw_key)
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.0,
        )
        response = client.models.generate_content(
            model=model,
            contents='Respond with a JSON object: {"status": "ok", "provider": "gemini"}',
            config=config,
        )
        print("\n[STATUS: VERIFIED]")
        print(f"Successfully received valid live response from model '{model}'.")
        print(f"Response Payload : {response.text.strip() if response.text else 'None'}")
        print("=" * 70)
        return 0

    except errors.ClientError as e:
        redacted_msg = redact_sensitive_text(str(e))
        code = getattr(e, "code", None)
        print("\n[STATUS: BLOCKED - CLIENT / MODEL ERROR]")
        if code in (401, 403) or "API_KEY_INVALID" in redacted_msg or "PERMISSION_DENIED" in redacted_msg:
            print("Authentication Failed: The provided GEMINI_API_KEY was rejected by Google GenAI.")
            print("Action: Verify your API key at https://aistudio.google.com/app/apikey")
        elif code == 404 or "NOT_FOUND" in redacted_msg:
            print(f"Model Not Found: The model '{model}' is unavailable for your project/key tier.")
            print("Action: Update GEMINI_MODEL in .env to an available model, e.g. gemini-2.5-flash.")
        elif code == 429 or "RESOURCE_EXHAUSTED" in redacted_msg:
            print("Quota Exceeded: The Google Gemini account has exceeded its rate or quota limit.")
        else:
            print(f"Gemini Client Error ({code}): {redacted_msg}")
        print("=" * 70)
        return 1

    except errors.ServerError as e:
        redacted_msg = redact_sensitive_text(str(e))
        print("\n[STATUS: BLOCKED - SERVER / NETWORK ERROR]")
        print(f"Google Gemini server error: {redacted_msg}")
        print("=" * 70)
        return 1

    except Exception as e:
        redacted_msg = redact_sensitive_text(str(e))
        print("\n[STATUS: BLOCKED - UNEXPECTED ERROR]")
        print(f"Live request failed: {redacted_msg}")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
