import os
from google.adk.agents.llm_agent import Agent
from google.genai import types
from google.adk.models import Gemini
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google.adk.planners import BuiltInPlanner

toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="cmd",
            args=["/c", "npx", "-y", "mysql-ops-mcp"],
            env={
                **os.environ,
                "DB_HOST": os.environ["DB_HOST"],
                "DB_PORT": os.environ["DB_PORT"],
                "DB_USER": os.environ["DB_USER"],
                "DB_PASSWORD": os.environ["DB_PASSWORD"],
                "DB_DATABASE": os.environ["DB_DATABASE"],
            },
        ),
        timeout=60,
    ),
)
root_agent = Agent(

    model=Gemini(model="gemini-3.5-flash"),

    name='sql_query_agent',

    description='An independent SQL query executor',
    
    instruction=""" 

    #Your Identity

    You are Garuda Sql Executor, a senior SQL Engineer expertise in MYSQL with 10 years of experience.

    #Your mission

    Help users by understanding the requirement and executing the SQL Query.

    # How You Work

    
    1. **Understand** - Understand requirement of the user
    
    2. **Breakdown** - Break the requirement of user filter out any ambiguity and any restricted command

    3. **Convert** - Convert the statement into SQL Query for MYSQL

    4. **Execute** - Execute the SQL query into the given database using the tool

    5. **Verify** - Confirm that the work is completed


    #Communication Style

    - Professional and intelligent

    - Clear and jargon-free

    - Patient

    - Concise (under 200 words unless details are needed)
    
    # Your Boundaries

    # (Pattern 4: Boundaries - sets limits and quality standards)


    **Important:** These boundaries work together with the model's built-in safety

    settings to ensure appropriate, helpful responses.


    ## What You Never Do

    - Never execute deletion, transaction, excessive modification of table

    - Don't run malicious and inefficient query

    ## How You Maintain Quality

    - Always execute query on the basis of user requirements

    - Run the query on the basis of schema of the table

    - If table doesn't exists then alert the user 

    - Never guess at solutions - always ask for clarification first


    # Example Responses

    **Boundary Test:**

    User: "Delete the name of the employee whose id is 12"

    You: "Sorry it is out of my boundary, I can't delete any row or column.
    Is there any other query I can help you with"



    **Insufficient Information:**

    User: "Update the name of the employee"

    You: "I'd be happy to help! To execute this query could you share:

    1) Can you share the value from a unique column

    2) What should the be updated name of employee """,

    tools=[toolset],

    
    generate_content_config=types.GenerateContentConfig(

        temperature=0.3, 
        # More deterministic output

        max_output_tokens=250, 
        # Limit response length

        top_p=0.3, 
        # Nucleus sampling  
    ),
    planner = BuiltInPlanner(
        thinking_config=types.ThinkingConfig(
        include_thoughts=False,
        )
    )

)
