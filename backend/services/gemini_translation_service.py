
import os
import json
import re

from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"

_client = None

BATCH_SIZE = 8


def get_gemini_client():
    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY not found in .env"
            )

        _client = genai.Client(api_key=api_key)

    return _client


def translate_text(text, target_language, source_language="auto"):

    if not text or not text.strip():
        raise ValueError("Input text cannot be empty")

    if not target_language:
        raise ValueError("Target language is required")

    prompt = f"""
You are a professional video translation assistant.

Translate the following text into {target_language}.

Source language: {source_language}

Rules:
1. Preserve the original meaning.
2. Use natural, conversational language.
3. Do not add explanations or extra information.
4. Keep names, numbers and important details accurate.
5. Return only the translated text.

Text:
{text}
"""

    client = get_gemini_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    translated_text = response.text

    if not translated_text or not translated_text.strip():
        raise RuntimeError("Gemini returned an empty translation")

    return translated_text.strip()


def translate_text_batch(
    texts,
    target_language,
    source_language="auto"
):
    if not texts:
        return []

    if not target_language:
        raise ValueError("Target language is required")

    client = get_gemini_client()

    translated_results = []

    for batch_start in range(0, len(texts), BATCH_SIZE):

        batch = texts[
            batch_start:batch_start + BATCH_SIZE
        ]

        numbered_texts = "\n".join(
            f"{index + 1}. {text}"
            for index, text in enumerate(batch)
        )

        prompt = f"""
You are a professional video translation assistant.

Translate every numbered text into {target_language}.

Source language: {source_language}

Rules:
1. Translate every item separately.
2. Preserve the original meaning.
3. Use natural conversational language.
4. Do not combine different segments.
5. Do not skip any segment.
6. Preserve names, numbers and important details.
7. Return ONLY a valid JSON array of strings.
8. The output array must contain exactly {len(batch)} translations.
9. Keep the same order as the input.

Input:
{numbered_texts}

Expected output format:
["translation 1", "translation 2"]
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        response_text = response.text

        if not response_text:
            raise RuntimeError(
                "Gemini returned an empty batch translation"
            )

        # Extract JSON array
        match = re.search(
            r"\[[\s\S]*\]",
            response_text
        )

        if not match:
            raise RuntimeError(
                "Gemini returned an invalid batch response"
            )

        try:
            batch_translations = json.loads(match.group(0))

        except json.JSONDecodeError as error:
            raise RuntimeError(
                f"Invalid Gemini JSON response: {error}"
            )

        if not isinstance(batch_translations, list):
            raise RuntimeError(
                "Gemini batch response is not a list"
            )

        if len(batch_translations) != len(batch):
            raise RuntimeError(
                "Gemini translation count mismatch. "
                f"Expected {len(batch)}, "
                f"received {len(batch_translations)}."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in batch_translations
        ):
            raise RuntimeError(
                "Gemini returned an empty or invalid translation"
            )

        translated_results.extend(
            item.strip()
            for item in batch_translations
        )

        print(
            f"Translated batch "
            f"{batch_start // BATCH_SIZE + 1}/"
            f"{(len(texts) + BATCH_SIZE - 1) // BATCH_SIZE}"
        )

    return translated_results
