E‑com Data Q&A Agent
An AI Agent for the e_commerce Data

Features

Natural language queries: Ask questions in plain English.

SQL translation: AI converts questions into SQL and runs them against your data.


Prerequisites

Python 3.10 or higher

Google API key with Generative Language API enabled (starts with AIzaSy…)

Data files (CSV) in a data/ folder:

ads_sales_metrics.csv

total_sales_metrics.csv

eligibility.csv

Installation

Clone the repository and enter its folder:

git clone https://github.com/yourusername/ecom-ai-agent.git
cd ecom-ai-agent

Create and activate a Python virtual environment:
python -m venv venv
venv\\Scripts\\activate

Install required packages:

pip install fastapi uvicorn pandas google-generativeai


Initialize the database:

python db_setup.py

Open llama_agent_google.py and set your API key:

genai.configure("GOOGLE_API_KEY")

Running the App

Start the server
