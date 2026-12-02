import httpx
import json

from app.core.config import settings
from app.rules.profanity_rule import ProfanityRules


class ProfanityCheckerService:

    def __init__(self):

        self.api_key = settings.GEMINI_API_KEY
        self.base_url = settings.GEMINI_BASE_URL.rstrip("/")
        self.model = settings.GEMINI_MODEL

        self.rules = ProfanityRules()

    async def check_profanity(self, text):

        if not text or not text.strip():

            return {
                "is_profane": False,
                "matched_words": [],
                "reason": "Empty text",
                "confidence": 1.0
            }

        if len(text) > 10000:

            raise ValueError(
                "Text exceeds the maximum allowed length."
            )

        url = (
            f"{self.base_url}/models/"
            f"{self.model}:generateContent"
        )

        payload = {

            "systemInstruction": {
                "parts": [
                    {
                        "text": self.rules.get_prompt()
                    }
                ]
            },

            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": text
                        }
                    ]
                }
            ],

            "generationConfig": {

                "maxOutputTokens": 500,

                "temperature": 0,

                "responseMimeType": "application/json",

                "responseSchema": {

                    "type": "OBJECT",

                    "properties": {

                        "is_profane": {
                            "type": "BOOLEAN"
                        },

                        "matched_words": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        },

                        "reason": {
                            "type": "STRING"
                        },

                        "confidence": {
                            "type": "NUMBER"
                        }
                    },

                    "required": [
                        "is_profane",
                        "matched_words",
                        "reason",
                        "confidence"
                    ]
                }
            }
        }

        timeout = httpx.Timeout(
            connect=10.0,
            read=60.0,
            write=30.0,
            pool=10.0
        )

        async with httpx.AsyncClient(timeout=timeout) as client:

            response = await client.post(
                url,
                headers={
                    "x-goog-api-key": self.api_key,
                    "Content-Type": "application/json"
                },
                json=payload
            )

            if response.is_error:

                raise RuntimeError(
                    f"Gemini API Error ({response.status_code}): "
                    f"{response.text}"
                )

            result = response.json()

            candidates = result.get("candidates", [])

            if not candidates:

                raise ValueError(
                    "Gemini returned no response candidates."
                )

            candidate = candidates[0]

            parts = (
                candidate
                .get("content", {})
                .get("parts", [])
            )

            response_text = "".join(
                part.get("text", "")
                for part in parts
            )

            if not response_text:

                raise ValueError(
                    "Gemini returned an empty response."
                )

            llm_response = json.loads(response_text)

            return {

                "is_profane": (
                    llm_response.get("is_profane") is True
                ),

                "matched_words": [
                    str(word)
                    for word in llm_response.get(
                        "matched_words", []
                    )
                ],

                "reason": str(
                    llm_response.get("reason", "")
                ).strip(),

                "confidence": llm_response.get(
                    "confidence", 0.0
                )
            }