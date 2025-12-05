#!/usr/bin/env python3
"""
Quick diagnostic script to check your Python environment.
Run this to see which Python you're using and if fastmcp is available.
"""

import sys

print("=" * 80)
print("PYTHON ENVIRONMENT DIAGNOSTIC")
print("=" * 80)
print(f"\nPython executable: {sys.executable}")
print(f"Python version: {sys.version}")
print(f"Python path: {sys.path[0]}")

print("\n" + "=" * 80)
print("CHECKING FASTMCP INSTALLATION")
print("=" * 80)

try:
    import fastmcp
    print("\n✅ SUCCESS: fastmcp is installed and importable!")
    print(f"   Location: {fastmcp.__file__}")
    if hasattr(fastmcp, '__version__'):
        print(f"   Version: {fastmcp.__version__}")

    # Try importing Client
    from fastmcp import Client
    print("✅ fastmcp.Client is importable")

    # Try importing FastMCP
    from fastmcp import FastMCP
    print("✅ fastmcp.FastMCP is importable")

    print("\n🎉 All imports successful! You're ready to use fastmcp.")

except ImportError as e:
    print(f"\n❌ ERROR: Cannot import fastmcp")
    print(f"   Error message: {e}")
    print("\n📝 How to fix:")
    print(f"   Run this command in your terminal:")
    print(f"   {sys.executable} -m pip install 'fastmcp @ git+https://github.com/jlowin/fastmcp.git@sep-1686'")

except Exception as e:
    print(f"\n❌ UNEXPECTED ERROR: {e}")

print("\n" + "=" * 80)
