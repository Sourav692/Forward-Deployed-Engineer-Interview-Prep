import argparse
import importlib.util
import json
from pathlib import Path

LAB=Path(__file__).resolve().parent
COURSE=LAB.parents[2]
spec=importlib.util.spec_from_file_location("docker_lab_support",COURSE/"support.py")
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)

import shutil
import tempfile
import time

ROOT=COURSE.parents[1]
REL=LAB.relative_to(ROOT)
LABEL="cc05-d02"
IMAGE="fde-cc05-d02:lab"
NAMES=[LABEL+"-one",LABEL+"-two",LABEL+"-broken"]
OUT=ROOT/".crash-course-artifacts/docker-course/D02"

def build(variant,context=ROOT,tag=IMAGE):
    OUT.mkdir(parents=True,exist_ok=True)
    result=s.docker("build","--progress=plain","-f",context/REL/variant/"Dockerfile","-t",tag,context)
    return result.stdout+result.stderr

def start(variant,port=18802,image=IMAGE,name=NAMES[0],extra=()):
    s.remove(name,LABEL)
    s.docker("run","-d","--name",name,"--label",f"fde.lab={LABEL}","-e",f"LAB_VARIANT={variant}",
             "-p",f"127.0.0.1:{port}:8000",*extra,image)

def stop():
    for name in NAMES:s.remove(name,LABEL)

def image_sizes():
    records={}
    for name,tag in [("base","python:3.12-slim"),("application",IMAGE),("dependency_experiment",IMAGE+"-deps")]:
        item=json.loads(s.docker("image","inspect",tag).stdout)[0]
        records[name]={"tag":tag,"image_id":item["Id"],"bytes":item["Size"],"architecture":item["Architecture"]}
    return records

def verify(variant):
    try:
        with tempfile.TemporaryDirectory(prefix="cc05-d02-") as folder:
            context=Path(folder)
            for name in ["pyproject.toml","uv.lock"]:shutil.copy2(ROOT/name,context/name)
            dest=context/"courses/crash-course-kit/src"
            shutil.copytree(ROOT/"courses/crash-course-kit/src",dest,ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(LAB,context/REL,ignore=shutil.ignore_patterns("__pycache__"))
            secret=context/REL/"secrets/sentinel.key";secret.parent.mkdir();secret.write_text("fictional-build-secret-sentinel")
            (OUT/"initial-build.txt").write_text(build(variant,context))
            (OUT/"unchanged-build.txt").write_text(build(variant,context))
            start(variant);start(variant,18812,name=NAMES[1]);s.wait(18802);s.wait(18812)
            assert s.request(18802,"/health")[1]["version"]=="d02-v1"
            assert s.request(18812,"/ask",{"question":"What is PostgreSQL?"})[1]["answer"]=="PostgreSQL is a relational database."
            uid=s.docker("exec",NAMES[0],"id","-u").stdout.strip();assert uid=="10001"
            absent=s.docker("exec",NAMES[0],"test","!","-e",f"/workspace/{REL}/secrets/sentinel.key",check=False)
            assert absent.returncode==0
            denied=s.docker("exec",NAMES[0],"python","-c","from pathlib import Path; Path('/workspace/denied').write_text('x')",check=False)
            assert denied.returncode!=0 and "PermissionError" in denied.stderr
            (context/REL/"app/version.txt").write_text("d02-v2\n")
            (OUT/"source-change-build.txt").write_text(build(variant,context,IMAGE+"-v2"))
            s.docker("restart",NAMES[0]);s.wait(18802)
            assert s.request(18802,"/health")[1]["version"]=="d02-v1"
            start(variant,image=IMAGE+"-v2");s.wait(18802)
            assert s.request(18802,"/health")[1]["version"]=="d02-v2"
            # Change the real dependency contract in the isolated context, not the repository lock.
            project=context/"pyproject.toml"
            project.write_text(project.read_text().replace('docker = [','docker = [\n    "httpx>=0.28,<1",',1))
            s.command("uv","lock","--project",context)
            (OUT/"dependency-change-build.txt").write_text(build(variant,context,IMAGE+"-deps"))
            start(variant,image=IMAGE+"-deps");s.wait(18802)
            assert s.docker("exec",NAMES[0],"python","-c","import httpx; print(httpx.__version__)").returncode==0
            start(variant,18822,name=NAMES[2],extra=("-e","DOCUMENT_PATH=/missing"));s.wait(18822)
            assert s.request(18822,"/ask",{"question":"Redis"})[0]==503
            wrong=s.docker("run","--rm","--entrypoint","python",IMAGE,"-m","uvicorn","absent.main:app",check=False)
            assert wrong.returncode!=0 and "absent" in wrong.stderr
            size=json.loads(s.docker("image","inspect",IMAGE).stdout)[0]["Size"]
            (OUT/"image-history.txt").write_text(s.docker("history",IMAGE).stdout)
            print(json.dumps({"two_instances":True,"uid":int(uid),"secret_excluded":True,"permission_denied":True,
                 "old_image_after_restart":True,"recreated_version":"d02-v2","dependency_change_import":True,
                 "missing_document_503":True,"wrong_import_rejected":True,"image_bytes":size,"image_comparison":image_sizes(),"build_logs":str(OUT)},indent=2))
    finally:stop()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=["build","start","verify","stop"])
    p.add_argument("--variant",choices=["starter","solution"],default="starter");a=p.parse_args()
    if a.action=="build":print(build(a.variant))
    elif a.action=="start":start(a.variant)
    elif a.action=="verify":verify(a.variant)
    else:stop()
