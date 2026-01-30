"""Generate sample output to verify final format."""
import sys
sys.path.insert(0, 'call_generator_app')

from datetime import datetime, timezone, timedelta
from callgen.generator import CallGenerator
from callgen.sinks.file_sink import FileSink
import json

# Create generator
gen = CallGenerator(seed=100)

# Create file sink
sink = FileSink("./test_output", "final_test", "None")
sink.open()

# Generate 20 calls
calls = []
base_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)

print("Generating 20 sample calls...\n")
for i in range(20):
    call_time = base_time + timedelta(hours=i)
    call = gen.generate_call(call_time)
    calls.append(call)
    print(f"{i+1:2d}. {call['call_number']} | {call['response_area']:30s} | {call['chief_complaint']}")

# Write to file
sink.write_batch(calls)
sink.close()

print(f"\n✅ Generated {len(calls)} calls to ./test_output/final_test.jsonl")
print("\nSample JSON record:")
print(json.dumps(calls[0], indent=2))

