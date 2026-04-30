# Multi-Agent-SQL-Sales-Assistant-using-Semantic-Kernel-Azure-OpenAI

## Project Description 
I developed a Multi-Agent SQL Assistant that allows users to interact with structured business data using natural language instead of writing SQL manually. The project uses Semantic Kernel, Azure OpenAI, FastAPI, SQLite, and Pandas to create an intelligent system that can understand user questions, route them to the correct agent, generate SQL queries automatically, execute them, and return human-friendly responses.



## What the Project Does 
This application acts like an AI-powered analytics assistant for coffee sales data. A user can ask questions such as:

What is the total sales of Latte in Hyderabad?
Which coffee product generated the highest revenue?
Show all cities where Espresso was sold.
What are the available product sizes?

Instead of requiring the user to know database structure or SQL syntax, the system converts plain English questions into SQL queries and retrieves answers automatically.

It also supports casual conversations such as greetings like:

Hi
Hello
How are you?

These are handled by a separate conversational agent.


## Core Architecture – Multi-Agent Design

The project uses a multi-agent architecture, where different agents are responsible for different tasks.

### 1. Orchestrator Agent

This is the main controller of the system.

Its job is to:

Understand the user query
Decide which agent should handle it
Route the request accordingly
Validate the final response

For example:

If user says “Hello” → routed to Smalltalk Agent
If user asks “Total coffee sales in Delhi?” → routed to SQLite Agent

### 2. Smalltalk Agent

Handles non-database conversations such as greetings or general chat.

Examples:

Hello
Good morning
Thanks

It responds in a friendly conversational tone.

### 3. SQLite Agent

This is the data intelligence agent.

It handles all business-data-related questions such as:

sales
revenue
products
pricing
cities
quantities

It converts natural language into SQL and retrieves answers from the database.

### 4. Validator Agent

After a response is generated, this agent checks:

Is the answer correct?
Is it readable?
Is it safe?
Did it properly answer the user question?

It returns VALID or gives feedback.

## How the Project Works – End-to-End Flow
### Step 1: Data Ingestion

An Excel file containing coffee sales sample data is used as the source.

Using Pandas, the project:

Reads the Excel file
Extracts two tables:
Sales table
Products table
Cleans the data
Removes empty rows
Fixes product IDs
Stores both tables inside SQLite database
#### sales table

Stores transaction data such as:

order date
city
product_id
quantity
total_amount
#### products table

Stores catalog data such as:

product_id
coffee_name
size
unit_price
supplier

### Step 2: User Sends Query

Through FastAPI frontend/API, user sends message:

What is total espresso sales in Hyderabad?
### Step 3: Query Routing

The Orchestrator Agent decides:

This is data related → send to SQLite Agent

### Step 4: SQLite Agent Understands Database

Before generating SQL, the SQLite Agent first gathers database intelligence using the SQL Plugin:

table names
column names
data types
unique city names
unique coffee names
sizes

This helps the LLM understand what data exists.

### Step 5: SQL Query Generation

Using schema + user question, AI generates SQL such as:

SELECT SUM(total_amount)
FROM sales s
JOIN products p ON s.product_id = p.product_id
WHERE city='Hyderabad'
AND coffee_name LIKE '%Espresso%';
### Step 6: SQL Execution

Generated SQL is executed on SQLite database.

### Step 7: Human-Friendly Response

Raw SQL results are converted into plain English:
Total Espresso sales in Hyderabad were ₹24,500.
This includes Espresso and Espresso Special variants.
### Step 8: Validation

Validator Agent checks quality and correctness.

## Why SQLite Agent Uses SQL Plugin

This is one of the most important design decisions.

The SQLite Agent does not directly hardcode database logic inside prompts. Instead, it uses a separate SQL Plugin.

### Purpose of SQL Plugin

The plugin acts as a toolbox for the agent.

It provides three reusable functions:

#### 1. get_schema()

Returns database structure.

Example:

Table sales has columns:
city, product_id, quantity, total_amount

Table products has columns:
product_id, coffee_name, size, unit_price
#### Why Needed?

The AI model cannot guess database tables/columns correctly.

Without schema awareness, generated SQL may fail.

#### 2. get_unique_values()

Returns important distinct values like:

Cities: Hyderabad, Delhi, Mumbai
Coffee Names: Latte, Espresso, Cappuccino
Sizes: Small, Medium, Large
#### Why Needed?

Improves fuzzy matching.

If user types:

expresso

AI can infer:

Espresso

If user says:

latte

AI knows it exists in products table.

#### 3. execute_sql(query)

Safely runs generated SQL and returns results.

#### Why Needed?

Separates execution logic from AI reasoning.

The LLM generates SQL, but plugin performs actual database work.

## Why Plugin Design is Better Than Direct Code
### Separation of Concerns

SQLite Agent focuses on:

understanding question
generating SQL
formatting answer

SQL Plugin focuses on:

database schema reading
value lookup
query execution

Clean architecture.
