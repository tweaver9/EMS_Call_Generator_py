# Quick Start Guide

## Installation

1. **Install Python 3.11 or higher** if not already installed

2. **Install dependencies:**
   ```bash
   cd call_generator_app
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python main.py
   ```

## First Run - Generate to Files

The easiest way to get started is to generate calls to JSONL files:

1. Launch the app: `python main.py`

2. Go to the **Files** tab:
   - ✓ Check "Output to Files"
   - Set Output Directory (e.g., `./output`)
   - Set Prefix (e.g., `calls`)
   - Choose Rotation: `Day` (recommended)

3. Go to the **Mode & Knobs** tab:
   - Select mode: **Campaign**
   - Set Total Calls: `100`
   - Set Timeframe (sec): `3600` (1 hour)
   - Pace: `FAST`
   - Arrival Model: `Poisson`

4. Go to the **Run** tab:
   - Click **START**
   - Watch the progress bar and log
   - When complete, check your output directory!

## Generate to Database

### PostgreSQL Example

1. Install driver:
   ```bash
   pip install psycopg[binary]
   ```

2. Go to **Database** tab:
   - ✓ Check "Output to Database"
   - ✓ Check "Create table if missing"
   - Dialect: `postgresql`
   - Fill in connection params:
     - Host: `localhost`
     - Port: `5432`
     - Username: `your_user`
     - Password: `your_password`
     - Database: `your_database`
   - Click **Build URL from Params**
   - Click **Test Connection** to verify

3. Go to **Run** tab and click **START**

### SQL Server Example

1. Install driver:
   ```bash
   pip install pyodbc
   ```
   Also install ODBC Driver 17 or 18 for SQL Server on your system.

2. Go to **Database** tab:
   - ✓ Check "Output to Database"
   - Dialect: `mssql`
   - **Option A - ODBC String:**
     - Enter ODBC String:
       ```
       DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=mydb;Trusted_Connection=yes
       ```
     - Click **Build URL from ODBC**
   
   - **Option B - Parameters:**
     - Fill in Host, Database, Username, Password
     - Click **Build URL from Params**

3. Click **Test Connection**, then **START**

### SQLite Example (No Driver Needed)

1. Go to **Database** tab:
   - ✓ Check "Output to Database"
   - Dialect: `sqlite`
   - Database: `./calls.db` (file path)
   - Click **Build URL from Params**

2. Click **Test Connection**, then **START**

## Continuous Mode

For ongoing generation:

1. **Mode & Knobs** tab:
   - Select mode: **Continuous**
   - Rate (calls/sec): `0.5` (one call every 2 seconds)
   - Optional: ✓ Enable sporadic bursts/lulls for realism

2. Click **START** - it will run until you click **STOP**

## Save/Load Configuration

- **File → Save Config...** to save your settings as JSON
- **File → Load Config...** to restore settings
- See `example_config.json` for a template

## Tips

- **Dry Run**: Enable in Mode & Knobs to test without writing data
- **Batch Size**: Increase (e.g., 500) for better performance with large campaigns
- **Rotation**: 
  - `None` = single file
  - `Day` = one file per day (recommended)
  - `Week` = one file per ISO week
  - `Month` = one file per month
- **Seed**: Set a specific seed for reproducible results

## Troubleshooting

**"No output sinks configured"**
- Enable at least one: Database OR Files (or Dry Run for testing)

**Database connection fails**
- Verify driver is installed
- Test connection string separately
- Check firewall/network access

**UI freezes**
- This shouldn't happen! The engine runs in a background thread
- If it does, please report the issue

## Next Steps

- Review the full README.md for detailed documentation
- Run tests: `pytest`
- Package as executable: `pyinstaller --onefile --noconsole main.py`

Enjoy generating realistic 911 call data! 🚑

