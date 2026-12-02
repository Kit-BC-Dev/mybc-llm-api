
import httpx
import pandas as pd
import json

from pathlib import Path

from app.core.config import settings
from app.rules.directory_rule import DirectoryLLMRules


class LLMService:

    def __init__(self):

        self.api_key = settings.GEMINI_API_KEY
        self.base_url = settings.GEMINI_BASE_URL.rstrip("/")
        self.model = settings.GEMINI_MODEL

        self.categories_path = (
            Path(__file__).resolve().parent.parent
            / "csvs"
            / "categories.xlsx"
        )

        self.categories = self.load_categories()

        self.category_lookup = {
            category.casefold(): category
            for category in self.categories
        }

        self.rules = DirectoryLLMRules(self.categories)

    def load_categories(self):

        df = pd.read_excel(self.categories_path)

        return (
            df.iloc[:, 0]
            .dropna()
            .astype(str)
            .str.strip()
            .loc[lambda values: values != ""]
            .drop_duplicates()
            .tolist()
        )

    async def get_llm_response(self, prompt):

        url = (
            f"{self.base_url}/models/"
            f"{self.model}:generateContent"
        )

        payload = {
            "systemInstruction": {
                "parts": [
                    {
                        "text": self.rules.directory_prompt
                    }
                ]
            },

            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ],

            "generationConfig": {
                "maxOutputTokens": 300,
                "responseMimeType": "application/json",

                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "categories": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        },
                        "address": {
                            "type": "STRING"
                        },
                        "near_me": {
                            "type": "BOOLEAN"
                        }
                    },
                    "required": [
                        "categories",
                        "address",
                        "near_me"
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

            # Validate categories against Excel.
            filtered_categories = []

            for category in llm_response.get("categories", []):

                category = str(category).strip()

                matched_category = self.category_lookup.get(
                    category.casefold()
                )

                if (
                    matched_category
                    and matched_category not in filtered_categories
                ):
                    filtered_categories.append(matched_category)

            return {
                "categories": filtered_categories,

                "address": str(
                    llm_response.get("address", "")
                ).strip(),

                "near_me": (
                    llm_response.get("near_me", False) is True
                )
            }
