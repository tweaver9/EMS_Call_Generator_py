"""Test response area logic."""
import sys
sys.path.insert(0, 'call_generator_app')

from datetime import datetime, timezone
from callgen.generator import CallGenerator, CITIES_WITH_SUBDIVISIONS, CITY_TO_PARISH

# Create generator
gen = CallGenerator(seed=42)

print("Testing Response Area Logic\n")
print("=" * 60)

# Generate 20 calls to see variety
call_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)

subdivision_count = 0
parish_count = 0
invalid_count = 0

for i in range(20):
    call = gen.generate_call(call_time)
    response_area = call['response_area']
    
    # Check if it's a subdivision format
    is_subdivision = False
    for city, subdivisions in CITIES_WITH_SUBDIVISIONS.items():
        for subdivision in subdivisions:
            if response_area == f"{city} {subdivision}":
                is_subdivision = True
                subdivision_count += 1
                break
        if is_subdivision:
            break
    
    # Check if it's a parish format
    is_parish = response_area in CITY_TO_PARISH.values()
    if is_parish:
        parish_count += 1
    
    # Check for invalid standalone cities
    is_invalid = False
    if not is_subdivision and not is_parish:
        # Check if it's a standalone city name (which should not exist)
        if response_area in CITIES_WITH_SUBDIVISIONS.keys():
            is_invalid = True
            invalid_count += 1
            print(f"❌ INVALID: {response_area} (should have subdivision)")
        elif response_area in CITY_TO_PARISH.keys():
            is_invalid = True
            invalid_count += 1
            print(f"❌ INVALID: {response_area} (should be parish)")
    
    if not is_invalid:
        marker = "🏙️" if is_subdivision else "📍"
        print(f"{marker} {response_area}")

print("\n" + "=" * 60)
print(f"\nSummary:")
print(f"  Subdivision-based: {subdivision_count}")
print(f"  Parish-based: {parish_count}")
print(f"  Invalid: {invalid_count}")

if invalid_count == 0:
    print("\n✅ SUCCESS: All response areas follow the correct format!")
else:
    print(f"\n❌ FAIL: Found {invalid_count} invalid response areas")

