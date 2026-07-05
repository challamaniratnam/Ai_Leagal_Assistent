import os
import sqlite3
from datetime import datetime
from contextlib import contextmanager

# Read configuration or default database path
DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database")
DB_PATH = os.path.join(DB_DIR, "legal_assistant.db")

@contextmanager
def get_db_connection():
    """Context manager for managing sqlite3 connection and cursor."""
    # Ensure database directory exists
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name like dict
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Initializes the database schema if it doesn't exist."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                analysis TEXT NOT NULL,
                source_pdf TEXT,
                doc_summary TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    print("Database initialized successfully.")

def save_case(query: str, analysis: str, source_pdf: str = None, doc_summary: str = None):
    """
    Saves a legal query and its generated AI analysis response to the database.
    
    Args:
        query (str): The user's input scenario.
        analysis (str): The generated legal advice text.
        source_pdf (str, optional): The name of the uploaded legal PDF. Defaults to None.
        doc_summary (str, optional): The summary of the uploaded document. Defaults to None.
    
    Returns:
        int: The ID of the inserted row.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO cases (query, analysis, source_pdf, doc_summary, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (query, analysis, source_pdf, doc_summary, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        return cursor.lastrowid

def get_all_cases(search_query: str = None):
    """
    Retrieves cases from the database. Can optionally filter by keyword search.
    
    Args:
        search_query (str, optional): A keyword to search queries and analyses. Defaults to None.
        
    Returns:
        list of dict: List of cases retrieved.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if search_query:
            # Case insensitive search on query, analysis, or source pdf name
            sql_query = """
                SELECT * FROM cases 
                WHERE query LIKE ? OR analysis LIKE ? OR source_pdf LIKE ? 
                ORDER BY timestamp DESC
            """
            term = f"%{search_query}%"
            cursor.execute(sql_query, (term, term, term))
        else:
            cursor.execute("SELECT * FROM cases ORDER BY timestamp DESC")
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def get_case_by_id(case_id: int):
    """
    Retrieves a single case entry by its primary key ID.
    
    Args:
        case_id (int): The ID of the target case.
        
    Returns:
        dict: The case row dictionary, or None if not found.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cases WHERE id = ?", (case_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def delete_case(case_id: int):
    """
    Deletes a case record by its ID.
    
    Args:
        case_id (int): The ID of the case to delete.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cases WHERE id = ?", (case_id,))
        conn.commit()

if __name__ == "__main__":
    init_db()
