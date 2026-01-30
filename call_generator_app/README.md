# Call Generator

A production-quality Python desktop application for generating realistic, sporadic 911-style call records.

## Features

- **Continuous Mode**: Generate calls at a configurable rate with optional sporadic bursts/lulls
- **Campaign Mode**: Generate X calls within Y timeframe (FAST or REAL_TIME pace)
- **Multiple Output Options**:
  - Any SQL database via SQLAlchemy (PostgreSQL, SQL Server, MySQL, SQLite, etc.)
  - JSONL files with automatic rollover (Day/Week/Month)
  - Both simultaneously
- **User-Friendly UI**: Tkinter-based desktop interface
- **Robust**: Thread-safe, batch inserts, proper error handling

## Installation

### Requirements

- Python 3.11+
- pip

### Basic Installation

```bash
cd call_generator_app
pip install -r requirements.txt
```

### Database Drivers (Optional)

Install the appropriate driver for your target database:

**PostgreSQL:**
```bash
pip install psycopg[binary]
```

**SQL Server:**
```bash
pip install pyodbc
# Also install ODBC Driver 17 or 18 for SQL Server on your OS
# Windows: Download from Microsoft
# Linux: https://docs.microsoft.com/en-us/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server
```

**MySQL:**
```bash
pip install pymysql
# or
pip install mysqlclient
```

**SQLite:**
No additional driver needed (built into Python)

## Running the Application

```bash
python main.py
```

## Database Connection Examples

### SQLAlchemy URL Format

**PostgreSQL:**
```
postgresql://user:password@localhost:5432/database
postgresql+psycopg://user:password@localhost:5432/database
```

**SQL Server (Windows Authentication):**
```
mssql+pyodbc://server/database?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes
```

**SQL Server (SQL Authentication):**
```
mssql+pyodbc://user:password@server/database?driver=ODBC+Driver+17+for+SQL+Server
```

**MySQL:**
```
mysql+pymysql://user:password@localhost:3306/database
```

**SQLite:**
```
sqlite:///path/to/database.db
sqlite:///C:/path/to/database.db  (Windows absolute path)
```

### ODBC Connection String (SQL Server)

If you prefer ODBC connection strings, use the "ODBC Connection String" field:

```
DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=mydb;UID=user;PWD=password
DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=mydb;Trusted_Connection=yes
```

The app will convert this to a proper SQLAlchemy URL.

## Database Schema

The app creates a staging table (default name: `staging_calls`) with these columns:

- `id` - Auto-incrementing primary key
- `ingested_at` - Server timestamp when record was inserted
- `call_number` - Format: YYYYDDMM-#### (e.g., 20260127-0001)
- `response_area` - Louisiana town/city/village
- `unit` - 4-digit unit number
- `address` - Generated street address
- `chief_complaint` - Medical complaint category
- `call_in_queue_at` - Timestamp (UTC ISO 8601)
- `unit_enroute_at` - Timestamp
- `on_scene_at` - Timestamp
- `depart_scene_at` - Timestamp
- `arrived_hospital_at` - Timestamp
- `cleared_at` - Timestamp
- `response_time_sec` - Integer (seconds from call_in_queue to on_scene)
- `payload` - Full JSON record (JSON type if supported, otherwise TEXT)

## File Output

JSONL format (one JSON object per line).

**Rotation Options:**
- **None**: Single file `<prefix>.jsonl`
- **Day**: `<prefix>_YYYY-MM-DD.jsonl`
- **Week**: `<prefix>_YYYY-Www.jsonl` (ISO week)
- **Month**: `<prefix>_YYYY-MM.jsonl`

Rotation is based on the simulated call timestamp, not system time.

## Configuration

Use "Save Config..." and "Load Config..." to persist your settings as JSON.

## Packaging as Executable

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole main.py
```

The executable will be in the `dist/` folder.

## Testing

```bash
pytest
```

## License

MIT

