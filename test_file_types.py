"""Test different file output types."""
import sys
import json
import csv
from pathlib import Path

sys.path.insert(0, 'call_generator_app')

from callgen.config import AppConfig, FileConfig
from callgen.sinks.file_sink import FileSink
from datetime import datetime, timezone

# Test data
test_records = [
    {
        "call_in_queue_at": "10:00:00",
        "unit_enroute_at": "10:02:30",
        "on_scene_at": "10:10:17",
        "response_time_sec": 617,
        "chief_complaint": "Cardiac - Chest Pain",
        "response_area": "Bogalusa Upper",
        "_call_time_dt": datetime(2026, 1, 28, 10, 0, 0, tzinfo=timezone.utc)
    },
    {
        "call_in_queue_at": "10:15:00",
        "unit_enroute_at": "10:17:45",
        "on_scene_at": "10:25:30",
        "response_time_sec": 630,
        "chief_complaint": "Respiratory - Difficulty Breathing",
        "response_area": "Lafayette Parish",
        "_call_time_dt": datetime(2026, 1, 28, 10, 15, 0, tzinfo=timezone.utc)
    }
]

# Clean up test output
test_dir = Path("test_output_formats")
if test_dir.exists():
    for f in test_dir.glob("*"):
        f.unlink()
else:
    test_dir.mkdir()

print("Testing file output formats...\n")

# Test JSONL
print("1. Testing JSONL format...")
sink_jsonl = FileSink(str(test_dir), "test", "None", "JSONL")
sink_jsonl.open()
sink_jsonl.write_batch(test_records)
sink_jsonl.close()
jsonl_file = test_dir / "test.jsonl"
print(f"   ✅ Created: {jsonl_file}")
with open(jsonl_file) as f:
    lines = f.readlines()
    print(f"   ✅ Lines: {len(lines)}")
    print(f"   ✅ First record: {json.loads(lines[0])['chief_complaint']}")

# Test JSON
print("\n2. Testing JSON format...")
sink_json = FileSink(str(test_dir), "test", "None", "JSON")
sink_json.open()
sink_json.write_batch(test_records)
sink_json.close()
json_file = test_dir / "test.json"
print(f"   ✅ Created: {json_file}")
with open(json_file) as f:
    data = json.load(f)
    print(f"   ✅ Records: {len(data)}")
    print(f"   ✅ First record: {data[0]['chief_complaint']}")

# Test CSV
print("\n3. Testing CSV format...")
sink_csv = FileSink(str(test_dir), "test", "None", "CSV")
sink_csv.open()
sink_csv.write_batch(test_records)
sink_csv.close()
csv_file = test_dir / "test.csv"
print(f"   ✅ Created: {csv_file}")
with open(csv_file, newline='') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    print(f"   ✅ Rows: {len(rows)}")
    print(f"   ✅ First record: {rows[0]['chief_complaint']}")

print("\n✅ All file format tests passed!")
print(f"\nTest files created in: {test_dir.absolute()}")

