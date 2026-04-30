import sqlite3
import os
from semantic_kernel.functions import kernel_function
from typing import Annotated

class SqlitePlugin:
    def __init__(self, db_path: str):
        self.db_path = db_path

    @kernel_function(
        name="get_schema",
        description="Gets the schema of the sqlite database to understand tables and columns."
    )
    def get_schema(self) -> str:
        if not os.path.exists(self.db_path):
            return "Error: Database not found."
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        schema_info = []
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            col_desc = ", ".join([f"{col[1]} ({col[2]})" for col in columns])
            schema_info.append(f"Table '{table_name}' has columns: {col_desc}")
            
        conn.close()
        return "\n".join(schema_info)

    @kernel_function(
        name="get_unique_values",
        description="Gets unique values for specific columns to help with mapping user inputs to database values."
    )
    def get_unique_values(self) -> str:
        if not os.path.exists(self.db_path):
            return "Error: Database not found."
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        values_info = []
        
        # Get unique cities
        cursor.execute("SELECT DISTINCT city FROM sales;")
        cities = [row[0] for row in cursor.fetchall() if row[0]]
        values_info.append(f"Unique Cities: {', '.join(cities)}")
        
        # Get unique products
        cursor.execute("SELECT DISTINCT coffee_name FROM products;")
        products = [row[0] for row in cursor.fetchall() if row[0]]
        values_info.append(f"Unique Coffee Names: {', '.join(products)}")
        
        # Get unique sizes
        cursor.execute("SELECT DISTINCT size FROM products;")
        sizes = [row[0] for row in cursor.fetchall() if row[0]]
        values_info.append(f"Unique Sizes: {', '.join(sizes)}")
        
        conn.close()
        return "\n".join(values_info)

    @kernel_function(
        name="execute_sql",
        description="Executes a SQL query against the sqlite database and returns the results."
    )
    def execute_sql(
        self, 
        query: Annotated[str, "The SQL query to execute"]
    ) -> str:
        if not os.path.exists(self.db_path):
            return "Error: Database not found."
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()
            
            if not rows:
                return "No results found."
            
            # Get column names
            colnames = [description[0] for description in cursor.description]
            
            # Format results
            result = [f"| {' | '.join(colnames)} |"]
            result.append(f"| {' | '.join(['---'] * len(colnames))} |")
            for row in rows:
                result.append(f"| {' | '.join(str(item) for item in row)} |")
            
            conn.close()
            return "\n".join(result)
        except Exception as e:
            return f"Error executing SQL: {str(e)}"
