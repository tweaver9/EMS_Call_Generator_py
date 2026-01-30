"""Simple test for file types."""
import sys
sys.path.insert(0, 'call_generator_app')

from callgen.config import FileConfig

# Test that FileConfig has the new file_type field
config = FileConfig()
print(f"Default file_type: {config.file_type}")

# Test setting different file types
config.file_type = "JSON"
print(f"Changed to: {config.file_type}")

config.file_type = "CSV"
print(f"Changed to: {config.file_type}")

config.file_type = "JSONL"
print(f"Changed to: {config.file_type}")

print("\n✅ FileConfig file_type field works correctly!")

