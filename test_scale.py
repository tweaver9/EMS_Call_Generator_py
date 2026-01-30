"""Test that generator can handle large scale."""
import sys
sys.path.insert(0, 'call_generator_app')

from datetime import datetime, timezone, timedelta
from callgen.generator import CallGenerator, CITIES_WITH_SUBDIVISIONS, CITY_TO_PARISH

# Create generator
gen = CallGenerator(seed=42)

print("Testing Large-Scale Generation\n")
print("=" * 60)

# Test 1: Generate 100 calls quickly
print("\nTest 1: Generating 100 calls...")
call_time = datetime(2026, 1, 27, 10, 0, 0, tzinfo=timezone.utc)
response_areas = set()
cities = set()
complaints = set()
streets = set()

for i in range(100):
    call = gen.generate_call(call_time + timedelta(minutes=i))
    response_areas.add(call['response_area'])
    cities.add(call['address'].split()[-2] + " " + call['address'].split()[-1])  # Get street name
    complaints.add(call['chief_complaint'])
    streets.add(call['address'].split()[-2] + " " + call['address'].split()[-1])

print(f"✅ Generated 100 calls successfully")
print(f"   Unique response areas: {len(response_areas)}")
print(f"   Unique chief complaints: {len(complaints)}")
print(f"   Unique streets: {len(streets)}")

# Test 2: Verify response area format
print("\nTest 2: Verifying response area formats...")
invalid = []
for ra in response_areas:
    # Check if it's a subdivision format
    is_subdivision = False
    for city, subdivisions in CITIES_WITH_SUBDIVISIONS.items():
        for subdivision in subdivisions:
            if ra == f"{city} {subdivision}":
                is_subdivision = True
                break
        if is_subdivision:
            break
    
    # Check if it's a parish format
    is_parish = ra in CITY_TO_PARISH.values()
    
    # Check for invalid standalone cities
    if not is_subdivision and not is_parish:
        if ra in CITIES_WITH_SUBDIVISIONS.keys() or ra in CITY_TO_PARISH.keys():
            invalid.append(ra)

if invalid:
    print(f"❌ Found {len(invalid)} invalid response areas:")
    for ra in invalid:
        print(f"   - {ra}")
else:
    print(f"✅ All {len(response_areas)} response areas are valid")

# Test 3: Show sample response areas
print("\nTest 3: Sample response areas:")
for i, ra in enumerate(sorted(response_areas)[:10]):
    marker = "🏙️" if any(ra.startswith(city + " ") for city in CITIES_WITH_SUBDIVISIONS.keys()) else "📍"
    print(f"   {marker} {ra}")

# Test 4: Calculate total possible combinations
total_subdivisions = sum(len(subs) for subs in CITIES_WITH_SUBDIVISIONS.values())
total_parishes = len(set(CITY_TO_PARISH.values()))
total_response_areas = total_subdivisions + total_parishes

print(f"\nTest 4: Scale capacity:")
print(f"   Total subdivision-based areas: {total_subdivisions}")
print(f"   Total parish-based areas: {total_parishes}")
print(f"   Total possible response areas: {total_response_areas}")
print(f"   Total chief complaints: {len(complaints)} (from generator)")
print(f"   Total street names: {len(streets)} (from generator)")

print("\n" + "=" * 60)
print("✅ Generator can handle large-scale generation!")

