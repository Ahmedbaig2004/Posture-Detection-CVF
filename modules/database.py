import sqlite3
from datetime import datetime
from pathlib import Path
import json
import pandas as pd

DB_PATH = Path(__file__).parent.parent / "presentation_data.db"

def init_db():
    """Initialize SQLite database with sessions table."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_date TEXT NOT NULL,
            duration_seconds INTEGER NOT NULL,
            confidence_score REAL NOT NULL,
            posture_score REAL NOT NULL,
            eye_contact_score REAL NOT NULL,
            head_position_score REAL NOT NULL,
            feedback TEXT NOT NULL,
            metrics_json TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()

def save_session(duration_seconds, confidence_score, posture_score, 
                 eye_contact_score, head_position_score, feedback, metrics):
    """Save session results to database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    session_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    metrics_json = json.dumps(metrics)
    
    c.execute('''
        INSERT INTO sessions 
        (session_date, duration_seconds, confidence_score, posture_score, 
         eye_contact_score, head_position_score, feedback, metrics_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (session_date, duration_seconds, confidence_score, posture_score,
          eye_contact_score, head_position_score, feedback, metrics_json))
    
    conn.commit()
    conn.close()

def get_all_sessions():
    """Retrieve all sessions from database."""
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT * FROM sessions ORDER BY session_date DESC"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_session_stats():
    """Get average scores and statistics."""
    conn = sqlite3.connect(DB_PATH)
    query = '''
        SELECT 
            COUNT(*) as total_sessions,
            ROUND(AVG(confidence_score), 2) as avg_confidence,
            ROUND(AVG(posture_score), 2) as avg_posture,
            ROUND(AVG(eye_contact_score), 2) as avg_eye_contact,
            ROUND(AVG(head_position_score), 2) as avg_head_position,
            ROUND(SUM(duration_seconds) / 60.0, 1) as total_minutes
        FROM sessions
    '''
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result
