import sqlite3
import pandas as pd

def setup_db(
    db_path: str = "ecommerce.db",
    eligibility_csv: str = "data\Product-Level Eligibility Table (mapped) - Product-Level Eligibility Table (mapped).csv",
    ads_sales_csv: str = "data\Product-Level Ad Sales and Metrics (mapped) - Product-Level Ad Sales and Metrics (mapped).csv",
    total_sales_csv: str = "data\Product-Level Total Sales and Metrics (mapped) - Product-Level Total Sales and Metrics (mapped).csv",
    
    
):
    conn = sqlite3.connect(db_path)
    pd.read_csv(eligibility_csv).to_sql("eligibility", conn, if_exists="replace", index=False)
    pd.read_csv(ads_sales_csv).to_sql("ads_sales_metrics", conn, if_exists="replace", index=False)
    pd.read_csv(total_sales_csv).to_sql("total_sales_metrics", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()
    print(f"✅ Database initialized at {db_path}")

if __name__ == "__main__":
    setup_db()
