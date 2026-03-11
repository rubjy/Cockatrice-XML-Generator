#!/usr/bin/env python3
"""
build.py — one-click builder for CockatriceXMLGenerator
Run this once with: python build.py
Produces a standalone executable in the dist/ folder.
"""

import sys
import subprocess
import shutil
import os

def run(cmd):
    print(f"\n>>> {' '.join(cmd)}\n")
    result = subprocess.run(cmd, check=True)
    return result

def main():
    print("=" * 55)
    print("  Cockatrice XML Generator — Build Script")
    print("=" * 55)

    # 1. Install / upgrade PyInstaller
    print("\n[1/3] Installing PyInstaller...")
    run([sys.executable, "-m", "pip", "install", "--upgrade", "pyinstaller"])

    # 2. Build the executable
    print("\n[2/3] Building executable...")
    run([
        sys.executable, "-m", "PyInstaller",
        "--onefile",            # single file output
        "--windowed",           # no terminal window on launch
        "--name", "CockatriceXMLGenerator",
        "cockatrice_xml_gui.py",
    ])

    # 3. Report
    dist_dir = os.path.join(os.path.dirname(__file__), "dist")
    exe_name = "CockatriceXMLGenerator.exe" if sys.platform == "win32" else "CockatriceXMLGenerator"
    exe_path = os.path.join(dist_dir, exe_name)

    print("\n[3/3] Done!\n")
    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"  ✓  Executable: {exe_path}")
        print(f"  ✓  Size      : {size_mb:.1f} MB")
    else:
        print("  ✗  Build may have failed — check output above.")
        sys.exit(1)

    print()
    print("  Share the file in dist/ — no Python needed to run it.")
    print()

if __name__ == "__main__":
    main()
