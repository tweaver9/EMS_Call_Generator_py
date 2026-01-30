"""Staging table schema definition."""

from sqlalchemy import (
    MetaData, Table, Column, Integer, String, Text, DateTime,
    JSON, func
)
from sqlalchemy.engine import Engine


def supports_json(engine: Engine) -> bool:
    """Check if the database dialect supports JSON type."""
    dialect_name = engine.dialect.name.lower()
    # PostgreSQL, MySQL 5.7+, SQLite 3.9+ support JSON
    # SQL Server supports JSON as of 2016, but stores as NVARCHAR
    if dialect_name in ('postgresql', 'mysql'):
        return True
    elif dialect_name == 'sqlite':
        # SQLite has JSON functions but stores as TEXT
        return False
    else:
        # For others (including mssql), use TEXT
        return False


def create_staging_table(engine: Engine, table_name: str = "staging_calls") -> Table:
    """Create or get the staging table definition.
    
    Args:
        engine: SQLAlchemy engine
        table_name: Name of the staging table
    
    Returns:
        Table object
    """
    metadata = MetaData()
    
    # Determine if we can use JSON type
    use_json = supports_json(engine)
    payload_type = JSON if use_json else Text
    
    table = Table(
        table_name,
        metadata,
        Column('id', Integer, primary_key=True, autoincrement=True),
        Column('ingested_at', DateTime, server_default=func.now(), nullable=False),
        Column('call_number', String(20), nullable=False),
        Column('response_area', String(100), nullable=False),
        Column('unit', String(10), nullable=False),
        Column('address', String(200), nullable=False),
        Column('chief_complaint', String(100), nullable=False),
        Column('call_in_queue_at', DateTime, nullable=False),
        Column('unit_enroute_at', DateTime, nullable=False),
        Column('on_scene_at', DateTime, nullable=False),
        Column('depart_scene_at', DateTime, nullable=False),
        Column('arrived_hospital_at', DateTime, nullable=False),
        Column('cleared_at', DateTime, nullable=False),
        Column('response_time_sec', Integer, nullable=False),
        Column('payload', payload_type, nullable=False),
    )
    
    return table


def ensure_table_exists(engine: Engine, table_name: str = "staging_calls"):
    """Ensure the staging table exists in the database.
    
    Args:
        engine: SQLAlchemy engine
        table_name: Name of the staging table
    """
    table = create_staging_table(engine, table_name)
    table.metadata.create_all(engine, checkfirst=True)

