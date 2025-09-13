# MCP server
from fastmcp import FastMCP
from sqlalchemy import create_engine    
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base 
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
import openai
import os
# from sql_agent_tools import (query_player_stats, match_analysis, team_performance, season_comparisons, head_to_head)

openai.api_key = os.getenv("OPENAI_API_KEY")

# Database setup
Base = declarative_base()
SessionLocal = sessionmaker(autocommit=False, autoflush=False)(bind=create_engine('sqlite:///database.sqlite'))

def get_database_schema() -> str:
    """Retrieve the database schema as a string"""
    inspector = SessionLocal.bind.dialect.get_inspector(SessionLocal.bind)
    tables = inspector.get_table_names()
    schema = ""
    for table in tables:
        schema += f"Table: {table}\n"
        columns = inspector.get_columns(table)
        for column in columns:
            schema += f"  Column: {column['name']} - {column['type']}\n"
    return schema

mcp = FastMCP("Demo 🚀")
# creating the query using database schema 
def create_query(user_query: str) -> str:
    schema = get_database_schema()
    #  we also pass the sql tools as a tool and select the which all to use
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "user", "content": user_query},
            {"role": "user", "content": f"Generate a SQL query for the following database schema: {schema}"}
        ],
        temperature=0.2,
        max_tokens=500
    )
    return response.choices[0].message.content
    
@mcp.tool
def general_query(user_query: str) -> str:
    sql_query = create_query(user_query)
    db = get_db()
    cursor = db.cursor()
    cursor.execute(sql_query)
    results = cursor.fetchall()
    cursor.close()
    return f"Results for query '{user_query}': {results}"

@mcp.tool
def query_player_stats(player_name: str) -> str:
    """Fetch player performance analytics"""
    # Placeholder implementation
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM player_stats WHERE player_name = ?", (player_name,))
    results = cursor.fetchall()
    cursor.close()
    return f"Stats for player {player_name}: {results}"

@mcp.tool
def match_analysis(match_id: int) -> str:
    """Provide match-level insights and comparisons"""
    # Placeholder implementation
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM match_stats WHERE match_id = ?", (match_id,))
    results = cursor.fetchall()
    cursor.close()
    return f"Analysis for match {match_id}: {results}"

@mcp.tool
def team_performance(team_name: str) -> str:
    """Provide team-level statistics and trends"""
    # Placeholder implementation
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM team_stats WHERE team_name = ?", (team_name,))
    results = cursor.fetchall()
    cursor.close()
    return f"Performance stats for team {team_name}: {results}"

@mcp.tool
def season_comparisons(season_year: int) -> str:
    """Compare player and team performances across seasons"""
    # Placeholder implementation
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM season_stats WHERE season_year = ?", (season_year,))
    results = cursor.fetchall()
    cursor.close()
    return f"Comparisons for season {season_year}: {results}"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  


if __name__ == "__main__":
    mcp.run()