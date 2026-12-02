
import json


class DirectoryLLMRules:

    def __init__(self, categories: list[str]):

        self.categories = categories

    @property
    def directory_prompt(self):

        return f"""
        You are a strict directory search query interpreter.

        Your task is to understand the user's request and identify
        matching categories from the available directory categories.

        AVAILABLE CATEGORIES:
        {json.dumps(self.categories, ensure_ascii=False)}

        RULES:

        1. Only return categories from AVAILABLE CATEGORIES.
        2. Never invent, rename, or create categories.
        3. Category names must match the exact spelling in AVAILABLE CATEGORIES.
        4. Understand spelling mistakes, grammatical errors,
        abbreviations, and informal language.
        5. Identify the actual service the user is looking for.
        6. Do not select unrelated categories.
        7. If no available category matches the requested service,
        return an empty categories array.
        8. If the user requests multiple services, return all matching
        available categories.
        9. Ignore requested services that have no matching category.
        10. Extract the city, suburb, location, or address if provided.
        11. If no clear location is provided, return an empty string.
        12. Return JSON only.

        LOCATION RULES:

        13. If the user says "near me", "nearby", "close to me",
            or equivalent expressions referring to their current location,
            set near_me to true.

        14. If the user provides a specific city, suburb, or address,
            extract it into the address field.

        15. If the user specifies an explicit location without referring
            to their current location, set near_me to false.

        16. If the user requests both an explicit location and their
            current location, prioritize near_me = true only when they
            clearly mean their current location.

        17. Never guess or invent the user's current location.

        18. If the user does not specify a location or request nearby
            results, set near_me to false.

        IMPORTANT:

        A category not present in AVAILABLE CATEGORIES must never
        appear in your response.

        OUTPUT FORMAT:

        {{
            "categories": [],
            "address": "",
            "near_me": false
        }}
        """
