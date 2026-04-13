from deep_translator import GoogleTranslator

class Translator:
    def __init__(self):
        pass

    def to_english(self, text: str, source_lang: str) -> str:
        """
        Translate from user language → English
        """
        if source_lang == "en":
            return text

        try:
            return GoogleTranslator(
                source=source_lang,
                target="en"
            ).translate(text)
        except Exception as e:
            print("❌ Translation to English failed:", e)
            return text

    def from_english(self, text: str, target_lang: str) -> str:
        """
        Translate from English → user language
        """
        if target_lang == "en":
            return text

        try:
            return GoogleTranslator(
                source="en",
                target=target_lang
            ).translate(text)
        except Exception as e:
            print("❌ Translation from English failed:", e)
            return text
