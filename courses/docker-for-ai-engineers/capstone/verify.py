"""Run the Docker capstone against an explicitly selected candidate or reference."""
import argparse
import subprocess
import sys
from pathlib import Path

CAP=Path(__file__).resolve().parent
RUNTIME=CAP.parent/"sessions/04-compose-operations/lab/runtime.py"
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--variant",choices=["starter","solution"],default="starter")
    args=parser.parse_args()
    # Application code is the supplied checkpoint, but Dockerfile and Compose are the selected candidate's.
    subprocess.run([sys.executable,str(RUNTIME),"verify","--variant","solution","--standalone",
                    "--override",str(CAP/args.variant/"compose.yaml"),"--volume","cc05-d04-capstone","--project","cc05-d04-capstone"],check=True)
