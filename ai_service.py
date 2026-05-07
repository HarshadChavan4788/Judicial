from google import genai
import time


class AIService:

    def __init__(self, api_key):

        if not api_key:
            raise ValueError("AI API key not set")

        self.client = genai.Client(api_key=api_key)

        # ✅ safer model (less quota issues)
        self.model = "gemini-1.5-flash"

    # ======================================
    # 🔥 CORE GENERATE (ROBUST + SAFE)
    # ======================================
    def _generate(self, prompt, retries=2):

        for attempt in range(retries + 1):

            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )

                text = getattr(response, "text", None)

                if text and len(text.strip()) > 10:
                    return text.strip()

                return None

            except Exception as e:

                error = str(e)

                # =========================
                # 🔥 QUOTA / RATE LIMIT
                # =========================
                if "429" in error or "RESOURCE_EXHAUSTED" in error:
                    if attempt < retries:
                        print("⏳ Quota hit → retrying...")
                        time.sleep(6)
                        continue
                    return None

                # =========================
                # 🔥 NETWORK RETRY
                # =========================
                if "timeout" in error.lower():
                    if attempt < retries:
                        time.sleep(3)
                        continue
                    return None

                # =========================
                # 🔥 OTHER ERRORS
                # =========================
                print(f"❌ AI error: {error}")
                return None

        return None

    # ======================================
    # 🔥 FALLBACK (NO API)
    # ======================================
    def _fallback_summary(self, text):

        text = str(text).replace("\n", " ").strip()

        sentences = [s.strip() for s in text.split(".") if len(s.strip()) > 20]

        if not sentences:
            return "⚠ Summary unavailable"

        facts = sentences[0][:200]
        issue = sentences[1][:200] if len(sentences) > 1 else ""
        decision = sentences[-1][:200] if len(sentences) > 2 else ""

        return f"""Facts: {facts}

Issue: {issue}

Decision: {decision}"""

    # ======================================
    # 🔥 SUMMARIZE CASE
    # ======================================
    def summarize_case(self, text):

        if not text or len(str(text).strip()) < 50:
            return None

        prompt = f"""
Summarize this Indian legal case.

STRICT FORMAT:
Facts: ...
Issue: ...
Decision: ...

Rules:
- Max 4 lines
- No extra text
- No headings except these 3
- Keep it clear and factual

Case:
{text[:1800]}
"""

        result = self._generate(prompt)

        # 🔥 fallback if API fails
        if not result:
            return self._fallback_summary(text)

        return result

    # ======================================
    # 🔥 EXPLAIN CASE
    # ======================================
    def explain_case(self, text):

        if not text:
            return "⚠ No case text available"

        prompt = f"""
Explain this legal case in simple terms.

Format:
Explanation:
(simple explanation)

Key Points:
- point
- point

Keep under 120 words.

Case:
{text[:1800]}
"""

        result = self._generate(prompt)

        if not result:
            return "⚠ AI unavailable. Please try again later."

        return result

    # ======================================
    # 🔥 AI CHAT
    # ======================================
    def chat(self, user_query):

        if not user_query:
            return "⚠ Empty query"

        prompt = f"""
You are an expert Indian legal assistant.

Rules:
- Be accurate
- Be concise
- Avoid guessing
- Use simple language

Question:
{user_query}
"""

        result = self._generate(prompt)

        if not result:
            return "⚠ AI is currently unavailable due to quota limits. Try again later."

        return result