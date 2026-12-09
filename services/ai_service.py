import asyncio
import json
from pathlib import Path
from google import genai
from google.genai import types


class FaqAIService:
    def __init__(self, api_key: str, faq_path: str, model: str = "gemini-3.5-flash-lite") -> None:
        self._client = genai.Client(api_key=api_key)
        self._faq_path = Path(faq_path)
        self._model = model

    def _load_faq_text(self) -> str:
        if not self._faq_path.exists():
            return "База знань порожня."
        raw = self._faq_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        return json.dumps(data, ensure_ascii=False, indent=2)

    def _ask_sync(self, question: str) -> str:
        faq_content = self._load_faq_text()
        system_instruction = (
            "Ти — помічник підтримки. Відповідай ВИКЛЮЧНО на основі наданої бази FAQ. "
            "Не вигадуй цін, термінів чи умов, яких немає в FAQ. "
            "Якщо прямої відповіді у FAQ немає, чесно напиши, що такої інформації в базі немає, "
            "і запропонуй залишити заявку менеджеру. Відповідай стисло й українською."
        )
        prompt = f"БАЗА FAQ:\n{faq_content}\n\nЗАПИТАННЯ КОРИСТУВАЧА:\n{question}"

        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.2,
            ),
        )
        return (response.text or "").strip() or (
            "Не вдалося сформувати відповідь. Спробуйте перефразувати запит або залиште заявку."
        )

    async def answer_question(self, question: str) -> str:
        return await asyncio.to_thread(self._ask_sync, question)