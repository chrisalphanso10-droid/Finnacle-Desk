"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Step 1: Record start time
    start_time = time.time()
    
    # Step 2 & 3: Define nested function with retry decorator
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
    def _call_with_retry():
        """Call Gemini with retry logic."""
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        return response
    
    # Step 4: Call with exception handling
    try:
        response = _call_with_retry()
        
        # Extract reply text
        reply = response.text if response.text is not None else ""
        
        # Extract token counts from usage_metadata
        if response.usage_metadata is not None:
            usage_metadata = {
                "input_tokens": response.usage_metadata.prompt_token_count,
                "output_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": response.usage_metadata.total_token_count
            }
        else:
            logger.warning("Gemini response missing usage_metadata; defaulting token counts to 0")
            usage_metadata = {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0
            }
        
        # Step 5: Calculate duration
        end_time = time.time()
        duration = end_time - start_time
        
        # Step 6: Return result dictionary
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # After 3 failed attempts, raise our custom error
        end_time = time.time()
        duration = end_time - start_time
        logger.error(f"Gemini API call failed after 3 attempts: {type(e).__name__}")
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
