"""Tests for call record format and validation."""

import pytest
from datetime import datetime, timezone, timedelta
from callgen.generator import CallGenerator
from callgen.time_utils import get_call_number


def test_call_number_format():
    """Test that call numbers follow YYYYDDMM-#### format."""
    dt = datetime(2026, 1, 27, 10, 30, 0, tzinfo=timezone.utc)
    
    # Test various sequences
    assert get_call_number(dt, 1) == "20262701-0001"
    assert get_call_number(dt, 42) == "20262701-0042"
    assert get_call_number(dt, 9999) == "20262701-9999"
    
    # Test different dates
    dt2 = datetime(2026, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
    assert get_call_number(dt2, 1) == "20263112-0001"


def test_call_generation_basic():
    """Test basic call generation."""
    generator = CallGenerator(seed=42)
    call_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
    
    call = generator.generate_call(call_time)
    
    # Check all required fields exist
    required_fields = [
        'call_number', 'response_area', 'unit', 'address', 'chief_complaint',
        'call_in_queue_at', 'unit_enroute_at', 'on_scene_at', 
        'depart_scene_at', 'arrived_hospital_at', 'cleared_at',
        'response_time_sec'
    ]
    
    for field in required_fields:
        assert field in call, f"Missing field: {field}"
    
    # Check call number format
    assert call['call_number'].startswith("20262701-")
    assert len(call['call_number']) == 13  # YYYYDDMM-#### = 13 chars
    
    # Check unit format (4 digits)
    assert len(call['unit']) == 4
    assert call['unit'].isdigit()
    
    # Check response_time_sec is an integer
    assert isinstance(call['response_time_sec'], int)
    assert call['response_time_sec'] > 0


def test_timestamp_ordering():
    """Test that timestamps are in correct chronological order."""
    generator = CallGenerator(seed=123)
    call_time = datetime(2026, 1, 27, 12, 0, 0, tzinfo=timezone.utc)

    call = generator.generate_call(call_time)

    # Parse HH:MM:SS timestamps
    def parse_time(time_str: str) -> tuple:
        """Parse HH:MM:SS to comparable tuple."""
        parts = time_str.split(':')
        return (int(parts[0]), int(parts[1]), int(parts[2]))

    timestamps = [
        parse_time(call['call_in_queue_at']),
        parse_time(call['unit_enroute_at']),
        parse_time(call['on_scene_at']),
        parse_time(call['depart_scene_at']),
        parse_time(call['arrived_hospital_at']),
        parse_time(call['cleared_at'])
    ]

    # Check that each timestamp is after or equal to the previous one
    # (equal is possible if events happen in same second)
    for i in range(len(timestamps) - 1):
        assert timestamps[i] <= timestamps[i + 1], \
            f"Timestamp {i} ({timestamps[i]}) is not before timestamp {i+1} ({timestamps[i+1]})"


def test_response_time_calculation():
    """Test that response_time_sec is correctly calculated."""
    generator = CallGenerator(seed=456)
    call_time = datetime(2026, 1, 27, 14, 0, 0, tzinfo=timezone.utc)

    call = generator.generate_call(call_time)

    # Response time should be positive
    assert call['response_time_sec'] > 0

    # Response time should be reasonable (between 30 sec and 15 min based on our generation logic)
    assert 30 <= call['response_time_sec'] <= 900


def test_sequence_reset_on_date_change():
    """Test that call sequence resets when date changes."""
    generator = CallGenerator(seed=789)
    
    # Generate call on day 1
    day1 = datetime(2026, 1, 27, 23, 59, 0, tzinfo=timezone.utc)
    call1 = generator.generate_call(day1)
    
    # Generate more calls on day 1
    call2 = generator.generate_call(day1 + timedelta(seconds=30))
    
    # Generate call on day 2
    day2 = datetime(2026, 1, 28, 0, 1, 0, tzinfo=timezone.utc)
    call3 = generator.generate_call(day2)
    
    # Check that day 1 calls have sequential numbers
    assert call1['call_number'].endswith("-0001")
    assert call2['call_number'].endswith("-0002")
    
    # Check that day 2 call resets to 0001
    assert call3['call_number'].endswith("-0001")
    assert call3['call_number'].startswith("20262801")


def test_louisiana_response_areas():
    """Test that response areas are Louisiana locations."""
    from callgen.generator import CITIES_WITH_SUBDIVISIONS, CITY_TO_PARISH

    generator = CallGenerator(seed=999)
    call_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)

    # Build list of valid response areas
    valid_areas = set()
    # Add all subdivision-based areas
    for city, subdivisions in CITIES_WITH_SUBDIVISIONS.items():
        for subdivision in subdivisions:
            valid_areas.add(f"{city} {subdivision}")
    # Add all parish-based areas
    valid_areas.update(CITY_TO_PARISH.values())

    # Generate multiple calls and verify response areas
    for _ in range(20):
        call = generator.generate_call(call_time)
        assert call['response_area'] in valid_areas, \
            f"Invalid response area: {call['response_area']}"
        call_time += timedelta(minutes=5)


def test_chief_complaints():
    """Test that chief complaints are from the defined list."""
    from callgen.generator import CHIEF_COMPLAINTS
    
    generator = CallGenerator(seed=111)
    call_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
    
    # Generate multiple calls
    for _ in range(20):
        call = generator.generate_call(call_time)
        assert call['chief_complaint'] in CHIEF_COMPLAINTS
        call_time += timedelta(minutes=5)


def test_deterministic_with_seed():
    """Test that same seed produces same results."""
    call_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
    
    gen1 = CallGenerator(seed=42)
    call1 = gen1.generate_call(call_time)
    
    gen2 = CallGenerator(seed=42)
    call2 = gen2.generate_call(call_time)
    
    # Should be identical
    assert call1 == call2

