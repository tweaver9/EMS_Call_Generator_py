"""Manual test script to verify core functionality."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timezone
from callgen.generator import CallGenerator
from callgen.sinks.file_sink import FileSink
from callgen.config import AppConfig, FileConfig, OutputConfig

def test_file_generation():
    """Test generating calls to files."""
    print("Testing file generation...")
    
    # Create generator
    generator = CallGenerator(seed=42)
    
    # Create file sink with daily rotation
    sink = FileSink("./test_output", "test_calls", "Day")
    sink.open()
    
    # Generate 10 calls
    calls = []
    base_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
    
    for i in range(10):
        call_time = base_time.replace(hour=10 + i)
        call = generator.generate_call(call_time)
        calls.append(call)
        print(f"Generated: {call['call_number']} - {call['response_area']} - {call['chief_complaint']}")
    
    # Write batch
    sink.write_batch(calls)
    sink.close()
    
    print(f"\n✓ Successfully generated {len(calls)} calls to ./test_output/")
    print("Check the output directory for test_calls_2026-01-27.jsonl")

def test_campaign_times():
    """Test campaign time generation."""
    print("\nTesting campaign time generation...")
    
    from callgen.engine import CallGeneratorEngine
    from callgen.logging_utils import LogQueue
    import random
    
    config = AppConfig()
    log_queue = LogQueue()
    engine = CallGeneratorEngine(config, log_queue)
    
    # Generate campaign times
    start_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
    rng = random.Random(42)
    
    times = engine._generate_campaign_times(start_time, 20, 3600, "Poisson", rng)
    
    print(f"Generated {len(times)} timestamps for campaign")
    print(f"First: {times[0].isoformat()}")
    print(f"Last: {times[-1].isoformat()}")
    print(f"Span: {(times[-1] - times[0]).total_seconds():.1f} seconds")
    
    print("\n✓ Campaign time generation works!")

if __name__ == "__main__":
    test_file_generation()
    test_campaign_times()
    print("\n✅ All manual tests passed!")

