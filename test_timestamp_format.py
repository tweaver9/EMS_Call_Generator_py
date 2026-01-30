"""Quick test to verify HH:MM:SS format."""
import sys
sys.path.insert(0, 'call_generator_app')

from datetime import datetime, timezone
from callgen.generator import CallGenerator

# Create generator
gen = CallGenerator(seed=42)

# Generate a call
call_time = datetime(2026, 1, 27, 14, 30, 45, tzinfo=timezone.utc)
call = gen.generate_call(call_time)

# Print timestamps
print("Timestamp format test:")
print(f"call_in_queue_at: {call['call_in_queue_at']}")
print(f"unit_enroute_at: {call['unit_enroute_at']}")
print(f"on_scene_at: {call['on_scene_at']}")
print(f"cleared_at: {call['cleared_at']}")

# Check format
if ':' in call['call_in_queue_at'] and 'T' not in call['call_in_queue_at']:
    print("\n✅ SUCCESS: Timestamps are in HH:MM:SS format")
else:
    print(f"\n❌ FAIL: Timestamps are NOT in HH:MM:SS format")
    print(f"   Got: {call['call_in_queue_at']}")

