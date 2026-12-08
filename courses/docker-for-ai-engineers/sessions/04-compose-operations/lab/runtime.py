import argparse
import importlib.util
import json
from pathlib import Path

LAB=Path(__file__).resolve().parent
COURSE=LAB.parents[2]
spec=importlib.util.spec_from_file_location("docker_lab_support",COURSE/"support.py")
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


from concurrent.futures import ThreadPoolExecutor
import os
import time

LABEL="cc05-d04"
PROJECT="cc05-d04"
DEFAULT_VOLUME="cc03-d03-pgdata"

class Runtime:
    def __init__(self,variant="starter",port=18804,volume=DEFAULT_VOLUME,override=None,standalone=False,project=PROJECT,ttl=60):
        if variant not in {"starter","solution"}:raise ValueError("Invalid variant")
        if volume!=DEFAULT_VOLUME and not volume.startswith("cc05-d04-"):
            raise ValueError("Use the D03 volume or a dedicated cc05-d04-* volume")
        if not isinstance(ttl,int) or ttl<1:raise ValueError("TTL must be positive")
        self.variant,self.port,self.volume=variant,port,volume
        self.standalone=standalone
        if project not in {PROJECT, PROJECT+"-capstone"}:raise ValueError("Use the dedicated lab or capstone project")
        self.project=project
        self.override=Path(override).resolve() if override else LAB/variant/"compose.yaml"
        self.env={**os.environ,"CC05_VARIANT":variant,"CC05_PORT":str(port),"CC05_VOLUME":volume,"CC05_TTL":str(ttl)}

    def compose(self,*args,check=True):
        files=["-f",self.override] if self.standalone else ["-f",LAB/"compose.yaml","-f",self.override]
        return s.command("docker","compose","--project-directory",LAB,"-p",self.project,*files,*args,check=check,env=self.env)

    def guard(self):
        ids=s.docker("ps","-aq","--filter",f"label=com.docker.compose.project={self.project}").stdout.split()
        for name in ids:s.owned("container",name,LABEL)

    def prepare(self):
        self.guard()
        owner="cc03-d03" if self.volume==DEFAULT_VOLUME else LABEL
        if not s.owned("volume",self.volume,owner):
            s.docker("volume","create","--label",f"fde.lab={owner}",self.volume)
        active=s.docker("ps","-q","--filter",f"volume={self.volume}").stdout.split()
        for name in active:
            data=json.loads(s.docker("inspect",name).stdout)[0]
            if data["Config"].get("Labels",{}).get("com.docker.compose.project")!=self.project:
                raise RuntimeError("Volume is used by another running database; stop that lab before D04")

    def config(self):
        return json.loads(self.compose("config","--format","json").stdout)

    def up(self,build=True):
        self.prepare();self.compose("config","--quiet")
        cfg=self.config()
        for name,service in cfg["services"].items():
            if service.get("labels",{}).get("fde.lab")!=LABEL:
                raise ValueError(f"Service {name} requires this lab ownership label before startup")
        args=["up","-d","--wait","--wait-timeout","75"]
        if build:args.append("--build")
        self.compose(*args)
        s.wait(self.port,"/ready")

    def stop(self):
        self.guard()
        self.compose("--profile","diagnostics","down","--remove-orphans")

    def cid(self,service):
        return self.compose("ps","-aq",service).stdout.strip()

    def sql(self,text):
        return self.compose("exec","-T","postgres","psql","-U","aiuser","-d","aidb","-Atc",text).stdout.strip()

    def smoke(self):
        assert s.request(self.port,"/health")[0]==200
        assert s.request(self.port,"/ready")[0]==200
        assert s.request(self.port,"/documents")[1]["total"]==6
        # Only the dedicated lab cache is cleared; database history is retained.
        self.compose("exec","-T","redis","redis-cli","FLUSHDB")
        one=s.request(self.port,"/ask",{"question":"What is Docker Compose?"})[1]
        two=s.request(self.port,"/ask",{"question":"What is Docker Compose?"})[1]
        assert one["cache_hit"] is False and two["cache_hit"] is True
        assert one["answer"]==two["answer"] and "Docker Compose" in one["answer"]
        assert len(s.request(self.port,"/history")[1]["items"])>=2
        return {"health":True,"readiness":True,"documents":True,"cache":True,"history":True}

    def verify(self):
        # The teaching default stays 60; verification explicitly shortens the TTL.
        self.env["CC05_TTL"]="2"
        try:
            self.up()
            cfg=self.config();api=cfg["services"]["api"]
            assert not cfg["services"]["postgres"].get("ports") and not cfg["services"]["redis"].get("ports")
            assert all(api["depends_on"][name]["condition"]=="service_healthy" for name in ["postgres","redis"])
            assert "/ready" in api["healthcheck"]["test"][-1] and cfg["volumes"]["pgdata"]["external"]
            result=self.smoke()
            time.sleep(2.2)
            expired=s.request(self.port,"/ask",{"question":"What is Docker Compose?"})[1]
            assert expired["cache_hit"] is False
            result["cache_expired"]=True
            assert s.request(self.port,"/slow-ask?delay=-1",{"question":"Redis"})[0]==400
            oneoff=self.compose("run","--rm","--no-deps","-w","/workspace/courses/docker-for-ai-engineers/sessions/04-compose-operations/lab",
                                "api","python","-m","app.assistant","--question","What is Redis?","--document","/data/knowledge.txt").stdout
            assert "Redis can support caching and background job queues." in oneoff
            uid=self.compose("exec","-T","api","id","-u").stdout.strip()
            assert uid=="10001"
            readonly=self.compose("exec","-T","api","python","-c","from pathlib import Path; Path('/data/probe').write_text('denied')",check=False)
            assert readonly.returncode!=0 and "Read-only file system" in readonly.stderr
            result.update(nonroot_uid=int(uid),readonly_mount=True)
            dns=self.compose("exec","-T","api","python","-c","import socket,json;print(json.dumps({n:socket.gethostbyname(n) for n in ['postgres','redis']}))").stdout
            before=int(self.sql("SELECT COUNT(*) FROM question_history"))
            self.stop();self.up(build=False)
            assert int(self.sql("SELECT COUNT(*) FROM question_history"))==before
            self.compose("stop","redis")
            assert s.request(self.port,"/health")[0]==200 and s.request(self.port,"/ready")[0]==503
            self.compose("start","redis");s.wait(self.port,"/ready")
            # A bounded in-flight request holds one identifiable connection during graceful stop.
            with ThreadPoolExecutor(max_workers=1) as pool:
                future=pool.submit(s.request,self.port,"/slow-ask?delay=2",{"question":"What is Redis?"})
                for _ in range(40):
                    if self.sql("SELECT COUNT(*) FROM pg_stat_activity WHERE application_name='cc05-d04-slow'")=="1":break
                    time.sleep(.05)
                else:raise AssertionError("In-flight connection was not observed")
                self.compose("stop","api")
                assert future.result(timeout=10)[0]==200
            assert self.sql("SELECT COUNT(*) FROM pg_stat_activity WHERE application_name='cc05-d04-slow'")=="0"
            assert int(self.sql("SELECT COUNT(*) FROM question_history"))==before+1
            logs=self.compose("logs","--no-color","api").stdout
            assert "slow_completed" in logs and "slow_connection_closed" in logs
            state=json.loads(s.docker("inspect",self.cid("api")).stdout)[0]["State"]
            assert state["ExitCode"]==0 and not state["OOMKilled"]
            self.compose("up","-d","--wait","api");s.wait(self.port,"/ready")
            self.compose("--profile","diagnostics","up","-d","--no-deps","resource-probe")
            probe=self.cid("resource-probe")
            stats=s.docker("stats","--no-stream","--format","{{.MemUsage}} {{.CPUPerc}}",probe).stdout.strip()
            s.docker("wait",probe)
            item=json.loads(s.docker("inspect",probe).stdout)[0]
            assert item["State"]["OOMKilled"] and item["State"]["ExitCode"]==137
            assert item["HostConfig"]["Memory"]==64*1024*1024
            result.update(dns=json.loads(dns),history_retained=before,graceful_request_completed=True,
                          slow_connection_closed=True,api_exit_code=state["ExitCode"],resource_exit_code=137,
                          oom_killed=True,memory_limit_bytes=item["HostConfig"]["Memory"],resource_stats=stats)
            print(json.dumps(result,indent=2))
            return result
        finally:self.stop()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=["config","start","smoke","verify","stop"])
    p.add_argument("--variant",choices=["starter","solution"],default="starter")
    p.add_argument("--port",type=int,default=18804);p.add_argument("--volume",default=DEFAULT_VOLUME);p.add_argument("--override");p.add_argument("--standalone",action="store_true");p.add_argument("--project",default=PROJECT);p.add_argument("--ttl",type=int,default=60)
    a=p.parse_args();r=Runtime(a.variant,a.port,a.volume,a.override,a.standalone,a.project,a.ttl)
    if a.action=="config":r.compose("config","--quiet");print("Compose configuration is valid")
    elif a.action=="start":r.up()
    elif a.action=="smoke":print(json.dumps(r.smoke(),indent=2))
    elif a.action=="verify":r.verify()
    else:r.stop()
