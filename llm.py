"""One place that talks to Groq: structured replies, timeouts and bounded retries."""

import logging
import time

import groq
from pydantic import ValidationError

import ratelimit
from utils import get_key

MODEL = "openai/gpt-oss-120b"
ATTEMPTS = 3
log = logging.getLogger("easyhire.llm")


class LLMError(Exception):
    """A message that is safe to show to the person."""


def strict_schema(model):
    """The JSON schema of a Pydantic model in the form Groq's strict mode accepts."""
    unsupported = ("title", "default", "minLength", "maxLength", "minItems", "maxItems", "minimum", "maximum")

    def tidy(node):
        if isinstance(node, list):
            return [tidy(item) for item in node]
        if not isinstance(node, dict):
            return node
        cleaned = {}
        for key, value in node.items():
            if key in ("properties", "$defs"):
                # These are names chosen by the model, not schema keywords.
                cleaned[key] = {name: tidy(child) for name, child in value.items()}
            elif key not in unsupported:
                cleaned[key] = tidy(value)
        if cleaned.get("type") == "object":
            cleaned["additionalProperties"] = False
            cleaned["required"] = list(cleaned.get("properties", {}))
        return cleaned

    return tidy(model.model_json_schema())


def ask(system, user, model_class, check=None, temperature=0.3, max_tokens=4000, sleep=time.sleep):
    """Return a validated model. `check` may raise ValueError to reject a reply and retry."""
    try:
        ratelimit.ai()
    except ratelimit.RateLimited as problem:
        raise LLMError(str(problem)) from None
    client = groq.Groq(api_key=get_key("GROQ_API_KEY"), timeout=60, max_retries=0)
    for attempt in range(1, ATTEMPTS + 1):
        wait = 2 ** attempt
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                temperature=temperature,
                reasoning_effort="low",
                max_completion_tokens=max_tokens,
                response_format={
                    "type": "json_schema",
                    "json_schema": {"name": model_class.__name__, "strict": True, "schema": strict_schema(model_class)},
                },
            )
            reply = model_class.model_validate_json(response.choices[0].message.content)
            if check:
                check(reply)
            return reply
        except (groq.AuthenticationError, groq.PermissionDeniedError):
            raise LLMError("The Groq key was not accepted. Check GROQ_API_KEY in your .env file.")
        except groq.RateLimitError as error:
            # Groq says how long to wait; never hold the page for more than 30 seconds at a time.
            header = error.response.headers.get("retry-after", "")
            wait = min(float(header), 30) if header.replace(".", "", 1).isdigit() else wait * 3
            log.warning("Groq rate limit, attempt %s", attempt)
        except (groq.APIError, ValidationError, ValueError, TypeError, IndexError) as error:
            # Only the kind of failure is logged: replies can hold resume or answer text.
            log.warning("Groq attempt %s failed: %s", attempt, type(error).__name__)
        if attempt < ATTEMPTS:
            sleep(wait)
    raise LLMError("The AI service could not finish that just now. Please wait a moment and click Try again.")
