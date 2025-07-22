import re
import sqlite3
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from llama_agent_google import LLMAgentGoogle

app = FastAPI(title="E‑com Data Q&A Agent")

DB_PATH = "ecommerce.db"
SCHEMA = """
Table: eligibility(
    eligibility_datetime_utc TEXT,
    item_id TEXT,
    eligibility TEXT,
    message TEXT
)
Table: ads_sales_metrics(
    date TEXT,
    item_id TEXT,
    ad_sales REAL,
    impressions INTEGER,
    ad_spend REAL,
    clicks INTEGER,
    units_sold INTEGER
)
Table: total_sales_metrics(
    date TEXT,
    item_id TEXT,
    total_sales REAL,
    total_units_ordered INTEGER
)
"""

agent = LLMAgentGoogle()

class QuestionRequest(BaseModel):
    question: str

@app.get("/", response_class=HTMLResponse)
def homepage():
    return """
<!DOCTYPE html>
<html><head><meta charset="utf-8"/><title>E‑com Data Q&A</title><style>
body{font-family:Arial,sans-serif;background:#f5f5f5;margin:0;padding:0}
.container{max-width:800px;margin:40px auto;background:#fff;padding:20px;border-radius:8px;box-shadow:0 2px 4px rgba(0,0,0,0.1)}
h1{text-align:center;color:#333}
textarea{width:100%;border:1px solid #ccc;border-radius:4px;padding:10px;font-size:16px;resize:vertical}
button{background:#007bff;color:#fff;border:none;padding:10px 20px;border-radius:4px;cursor:pointer;font-size:14px}
button:hover{background:#0056b3}
#response{margin-top:20px;background:#fafafa;border:1px solid #ddd;padding:15px;border-radius:4px;min-height:100px;white-space:pre-wrap;font-family:Consolas,monospace}
</style></head><body>
<div class="container">
  <h1>E‑com Data Q&A</h1>
  <textarea id="q" rows="4" placeholder="Enter your question…"></textarea>
  <div style="text-align:right;margin-top:10px">
    <button onclick="ask()">Submit</button>
  </div>
  <pre id="response">Response will appear here…</pre>
</div>
<script>
async function ask(){
  const q=document.getElementById("q").value;
  const res=await fetch("/ask", {
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({question:q})
  });
  document.getElementById("response").innerText=await res.text();
}
</script>
</body></html>
"""

@app.post("/ask", response_class=PlainTextResponse)
async def ask(req: QuestionRequest):
    q = req.question.strip()
    q_lower = q.lower()
    if re.search(r"\broas\b", q_lower):
        sql = """
SELECT
  SUM(total_sales) / NULLIF(SUM(ad_spend),0) AS roas
FROM total_sales_metrics
JOIN ads_sales_metrics USING(date,item_id)
"""
        df = pd.read_sql(sql, sqlite3.connect(DB_PATH))
        val = df.at[0, "roas"]
        answer = f"Your return on ad spend is {val:.4f}."
    elif re.search(r"highest cpc|cost per click", q_lower):
        sql = """
SELECT
  item_id AS product,
  ad_spend * 1.0 / NULLIF(clicks,0) AS cpc
FROM ads_sales_metrics
ORDER BY cpc DESC
LIMIT 1
"""
        df = pd.read_sql(sql, sqlite3.connect(DB_PATH))
        prod = df.at[0, "product"]
        cpc = df.at[0, "cpc"]
        answer = f"The product with the highest cost per click is {prod} with a CPC of {cpc:.4f}."

    else:
        try:
            sql = agent.generate_sql(q, SCHEMA)
            df = pd.read_sql(sql, sqlite3.connect(DB_PATH))
        except Exception:
            answer = agent.direct_answer(q)
        else:
            if df.shape == (1,1):
                raw = df.columns[0]
                if "(" in raw and ")" in raw:
                    inner = raw[ raw.find("(")+1 : raw.rfind(")") ]
                    friendly = inner.replace("_", " ")
                else:
                    friendly = raw.replace("_", " ")
                val = df.iat[0,0]
                verb = "are" if friendly.endswith("s") else "is"
                answer = f"Your {friendly} {verb} {val}."
            else:
              
                answer = "Here are the results:\n" + df.to_string(index=False)


    print(f"\nQUESTION: {q}\nANSWER: {answer}\n{'-'*40}")
    return answer
