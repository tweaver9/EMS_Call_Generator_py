"""Tests for file rotation logic."""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from callgen.sinks.file_sink import FileSink
from callgen.time_utils import get_date_key


def test_get_date_key_none():
    """Test date key generation with no rotation."""
    dt = datetime(2026, 1, 27, 10, 30, 0, tzinfo=timezone.utc)
    assert get_date_key(dt, "None") == ""


def test_get_date_key_day():
    """Test date key generation for daily rotation."""
    dt = datetime(2026, 1, 27, 10, 30, 0, tzinfo=timezone.utc)
    assert get_date_key(dt, "Day") == "2026-01-27"
    
    dt2 = datetime(2026, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
    assert get_date_key(dt2, "Day") == "2026-12-31"


def test_get_date_key_week():
    """Test date key generation for weekly rotation."""
    # Week 4 of 2026
    dt = datetime(2026, 1, 27, 10, 30, 0, tzinfo=timezone.utc)
    key = get_date_key(dt, "Week")
    assert key.startswith("2026-W")
    
    # Verify ISO week format
    year, week, _ = dt.isocalendar()
    expected = f"{year}-W{week:02d}"
    assert key == expected


def test_get_date_key_month():
    """Test date key generation for monthly rotation."""
    dt = datetime(2026, 1, 27, 10, 30, 0, tzinfo=timezone.utc)
    assert get_date_key(dt, "Month") == "2026-01"
    
    dt2 = datetime(2026, 12, 15, 10, 30, 0, tzinfo=timezone.utc)
    assert get_date_key(dt2, "Month") == "2026-12"


def test_file_sink_no_rotation():
    """Test file sink with no rotation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sink = FileSink(tmpdir, "test", "None")
        sink.open()

        # Generate records across multiple days
        records = []
        base_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)

        for i in range(5):
            call_time = base_time + timedelta(days=i)
            record = {
                "call_number": f"test-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        sink.write_batch(records)
        sink.close()

        # Check that only one file was created
        files = list(Path(tmpdir).glob("*.jsonl"))
        assert len(files) == 1
        assert files[0].name == "test.jsonl"

        # Check that all records are in the file
        with open(files[0], 'r') as f:
            lines = f.readlines()
        assert len(lines) == 5


def test_file_sink_daily_rotation():
    """Test file sink with daily rotation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sink = FileSink(tmpdir, "calls", "Day")
        sink.open()

        # Generate records across 3 days
        records = []
        base_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)

        # Day 1: 2 records
        for i in range(2):
            call_time = base_time + timedelta(hours=i)
            record = {
                "call_number": f"day1-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        # Day 2: 3 records
        day2 = base_time + timedelta(days=1)
        for i in range(3):
            call_time = day2 + timedelta(hours=i)
            record = {
                "call_number": f"day2-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        # Day 3: 1 record
        day3 = base_time + timedelta(days=2)
        record = {
            "call_number": "day3-0000",
            "call_in_queue_at": day3.strftime("%H:%M:%S"),
            "_call_time_dt": day3
        }
        records.append(record)

        sink.write_batch(records)
        sink.close()

        # Check that 3 files were created
        files = sorted(Path(tmpdir).glob("*.jsonl"))
        assert len(files) == 3

        # Check filenames
        assert files[0].name == "calls_2026-01-27.jsonl"
        assert files[1].name == "calls_2026-01-28.jsonl"
        assert files[2].name == "calls_2026-01-29.jsonl"

        # Check record counts
        with open(files[0], 'r') as f:
            assert len(f.readlines()) == 2
        with open(files[1], 'r') as f:
            assert len(f.readlines()) == 3
        with open(files[2], 'r') as f:
            assert len(f.readlines()) == 1


def test_file_sink_monthly_rotation():
    """Test file sink with monthly rotation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sink = FileSink(tmpdir, "calls", "Month")
        sink.open()

        # Generate records across 3 months
        records = []

        # January
        jan = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
        for i in range(2):
            call_time = jan + timedelta(days=i)
            record = {
                "call_number": f"jan-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        # February
        feb = datetime(2026, 2, 10, 10, 0, 0, tzinfo=timezone.utc)
        for i in range(3):
            call_time = feb + timedelta(days=i)
            record = {
                "call_number": f"feb-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        # March
        mar = datetime(2026, 3, 5, 10, 0, 0, tzinfo=timezone.utc)
        record = {
            "call_number": "mar-0000",
            "call_in_queue_at": mar.strftime("%H:%M:%S"),
            "_call_time_dt": mar
        }
        records.append(record)

        sink.write_batch(records)
        sink.close()

        # Check that 3 files were created
        files = sorted(Path(tmpdir).glob("*.jsonl"))
        assert len(files) == 3

        # Check filenames
        assert files[0].name == "calls_2026-01.jsonl"
        assert files[1].name == "calls_2026-02.jsonl"
        assert files[2].name == "calls_2026-03.jsonl"

        # Check record counts
        with open(files[0], 'r') as f:
            assert len(f.readlines()) == 2
        with open(files[1], 'r') as f:
            assert len(f.readlines()) == 3
        with open(files[2], 'r') as f:
            assert len(f.readlines()) == 1


def test_file_sink_weekly_rotation():
    """Test file sink with weekly rotation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sink = FileSink(tmpdir, "calls", "Week")
        sink.open()

        # Generate records across 2 weeks
        records = []

        # Week 4 of 2026 (Jan 19-25)
        week4 = datetime(2026, 1, 20, 10, 0, 0, tzinfo=timezone.utc)
        for i in range(2):
            call_time = week4 + timedelta(days=i)
            record = {
                "call_number": f"w4-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        # Week 5 of 2026 (Jan 26 - Feb 1)
        week5 = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
        for i in range(3):
            call_time = week5 + timedelta(days=i)
            record = {
                "call_number": f"w5-{i:04d}",
                "call_in_queue_at": call_time.strftime("%H:%M:%S"),
                "_call_time_dt": call_time
            }
            records.append(record)

        sink.write_batch(records)
        sink.close()

        # Check that 2 files were created
        files = sorted(Path(tmpdir).glob("*.jsonl"))
        assert len(files) == 2

        # Check that filenames follow ISO week format
        assert files[0].name.startswith("calls_2026-W")
        assert files[1].name.startswith("calls_2026-W")


def test_file_sink_jsonl_format():
    """Test that output is valid JSONL."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sink = FileSink(tmpdir, "test", "None")
        sink.open()

        call_time1 = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
        call_time2 = datetime(2026, 1, 27, 11, 0, 0, tzinfo=timezone.utc)

        records = [
            {
                "call_number": "test-0001",
                "call_in_queue_at": call_time1.strftime("%H:%M:%S"),
                "data": {"nested": "value"},
                "_call_time_dt": call_time1
            },
            {
                "call_number": "test-0002",
                "call_in_queue_at": call_time2.strftime("%H:%M:%S"),
                "data": {"another": "field"},
                "_call_time_dt": call_time2
            }
        ]

        sink.write_batch(records)
        sink.close()

        # Read and parse JSONL
        filepath = Path(tmpdir) / "test.jsonl"
        with open(filepath, 'r') as f:
            lines = f.readlines()

        assert len(lines) == 2

        # Each line should be valid JSON
        parsed = [json.loads(line) for line in lines]
        assert parsed[0]['call_number'] == "test-0001"
        assert parsed[1]['call_number'] == "test-0002"
        # Internal fields should be stripped
        assert "_call_time_dt" not in parsed[0]
        assert "_call_time_dt" not in parsed[1]

