"""TestBed.exe: a thin launcher, built with
    python -m PyInstaller --onefile --console --name TestBed --distpath . windows/testbed_launcher.py
It runs windows/testbed.py with the repo's own Python (.venv), so the steps can change without a rebuild.
Arguments are passed on (e.g. TestBed.exe --name run15).
"""
import os
import subprocess
import sys

root = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else os.path.dirname(__file__)))
if not os.path.exists(os.path.join(root, "windows", "testbed.py")):      # run from source: windows/ -> repo
    root = os.path.dirname(root)
py = os.path.join(root, ".venv", "Scripts", "python.exe")
if not os.path.exists(py):
    py = "python"
code = subprocess.call([py, os.path.join(root, "windows", "testbed.py")] + sys.argv[1:], cwd=root)
input("\nPress Enter to close this window.")
sys.exit(code)
