"""
Database module for managing orders and notes in SQLite.
"""
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

DB_PATH = "data/customer_service.db"
DB_TIMEOUT = 10.0  # Timeout in seconds for database operations

def get_connection():
    """Get a database connection with timeout and WAL mode."""
    conn = sqlite3.connect(DB_PATH, timeout=DB_TIMEOUT)
    # Enable WAL mode for better concurrency
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_database():
    """Initialize the database with required tables."""
    Path("data").mkdir(exist_ok=True)
    
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        # Create orders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                created_date TEXT NOT NULL,
                modified_date TEXT NOT NULL,
                summary TEXT
            )
        """)
        
        # Create notes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                note_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                created_date TEXT NOT NULL,
                original_text TEXT NOT NULL,
                original_language TEXT NOT NULL,
                translated_text TEXT,
                audio_file_path TEXT,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
        """)
        
        conn.commit()
    finally:
        conn.close()

def get_all_orders() -> List[Dict]:
    """Get all orders with their latest note count."""
    conn = get_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                o.order_id,
                o.created_date,
                o.modified_date,
                o.summary,
                COUNT(n.note_id) as note_count
            FROM orders o
            LEFT JOIN notes n ON o.order_id = n.order_id
            GROUP BY o.order_id
            ORDER BY o.modified_date DESC
        """)
        
        orders = [dict(row) for row in cursor.fetchall()]
        return orders
    finally:
        conn.close()

def get_order(order_id: str) -> Optional[Dict]:
    """Get a specific order by ID."""
    conn = get_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        row = cursor.fetchone()
        
        return dict(row) if row else None
    finally:
        conn.close()

def create_order(order_id: str, summary: str = ""):
    """Create a new order."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT OR REPLACE INTO orders (order_id, created_date, modified_date, summary)
            VALUES (?, ?, ?, ?)
        """, (order_id, now, now, summary))
        
        conn.commit()
    finally:
        conn.close()

def update_order_modified_date(order_id: str):
    """Update the modified date of an order."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        cursor.execute("""
            UPDATE orders 
            SET modified_date = ?
            WHERE order_id = ?
        """, (now, order_id))
        
        conn.commit()
    finally:
        conn.close()

def get_notes_for_order(order_id: str) -> List[Dict]:
    """Get all notes for a specific order."""
    conn = get_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM notes 
            WHERE order_id = ?
            ORDER BY created_date DESC
        """, (order_id,))
        
        notes = [dict(row) for row in cursor.fetchall()]
        return notes
    finally:
        conn.close()

def add_note(order_id: str, original_text: str, original_language: str, 
             translated_text: str = None, audio_file_path: str = None):
    """Add a new note to an order."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        
        # Insert the note
        cursor.execute("""
            INSERT INTO notes (order_id, created_date, original_text, original_language, 
                              translated_text, audio_file_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (order_id, now, original_text, original_language, translated_text, audio_file_path))
        
        note_id = cursor.lastrowid
        
        # Update order's modified date in the same transaction
        cursor.execute("""
            UPDATE orders 
            SET modified_date = ?
            WHERE order_id = ?
        """, (now, order_id))
        
        conn.commit()
        return note_id
    finally:
        conn.close()

