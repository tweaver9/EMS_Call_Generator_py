# Call Generator - Project Summary

## Overview

A production-quality Python desktop application for generating realistic, sporadic 911-style call records with flexible output options and comprehensive configuration.

## Architecture

### Core Components

1. **Generator (`callgen/generator.py`)**
   - Generates realistic call records with Louisiana response areas
   - Deterministic with seed support
   - Proper timestamp sequencing
   - Call number format: `YYYYDDMM-####`

2. **Engine (`callgen/engine.py`)**
   - Orchestrates generation in background thread
   - Supports Continuous and Campaign modes
   - Thread-safe statistics tracking
   - Poisson arrival process with optional sporadic bursts/lulls

3. **Sinks (`callgen/sinks/`)**
   - **File Sink**: JSONL output with date-based rotation (None/Day/Week/Month)
   - **Database Sink**: SQLAlchemy-based, supports any database
   - Batch writing for performance

4. **UI (`callgen/ui/app.py`)**
   - Tkinter-based desktop interface
   - Tabbed layout: Run, Mode & Knobs, Database, Files
   - Real-time stats and logging
   - Config save/load

### Data Model

**Call Record Fields:**
- `call_number`: YYYYDDMM-#### format
- `response_area`: Louisiana city/town/village
- `unit`: 4-digit unit number
- `address`: Generated street address
- `chief_complaint`: Medical complaint category
- `call_in_queue_at`: ISO 8601 UTC timestamp
- `unit_enroute_at`: ISO 8601 UTC timestamp
- `on_scene_at`: ISO 8601 UTC timestamp
- `depart_scene_at`: ISO 8601 UTC timestamp
- `arrived_hospital_at`: ISO 8601 UTC timestamp
- `cleared_at`: ISO 8601 UTC timestamp
- `response_time_sec`: Integer (seconds from call to on-scene)

**Database Schema:**
- Staging table with all fields above
- `ingested_at` server timestamp
- `payload` JSON/TEXT column with full record
- Auto-incrementing primary key

## Features

### Generation Modes

**Continuous Mode:**
- Runs until stopped
- Configurable rate (calls/sec)
- Optional sporadic bursts and lulls
- Poisson arrival process

**Campaign Mode:**
- Fixed number of calls in timeframe
- FAST pace: generate ASAP with simulated timestamps
- REAL_TIME pace: wall-clock aligned generation
- Poisson or Uniform arrival models

### Output Options

**Files:**
- JSONL format (one JSON per line)
- Rotation: None, Day, Week (ISO), Month
- Rotation based on simulated call time
- Configurable directory and prefix

**Database:**
- Any SQLAlchemy-supported database
- PostgreSQL, SQL Server, MySQL, SQLite tested
- ODBC connection string support
- Automatic table creation
- Batch inserts for performance

**Dry Run:**
- Generate without writing
- Useful for testing configuration

### Configuration

- JSON-based config save/load
- All settings preserved
- Example config included
- Sensible defaults

## Testing

**Unit Tests:**
- `test_call_format.py`: Call number format, timestamp ordering, field validation
- `test_rotation.py`: File rotation logic, JSONL format

**Coverage:**
- 17 tests, all passing
- Core generation logic
- File rotation boundaries
- Date key generation

## File Structure

```
call_generator_app/
├── README.md                 # Full documentation
├── QUICKSTART.md            # Quick start guide
├── PROJECT_SUMMARY.md       # This file
├── requirements.txt         # Dependencies
├── pyproject.toml          # Package metadata
├── example_config.json     # Example configuration
├── main.py                 # Entry point
├── callgen/
│   ├── __init__.py
│   ├── config.py           # Configuration dataclasses
│   ├── generator.py        # Call record generator
│   ├── engine.py           # Generation engine
│   ├── logging_utils.py    # Thread-safe logging
│   ├── time_utils.py       # Time utilities
│   ├── sinks/
│   │   ├── __init__.py
│   │   ├── base.py         # Sink interface
│   │   ├── file_sink.py    # File output
│   │   └── db_sink.py      # Database output
│   ├── db/
│   │   ├── __init__.py
│   │   └── staging_schema.py  # Database schema
│   └── ui/
│       ├── __init__.py
│       └── app.py          # Tkinter UI
└── tests/
    ├── __init__.py
    ├── test_call_format.py
    └── test_rotation.py
```

## Dependencies

**Required:**
- Python 3.11+
- sqlalchemy >= 2.0.0
- pytest >= 7.0.0 (dev)

**Optional (database drivers):**
- psycopg[binary] >= 3.0.0 (PostgreSQL)
- pyodbc >= 4.0.0 (SQL Server)
- pymysql >= 1.0.0 (MySQL)

## Usage Examples

### Quick File Generation
```bash
python main.py
# Enable Files tab, set Campaign mode, click START
```

### PostgreSQL Output
```bash
pip install psycopg[binary]
python main.py
# Configure Database tab with PostgreSQL connection
```

### Continuous with Bursts
```bash
python main.py
# Mode: Continuous, Rate: 0.5, Enable sporadic bursts/lulls
```

### Packaging
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole main.py
# Executable in dist/
```

## Design Decisions

1. **Tkinter UI**: Portable, no external dependencies, easy to package
2. **SQLAlchemy Core**: Database-agnostic, robust, well-documented
3. **Thread-safe design**: Background generation, responsive UI
4. **Batch writes**: Performance optimization
5. **Staging table**: Future-proof, payload column for flexibility
6. **JSONL format**: Line-oriented, easy to parse, append-friendly
7. **Simulated time rotation**: Rotation based on call time, not system time

## Quality Assurance

- ✅ All tests passing
- ✅ No dead code or placeholders
- ✅ Clean separation of concerns
- ✅ Thread-safe operations
- ✅ Comprehensive error handling
- ✅ User-friendly error messages
- ✅ Non-blocking UI
- ✅ Deterministic with seed
- ✅ Production-ready code quality

## Future Enhancements (Not Implemented)

- Additional output formats (CSV, Parquet)
- Real-time visualization
- Geographic coordinate generation
- Custom field templates
- Multi-region support
- API endpoint for remote control
- Scheduled campaigns

## License

MIT

## Author

Generated by Augment AI Assistant
Date: 2026-01-27

