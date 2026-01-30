"""File output sink with rotation support."""

import json
import csv
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from .base import Sink
from ..time_utils import get_date_key


class FileSink(Sink):
    """File sink with support for JSONL, JSON, and CSV formats with date-based rotation."""

    def __init__(self, output_dir: str, prefix: str, rotation: str, file_type: str = "JSONL"):
        """Initialize file sink.

        Args:
            output_dir: Directory for output files
            prefix: Filename prefix
            rotation: One of "None", "Day", "Week", "Month"
            file_type: One of "JSONL", "JSON", "CSV"
        """
        self.output_dir = Path(output_dir)
        self.prefix = prefix
        self.rotation = rotation
        self.file_type = file_type
        self.current_key: Optional[str] = None
        self.current_file: Optional[Any] = None
        self.csv_writer: Optional[Any] = None
        self.csv_headers_written: bool = False
        self.json_records: List[Dict[str, Any]] = []  # For JSON format
    
    def open(self):
        """Ensure output directory exists."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_filename(self, date_key: str) -> Path:
        """Get filename for a given date key."""
        # Determine file extension based on file type
        ext_map = {
            "JSONL": ".jsonl",
            "JSON": ".json",
            "CSV": ".csv"
        }
        ext = ext_map.get(self.file_type, ".jsonl")

        if date_key:
            filename = f"{self.prefix}_{date_key}{ext}"
        else:
            filename = f"{self.prefix}{ext}"
        return self.output_dir / filename
    
    def _ensure_file(self, date_key: str):
        """Ensure the correct file is open for the given date key."""
        if date_key != self.current_key:
            # Close current file if open
            if self.current_file:
                self.current_file.close()

            # Open new file
            filepath = self._get_filename(date_key)

            if self.file_type == "CSV":
                # Check if file exists to determine if we need to write headers
                file_exists = filepath.exists()
                self.current_file = open(filepath, 'a', encoding='utf-8', newline='')
                self.csv_writer = None  # Will be created when we know the fields
                self.csv_headers_written = file_exists
            else:
                self.current_file = open(filepath, 'a', encoding='utf-8')

            self.current_key = date_key
    
    def write_batch(self, records: List[Dict[str, Any]]):
        """Write a batch of records to appropriate files.

        Records may span multiple rotation periods, so we group them.
        """
        if not records:
            return

        # Group records by rotation key
        grouped: Dict[str, List[Dict[str, Any]]] = {}
        for record in records:
            # Get the datetime from internal field
            call_time = record.get("_call_time_dt")
            if not call_time:
                # Fallback: use current time if internal field missing
                call_time = datetime.now()

            # Get the appropriate date key
            date_key = get_date_key(call_time, self.rotation)

            if date_key not in grouped:
                grouped[date_key] = []
            grouped[date_key].append(record)

        # Write each group to its file
        for date_key, group_records in grouped.items():
            self._ensure_file(date_key)

            # Remove internal fields from all records
            output_records = [
                {k: v for k, v in record.items() if not k.startswith('_')}
                for record in group_records
            ]

            if self.file_type == "JSONL":
                self._write_jsonl(output_records)
            elif self.file_type == "JSON":
                self._write_json(output_records)
            elif self.file_type == "CSV":
                self._write_csv(output_records)

            self.current_file.flush()

    def _write_jsonl(self, records: List[Dict[str, Any]]):
        """Write records in JSONL format (one JSON object per line)."""
        for record in records:
            json_line = json.dumps(record, ensure_ascii=False)
            self.current_file.write(json_line + '\n')

    def _write_json(self, records: List[Dict[str, Any]]):
        """Write records in JSON format (pretty-printed array).

        Note: For JSON format, we accumulate records and write them all at close.
        This is because JSON arrays need to be complete.
        """
        self.json_records.extend(records)

    def _write_csv(self, records: List[Dict[str, Any]]):
        """Write records in CSV format."""
        if not records:
            return

        # Get field names from first record
        fieldnames = list(records[0].keys())

        # Create CSV writer if not exists
        if self.csv_writer is None:
            self.csv_writer = csv.DictWriter(self.current_file, fieldnames=fieldnames)

        # Write header if this is a new file
        if not self.csv_headers_written:
            self.csv_writer.writeheader()
            self.csv_headers_written = True

        # Write all records
        for record in records:
            self.csv_writer.writerow(record)
    
    def close(self):
        """Close any open file."""
        # For JSON format, write all accumulated records before closing
        if self.file_type == "JSON" and self.json_records and self.current_file:
            # Write as a pretty-printed JSON array
            json_output = json.dumps(self.json_records, ensure_ascii=False, indent=2)
            self.current_file.write(json_output)
            self.json_records = []

        if self.current_file:
            self.current_file.close()
            self.current_file = None
        self.current_key = None
        self.csv_writer = None
        self.csv_headers_written = False
    
    def get_preview_filename(self, example_date: datetime) -> str:
        """Get a preview of what the filename would be for a given date.
        
        Args:
            example_date: Example datetime
        
        Returns:
            Filename string
        """
        date_key = get_date_key(example_date, self.rotation)
        return self._get_filename(date_key).name

