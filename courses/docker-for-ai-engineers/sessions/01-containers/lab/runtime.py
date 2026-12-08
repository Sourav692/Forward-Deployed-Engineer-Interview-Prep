import argparse
import importlib.util
import json
from pathlib import Path

LAB=Path(__file__).resolve().parent
COURSE=LAB.parents[2]
spec=importlib.util.spec_from_file_location("docker_lab_support",COURSE/"support.py")
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)

LABEL="cc05-d01"
NAME=LABEL+"-api"

def stop():
    for name in [NAME,LABEL+"-exit",LABEL+"-nginx"]:
        s.remove(name,LABEL)

def start(variant,port=18801,host="0.0.0.0",document="fixtures/knowledge.txt"):
    s.remove(NAME,LABEL)
    s.docker("run","-d","--name",NAME,"--label",f"fde.lab={LABEL}","-p",f"127.0.0.1:{port}:8000",
             "--mount",f"type=bind,source={LAB},target=/workspace,readonly","-w","/workspace","python:3.12-slim",
             "python","-m","app.server","--variant",variant,"--host",host,"--document",document)


def verify(variant,port,challenge_port=9000):
    import time
    original=(LAB/"fixtures/knowledge.txt").read_text()
    try:
        output=s.docker("run","--rm","python:3.12-slim","python","-c","import platform; print(platform.system())").stdout.strip()
        assert output=="Linux"
        cli=s.docker("run","--rm","--mount",f"type=bind,source={LAB},target=/workspace,readonly","-w","/workspace",
                     "python:3.12-slim","python","-m","app.assistant","--question","What is Docker Compose?").stdout
        assert "Answer: Docker Compose defines and runs multi-container applications." in cli
        name=LABEL+"-exit";s.remove(name,LABEL)
        s.docker("run","--name",name,"--label",f"fde.lab={LABEL}","python:3.12-slim","python","-c","print('Done')")
        state=json.loads(s.docker("inspect",name).stdout)[0]["State"]
        assert state["Status"]=="exited" and state["ExitCode"]==0
        assert "Done" in s.docker("logs",name).stdout
        collision=s.docker("run","--name",name,"python:3.12-slim","true",check=False)
        assert collision.returncode!=0
        s.docker("rm",name)
        start(variant,port);s.wait(port)
        assert s.request(port,"/ask",{"question":"What is Docker Compose?"})[1]["answer"]=="Docker Compose defines and runs multi-container applications."
        for value in [[],None,{}, {"question":" "}]:
            assert s.request(port,"/ask",value)[0]==400
        extra="Neonprobe means a live mounted fact."
        (LAB/"fixtures/knowledge.txt").write_text(original+"\n"+extra+"\n")
        for _ in range(40):
            if s.request(port,"/ask",{"question":"neonprobe"})[1]["answer"]==extra:break
            time.sleep(.1)
        else:raise AssertionError("Host edit not visible")
        s.docker("stop",NAME)
        assert json.loads(s.docker("inspect",NAME).stdout)[0]["State"]["Status"]=="exited"
        s.docker("start",NAME);s.wait(port)
        duplicate=s.docker("run","--rm","--label",f"fde.lab={LABEL}","-p",f"127.0.0.1:{port}:8000","python:3.12-slim","true",check=False)
        assert duplicate.returncode!=0
        start(variant,port,document="/absent/knowledge.txt");s.wait(port)
        assert s.request(port,"/ask",{"question":"Redis"})[0]==500
        missing=s.docker("run","--rm","python:3.12-slim","python","/workspace/app/server.py",check=False)
        assert missing.returncode!=0
        start(variant,port,host="127.0.0.1")
        time.sleep(.5)
        try:s.wait(port,seconds=2)
        except TimeoutError:pass
        else:raise AssertionError("Container-only loopback unexpectedly reachable")
        start(variant,challenge_port);s.wait(challenge_port)
        assert s.request(challenge_port,"/ask",{"question":"Redis"})[0]==200
        nginx=LABEL+"-nginx";s.remove(nginx,LABEL)
        s.docker("run","-d","--name",nginx,"--label",f"fde.lab={LABEL}","-p","127.0.0.1:18811:80","nginx:alpine")
        import urllib.request
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:18811",timeout=2) as response:
                    assert b"nginx" in response.read().lower()
                break
            except OSError:time.sleep(.1)
        else:raise AssertionError("Nginx did not serve its page")
        s.docker("stop",nginx)
        assert json.loads(s.docker("inspect",nginx).stdout)[0]["State"]["Status"]=="exited"
        s.docker("start",nginx)
        s.docker("exec",nginx,"ls","/usr/share/nginx/html")
        print(json.dumps({"nginx_lifecycle":True,"linux_runtime":True,"normal_exit":True,"name_collision":True,"json_shape_errors":True,
              "mounted_edit":True,"stop_start":True,"port_conflict":True,"missing_document":True,"missing_mount":True,
              "wrong_bind":True,"independent_host_port":challenge_port},indent=2))
    finally:
        (LAB/"fixtures/knowledge.txt").write_text(original)
        stop()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=["start","verify","stop"])
    p.add_argument("--variant",choices=["starter","solution"],default="starter");p.add_argument("--port",type=int,default=18801)
    p.add_argument("--challenge-port",type=int,default=9000)
    a=p.parse_args()
    if a.action=="start":start(a.variant,a.port)
    elif a.action=="verify":verify(a.variant,a.port,a.challenge_port)
    else:stop()
