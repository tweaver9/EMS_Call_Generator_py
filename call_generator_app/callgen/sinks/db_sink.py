"""Database output sink."""

import json
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from .base import Sink
from ..db.staging_schema import create_staging_table, ensure_table_exists, supports_json


class DbSink(Sink):
    """Database sink using SQLAlchemy."""
    
    def __init__(self, sqlalchemy_url: str, table_name: str = "staging_calls", 
                 create_table: bool = True):
        """Initialize database sink.
        
        Args:
            sqlalchemy_url: SQLAlchemy connection URL
            table_name: Name of the staging table
            create_table: Whether to create table if it doesn't exist
        """
        self.url = sqlalchemy_url
        self.table_name = table_name
        self.create_table_flag = create_table
        self.engine: Engine = None
        self.table = None
    
    def open(self):
        """Open database connection and ensure table exists."""
        self.engine = create_engine(self.url)
        
        if self.create_table_flag:
            ensure_table_exists(self.engine, self.table_name)
        
        # Get table definition
        self.table = create_staging_table(self.engine, self.table_name)
    
    def write_batch(self, records: List[Dict[str, Any]]):
        """Write a batch of records to the database.

        Args:
            records: List of call record dictionaries
        """
        if not records:
            return

        # Prepare rows for insertion
        rows = []
        for record in records:
            # Get the datetime from internal field
            call_time_dt = record.get('_call_time_dt')

            # Parse HH:MM:SS timestamps back to datetime for DB storage
            # We'll use the call_time_dt as the base date
            def parse_time_to_dt(time_str: str, base_dt: datetime, offset_sec: float = 0) -> datetime:
                """Parse HH:MM:SS to datetime using base date."""
                if not base_dt:
                    base_dt = datetime.now(timezone.utc)
                parts = time_str.split(':')
                if len(parts) == 3:
                    h, m, s = int(parts[0]), int(parts[1]), int(parts[2])
                    result = base_dt.replace(hour=h, minute=m, second=s, microsecond=0)
                    # Handle day rollover
                    if offset_sec > 0:
                        result = result + timedelta(seconds=offset_sec)
                    return result
                return base_dt

            # For simplicity, use the internal datetime objects if available
            # Otherwise parse from HH:MM:SS (less accurate for day boundaries)
            base_dt = call_time_dt if call_time_dt else datetime.now(timezone.utc)

            # Create clean record for payload (without internal fields)
            clean_record = {k: v for k, v in record.items() if not k.startswith('_')}

            row = {
                'call_number': record['call_number'],
                'response_area': record['response_area'],
                'unit': record['unit'],
                'address': record['address'],
                'chief_complaint': record['chief_complaint'],
                'call_in_queue_at': base_dt,
                'unit_enroute_at': parse_time_to_dt(record['unit_enroute_at'], base_dt),
                'on_scene_at': parse_time_to_dt(record['on_scene_at'], base_dt),
                'depart_scene_at': parse_time_to_dt(record['depart_scene_at'], base_dt),
                'arrived_hospital_at': parse_time_to_dt(record['arrived_hospital_at'], base_dt),
                'cleared_at': parse_time_to_dt(record['cleared_at'], base_dt),
                'response_time_sec': record['response_time_sec'],
                'payload': json.dumps(clean_record) if not supports_json(self.engine) else clean_record
            }
            rows.append(row)

        # Batch insert
        with self.engine.begin() as conn:
            conn.execute(self.table.insert(), rows)
    
    def close(self):
        """Close database connection."""
        if self.engine:
            self.engine.dispose()
            self.engine = None


def test_connection(sqlalchemy_url: str) -> tuple[bool, str]:
    """Test database connection.
    
    Args:
        sqlalchemy_url: SQLAlchemy connection URL
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        engine = create_engine(sqlalchemy_url)
        with engine.connect() as conn:
            # Try a simple query
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        engine.dispose()
        return True, "Connection successful!"
    except Exception as e:
        return False, f"Connection failed: {str(e)}"


def build_sqlalchemy_url(dialect: str, host: str = "", port: str = "", 
                        username: str = "", password: str = "", 
                        database: str = "") -> str:
    """Build SQLAlchemy URL from parameters.
    
    Args:
        dialect: Database dialect (postgresql, mssql, mysql, sqlite)
        host: Database host
        port: Database port
        username: Database username
        password: Database password
        database: Database name
    
    Returns:
        SQLAlchemy URL string
    """
    if dialect == "sqlite":
        # SQLite uses file path
        return f"sqlite:///{database}"
    
    # Build URL for other dialects
    url_parts = [dialect]
    
    # Add driver hints
    if dialect == "postgresql":
        url_parts[0] = "postgresql+psycopg"
    elif dialect == "mssql":
        url_parts[0] = "mssql+pyodbc"
    elif dialect == "mysql":
        url_parts[0] = "mysql+pymysql"
    
    url = url_parts[0] + "://"
    
    if username:
        url += username
        if password:
            url += f":{password}"
        url += "@"
    
    if host:
        url += host
        if port:
            url += f":{port}"
    
    if database:
        url += f"/{database}"
    
    # Add driver for SQL Server
    if dialect == "mssql":
        url += "?driver=ODBC+Driver+17+for+SQL+Server"
    
    return url


def build_url_from_odbc(odbc_string: str) -> str:
    """Build SQLAlchemy URL from ODBC connection string.
    
    Args:
        odbc_string: ODBC connection string
    
    Returns:
        SQLAlchemy URL for mssql+pyodbc
    """
    from urllib.parse import quote_plus
    return f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc_string)}"

