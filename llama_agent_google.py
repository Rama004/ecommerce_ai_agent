

import google.generativeai as genai

genai.configure(api_key="AIzaSyCSg_YTE3SCMVua337TzfrAPH-yUucrdFw")

class LLMAgentGoogle:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        self.model = genai.GenerativeModel(model_name)

    def _clean_sql(self, text: str) -> str:
        """
        Strip any leading noise before the first SQL keyword,
        remove backticks, and drop a trailing semicolon.
        """
        t = text.strip()
        for kw in ("select", "insert", "update", "delete", "with"):
            idx = t.lower().find(kw)
            if idx != -1:
                t = t[idx:]
                break
        t = t.strip("`").strip()
        if t.endswith(";"):
            t = t[:-1]
        return t

    def generate_sql(self, question: str, schema: str) -> str:
        """
        Translate a plain‑English question into a cleaned SQL statement.
        """
        prompt = f"""
You are a helpful assistant that translates plain‑English questions into SQL queries.
Only output the SQL (no explanation).

Schema:
{schema}

Question:
\"\"\"{question}\"\"\"
"""
        resp = self.model.generate_content(prompt)
        return self._clean_sql(resp.text)

    def stream_sql(self, question: str, schema: str):
        """
        Stream SQL tokens as they’re generated, cleaning up partial buffers.
        """
        prompt = f"""
You are a helpful assistant that translates plain‑English questions into SQL queries.
Only output the SQL (no explanation).

Schema:
{schema}

Question:
\"\"\"{question}\"\"\"
"""
        buffer = ""
        for chunk in self.model.generate_content(prompt, stream=True):
            buffer += chunk.text
            yield self._clean_sql(buffer)

    def direct_answer(self, question: str) -> str:
        """
        Fall‑back: answer the user’s question conversationally if SQL fails.
        """
        prompt = f"""
You are a helpful assistant. Answer the user’s question conversationally.

Question:
\"\"\"{question}\"\"\"
"""
        resp = self.model.generate_content(prompt)
        return resp.text.strip()
