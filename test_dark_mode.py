"""Test dark mode UI."""
import sys

# Test if Pillow is available
try:
    from PIL import Image, ImageTk
    print("✅ Pillow is installed")
    PILLOW_AVAILABLE = True
except ImportError:
    print("❌ Pillow is NOT installed - logo will not load")
    print("   Install with: pip install Pillow")
    PILLOW_AVAILABLE = False

# Try to launch the app
if PILLOW_AVAILABLE:
    print("\nLaunching app with logo...")
else:
    print("\nLaunching app without logo...")

try:
    sys.path.insert(0, 'call_generator_app')
    from callgen.ui.app import run_app
    run_app()
except Exception as e:
    print(f"\n❌ Error launching app: {e}")
    import traceback
    traceback.print_exc()

