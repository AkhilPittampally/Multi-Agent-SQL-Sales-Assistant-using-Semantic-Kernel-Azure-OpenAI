import os
import asyncio
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, AzureChatPromptExecutionSettings
from semantic_kernel.contents import ChatHistory
from plugins.sql_plugin import SqlitePlugin

load_dotenv()

class AgentSystem:
    def __init__(self):
        self.kernel = Kernel()
        
        # Configure Azure OpenAI
        self.chat_service = AzureChatCompletion(
            deployment_name=os.getenv("AZURE_OPENAI_CHAT_MODEL"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION")
        )
        self.kernel.add_service(self.chat_service)
        
        # Settings
        self.settings = AzureChatPromptExecutionSettings()
        
        # Add SQLite Plugin
        self.sql_plugin = SqlitePlugin(os.getenv("DB_PATH", "coffee_sales.db"))
        self.kernel.add_plugin(self.sql_plugin, plugin_name="SqlitePlugin")

    async def get_response(self, prompt: str, system_message: str) -> str:
        history = ChatHistory()
        history.add_system_message(system_message)
        history.add_user_message(prompt)
        result = await self.chat_service.get_chat_message_content(
            chat_history=history,
            settings=self.settings,
            kernel=self.kernel
        )
        return str(result)

    async def orchestrator(self, user_query: str):
        # 1. Routing
        routing_prompt = f"""
        You are an orchestrator. Route the user query to the correct agent.
        Available agents:
        - SMALLTALK: For greetings, casual chat, or non-data related queries.
        - SQLITE: For queries related to sales, products, prices, cities, or coffee data.
        
        User Query: {user_query}
        
        Respond with ONLY the agent name (SMALLTALK or SQLITE).
        """
        route = await self.get_response(routing_prompt, "You are a router.")
        route = route.strip().upper()
        
        agent_response = ""
        if "SMALLTALK" in route:
            agent_response = await self.smalltalk_agent(user_query)
        else:
            agent_response = await self.sqlite_agent(user_query)
            
        # 2. Validation
        validation_result = await self.validator_agent(user_query, agent_response)
        
        return {
            "agent": route,
            "response": agent_response,
            "validation": validation_result
        }

    async def smalltalk_agent(self, user_query: str) -> str:
        system_message = "You are a friendly Smalltalk Agent. Greet the user or respond to their casual chat in a warm and helpful manner."
        return await self.get_response(user_query, system_message)

    async def sqlite_agent(self, user_query: str) -> str:
        # Step 1: Get Schema and Unique Values
        schema = self.sql_plugin.get_schema()
        unique_values = self.sql_plugin.get_unique_values()
        
        # Step 2: Generate SQL
        sql_gen_prompt = f"""
        Given the following SQLite schema:
        {schema}
        
        Reference values for fuzzy matching:
        {unique_values}
        
        Generate a SQL query to answer the user's question: {user_query}
        
        Guidelines:
        1. Multi-Match Awareness: If a user asks for a product (e.g., 'espresso') and there are similar variations (e.g., 'Espresso' and 'Espresso Special'), your SQL should ideally capture them but your final response MUST distinguish between them.
        2. Flexible SQL: You can use `LIKE '%value%'` to ensure you don't miss data, but the final response must be specific about which products contributed to the total.
        3. Aggregations: Use SUM(total_amount) for sales queries.
        4. Joins: Join 'sales' and 'products' on `product_id`.
        5. Return ONLY the SQL query, no markdown, no explanation.
        """
        sql_query = await self.get_response(sql_gen_prompt, "You are a SQL expert.")
        sql_query = sql_query.strip().replace("```sql", "").replace("```", "")
        
        # Step 3: Execute SQL
        raw_data = self.sql_plugin.execute_sql(sql_query)
        
        # Step 4: Generate final response
        format_prompt = f"""
        The user asked: {user_query}
        The SQL query executed was: {sql_query}
        The resulting data is:
        {raw_data}
        
        Generate a helpful, natural language response based on this data.
        
        RULES:
        1. If the data shows multiple different products (e.g., 'Espresso' and 'Espresso Special'), break down the results for the user so they know exactly what was counted.
        2. DO NOT use markdown tables. 
        3. Respond with a clear, descriptive string.
        """
        return await self.get_response(format_prompt, "You are a helpful data assistant that responds in plain text strings only.")

    async def validator_agent(self, user_query: str, agent_response: str) -> str:
        validation_prompt = f"""
        User Query: {user_query}
        Agent Response: {agent_response}
        
        Validate if the agent's response accurately and safely addresses the user's query.
        Check for:
        1. Correctness (does it answer the question?).
        2. Format (is it readable?).
        3. Safety (no harmful content).
        
        If it is valid, respond with "VALID". If there are issues, provide a brief critique.
        """
        return await self.get_response(validation_prompt, "You are a response validator.")

# Singleton instance
agent_system = AgentSystem()
