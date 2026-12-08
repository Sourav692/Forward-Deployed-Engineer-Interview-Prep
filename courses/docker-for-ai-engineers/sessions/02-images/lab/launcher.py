"""Exec the selected launch contract so the server receives container signals."""
import os
from pathlib import Path
import sys
from crash_course_tools import load_exercise

LAB=Path(__file__).resolve().parent
spec=load_exercise(LAB,variant=os.environ.get("LAB_VARIANT","starter")).launch_spec()
os.execv(sys.executable,[sys.executable,"-m","uvicorn",spec["module"],"--app-dir",str(LAB),"--host",spec["host"],"--port",str(spec["port"])])
