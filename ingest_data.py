import pandas as pd
import sqlite3
import os

def ingest_data():
    excel_file = 'coffee_sales_sample.xlsx'
    db_file = 'coffee_sales.db'
    
    if not os.path.exists(excel_file):
        print(f"Error: {excel_file} not found.")
        return

    # Read the Sales sheet (where both tables live side-by-side)
    print("Reading Sales sheet...")
    df_raw = pd.read_excel(excel_file, sheet_name='Sales')
    
    conn = sqlite3.connect(db_file)
    
    # 1. Extract Sales Table (Columns 0 to 7)
    sales_cols = df_raw.iloc[:, 0:8].copy()
    sales_cols.columns = [str(c).strip().lower().replace(" ", "_") for c in sales_cols.columns]
    sales_cols = sales_cols.dropna(how='all')
    
    if 'product_id' in sales_cols.columns:
        # Convert to numeric first, then to int, then to string to remove '.0'
        sales_cols['product_id'] = pd.to_numeric(sales_cols['product_id'], errors='coerce').fillna(0).astype(int).astype(str)
    
    print(f"Extracted Sales table: {sales_cols.columns.tolist()} ({len(sales_cols)} rows)")
    sales_cols.to_sql('sales', conn, if_exists='replace', index=False)
    
    # 2. Extract Products Table (Columns 13 to 17)
    products_cols = df_raw.iloc[:, 13:18].copy()
    products_cols.columns = ['product_id', 'coffee_name', 'size', 'unit_price', 'supplier']
    products_cols = products_cols.dropna(how='all')
    
    # Clean product_id same way as sales
    products_cols['product_id'] = pd.to_numeric(products_cols['product_id'], errors='coerce').fillna(0).astype(int).astype(str)
    
    # Remove duplicates if any (since it's a product catalog)
    products_cols = products_cols.drop_duplicates(subset=['product_id'])
    
    print(f"Extracted Products table: {products_cols.columns.tolist()} ({len(products_cols)} rows)")
    products_cols.to_sql('products', conn, if_exists='replace', index=False)
    
    conn.close()
    print("\nData ingestion successfully completed! Both tables are now in the database.")

if __name__ == "__main__":
    ingest_data()
