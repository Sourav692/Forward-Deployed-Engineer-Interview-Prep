"""Behavioural contracts evaluated against the current notebook namespace.

Checks use candidate functions directly. Exceptions are shown as failed evidence,
never converted to a pass. Strict mode raises after collecting all failures.
"""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx

from integrations_course import FakeClock, TicketService, c, scripted


def expect(kind, call):
    try:
        call()
    except kind as failure:
        return failure
    raise AssertionError(f"Expected {kind.__name__}; no such error was raised")


def ticket(ident="1", **changes):
    return {"id": ident, "title": f"Ticket {ident}", "status": "open", **changes}


def page(items=None, cursor=None, snapshot="snap-1"):
    return {"items": [ticket()] if items is None else items,
            "next_cursor": cursor, "snapshot": snapshot}


def _classification(ns):
    fn = ns["classify"]
    for status, action, error in [
        (200, "return", None), (201, "return", None),
        (401, "replace_credentials", "LegacyAuthentication"),
        (403, "request_permission", "LegacyPermissionDenied"),
        (404, "check_route_or_id", "LegacyNotFound"),
        (409, "reconcile_conflict", "LegacyConflict"),
        (429, "honor_hint_or_backoff", "LegacyRateLimited"),
        (503, "bounded_retry", "LegacyUnavailable"),
        (500, "investigate_service", "LegacyUnavailable"),
        (400, "fix_request", "LegacyBadResponse"),
    ]:
        def run(status=status, action=action, error=error):
            got = fn(status=status)
            assert got == {"retry": status in {429, 503}, "action": action, "error": error}, got
        yield f"HTTP {status} maps to {action}", run
    for signal in ["read_timeout", "connect_timeout"]:
        def run(signal=signal):
            assert fn(signal=signal)["retry"] is True
            assert fn(signal=signal, method="POST")["action"] == "reconcile"
        yield f"{signal}: safe read versus unknown write", run
    for signal in ["invalid_json", "schema", "connect_error"]:
        yield f"{signal} never retries", lambda signal=signal: _assert(fn(signal=signal)["retry"] is False)
    yield "expired credentials require explicit evidence", lambda: _assert(fn(status=401, auth_reason="expired")["action"] == "renew_credentials")
    yield "unsafe 503 POST stops; supported replay is explicit", lambda: _assert(
        fn(status=503, method="POST")["retry"] is False
        and fn(status=503, method="POST", replay_safe=True)["retry"] is True)
    for options in [{"status": True}, {"status": 99}, {"status": 200, "method": ""}, {"signal": "unknown"}]:
        yield f"reject invalid classifier input {options}", lambda options=options: expect(ValueError, lambda: fn(**options))


def _assert(condition, evidence="Unexpected observation"):
    assert condition, evidence


def _client_cases(ns):
    cls = ns["TicketClient"]
    def make(actions=None, **options):
        clock = options.pop("clock", FakeClock())
        target = TicketService({"GET /tickets/{id}": actions or []})
        return cls("https://tickets.test", "course-read-token", transport=target.transport(clock), clock=clock, **options), target

    def success():
        client, target = make()
        with client:
            assert client.get_ticket("1")["id"] == "1"
            assert client.get_ticket("2")["id"] == "2"
        assert client.http.is_closed and target.calls == 2
        expect(c.LegacyUnavailable, lambda: client.get_ticket("1"))
    yield "two reads reuse one closable client; closed use is rejected", success
    for action in [{"body": []}, {"body": None}, {"body": {"id": "1"}}, {"body": ticket(title=7)}, {"malformed_json": True}]:
        def run(action=action):
            client, _ = make([action])
            with client:
                expect(c.LegacyBadResponse, lambda: client.get_ticket("1"))
        yield f"reject malformed reply {action}", run
    def optional():
        client, _ = make([{"body": ticket(extra="ignored")}])
        with client:
            assert set(client.get_ticket("1")) == {"id", "title", "status"}
    yield "ignore optional fields while preserving canonical required fields", optional
    for status, kind in [(401,c.LegacyAuthentication),(403,c.LegacyPermissionDenied),(404,c.LegacyNotFound),(409,c.LegacyConflict),(429,c.LegacyRateLimited),(503,c.LegacyUnavailable)]:
        def run(status=status, kind=kind):
            client, target = make([{"status": status}])
            with client:
                failure = expect(kind, lambda: client.get_ticket("1", request_id="read-one"))
                assert failure.attempts == 1 and failure.request_id == "read-one"
                assert target.calls == 1
        yield f"stable {status} error after exactly one call", run
    for signal, kind in [("read_timeout",c.LegacyTimeout),("connect_error",c.LegacyUnavailable)]:
        def run(signal=signal,kind=kind):
            client,_=make([{"error":signal}])
            with client:
                expect(kind,lambda:client.get_ticket("1"))
        yield f"translate {signal} without raw exception text",run
    def late():
        client, _ = make([{"elapsed": 2}])
        with client:
            expect(c.LegacyBudgetExceeded, lambda: client.get_ticket("1", budget=1))
    yield "reject successful response after the elapsed budget", late
    def late_decode():
        clock=FakeClock();client,_=make(clock=clock)
        def decoder(value):
            clock.advance(2)
            return value
        with client:
            expect(c.LegacyBudgetExceeded,lambda:client.request_json("GET","/tickets/1",budget=1,decoder=decoder))
    yield "reject validation that finishes after the budget",late_decode
    def boundaries():
        client,target=make()
        with client:
            expect(ValueError,lambda:client.get_json("https://elsewhere.test/tickets"))
            expect(ValueError,lambda:client.request_json("GET","/tickets",headers={"Authorization":"override"}))
            expect(ValueError,lambda:client.get_ticket("../other"))
        assert target.calls==0
    yield "relative service paths and owned identity cannot be overridden",boundaries
    def phase_limits():
        client,target=make()
        seen=[]
        original=client.http._transport
        def handler(request):
            seen.append(request.extensions["timeout"])
            return original.handle_request(request)
        client.http._transport=httpx.MockTransport(handler)
        with client:
            client.get_ticket("1",budget=0.5)
        assert seen and all(value<=0.5 for value in seen[0].values())
    yield "phase timeout allocations are clamped to remaining duration",phase_limits


def _retry_cases(ns):
    fn = ns["call_with_retry"]
    def run(sequence, **options):
        clock = FakeClock()
        send,calls = scripted(sequence, clock)
        events=[]
        result=fn(send, clock=clock, sleep=clock.sleep, uniform=lambda a,b:b/2, events=events, **options)
        return result,calls,clock,events
    def recovery():
        result,calls,clock,events=run([{"status":503},{"status":503},{"status":200}])
        assert result.status_code==200 and len(calls)==3
        assert clock.waits==[0.125,0.25] and [e["outcome"] for e in events]==["retry","retry","success"]
    yield "503, 503, 200: three calls, two jitter waits, one success",recovery
    for status in [408,429,502,503,504]:
        yield f"selected {status} recovers",lambda status=status:_assert(run([{"status":status},{"status":200}])[0].status_code==200)
    for status in [400,401,403,404,409,500]:
        yield f"unselected {status} stops",lambda status=status:expect(ns["PermanentFailure"],lambda:run([{"status":status},{"status":200}]))
    for signal in ["connect_timeout","read_timeout"]:
        yield f"selected {signal} recovers",lambda signal=signal:_assert(len(run([{"error":signal},{"status":200}])[1])==2)
    yield "generic connection error stops",lambda:expect(ns["PermanentFailure"],lambda:run([{"error":"connect_error"}]))
    yield "unsafe POST stops without replay",lambda:expect(ns["UnsafeReplay"],lambda:run([{"status":503}],method="POST"))
    yield "explicit safe POST may recover",lambda:_assert(len(run([{"status":503},{"status":200}],method="POST",replay_safe=True)[1])==2)
    def last():
        clock=FakeClock();send,calls=scripted([{"status":503}]*3,clock)
        error=expect(ns["RetryExhausted"],lambda:fn(send,clock=clock,sleep=clock.sleep,uniform=lambda a,b:b))
        assert error.attempts==3 and len(calls)==3 and clock.waits==[0.25,0.5]
    yield "no wait after the final attempt",last
    yield "a wait cannot consume all remaining time",lambda:expect(ns["BudgetExceeded"],lambda:run([{"status":503}],budget=0.1))
    yield "late success is rejected",lambda:expect(ns["BudgetExceeded"],lambda:run([{"status":200,"elapsed":2}],budget=1))
    def clamp():
        _,calls,_,_=run([{"status":503,"elapsed":0.4},{"status":200}],budget=1,attempt_timeout=5)
        assert abs(calls[0]-1)<1e-8 and abs(calls[1]-.475)<1e-8
    yield "every attempt receives the shrinking timeout",clamp
    yield "present hint requires a parser",lambda:expect(ns["RetryAfterRequired"],lambda:run([{"status":429,"headers":{"Retry-After":"1"}}]))
    for options in [{"max_attempts":0},{"max_attempts":True},{"budget":0},{"budget":float('nan')},{"cap":-1}]:
        yield f"reject invalid retry settings {options}",lambda options=options:expect(ValueError,lambda:run([{"status":200}],**options))
    for attempt,cap in [(1,.25),(2,.5),(5,4),(100,4)]:
        yield f"jitter ceiling on attempt {attempt}",lambda attempt=attempt,cap=cap:_assert(ns['jitter_delay'](attempt,uniform=lambda a,b:b)==cap)
    yield "zero-base jitter handles a very large attempt without growth",lambda:_assert(ns['jitter_delay'](10**12,base=0)==0)


def _hint_cases(ns):
    from integrations_course.checkpoints import retries as retry
    parse,fn=ns["parse_retry_after"],ns["call_with_hints"]
    for value,expected in [(None,None),("2",2),("0",0),("Tue, 14 Nov 2023 22:13:22 GMT",2),("Tue, 14 Nov 2023 22:13:00 GMT",0),("Tue Nov 14 22:13:22 2023",2)]:
        yield f"hint {value!r} becomes {expected}",lambda value=value,expected=expected:_assert(parse(value,now=1700000000)==expected)
    for value in ["", "-1", "1.5", "elephants", "9"*11, object()]:
        yield f"reject malformed hint {str(value)[:20]}",lambda value=value:expect(ValueError,lambda:parse(value,now=1700000000))
    def trace(header,budget=5):
        clock=FakeClock();send,calls=scripted([{"status":429,"headers":header},{"status":200}],clock)
        result=fn(send,budget=budget,clock=clock,sleep=clock.sleep,wall_clock=lambda:1700000000,uniform=lambda a,b:b/2)
        return result,calls,clock
    yield "service seconds replace jitter inside one owner",lambda:_assert(trace({"Retry-After":"2"})[2].waits==[2])
    yield "missing hint retains full jitter",lambda:_assert(trace({})[2].waits==[.125])
    yield "non-fitting hint stops without waiting",lambda:expect(retry.BudgetExceeded,lambda:trace({"Retry-After":"2"},budget=1))
    yield "malformed hint stops through typed policy failure",lambda:expect(retry.RetryAfterRequired,lambda:trace({"Retry-After":"bad"}))
    def last():
        clock=FakeClock();send,calls=scripted([{"status":429,"headers":{"Retry-After":"2"}}],clock)
        expect(retry.RetryExhausted,lambda:fn(send,max_attempts=1,clock=clock,sleep=clock.sleep))
        assert clock.waits==[] and len(calls)==1
    yield "last failed attempt schedules no hint wait",last


def _page_cases(ns):
    fn=ns['collect_pages']
    def collect(rows,**options):
        clock=options.pop('clock',FakeClock());seen=[];iterator=iter(rows)
        def fetch(cursor,*,budget):
            seen.append((cursor,budget))
            value=next(iterator)
            clock.advance(value.pop('_elapsed',0))
            return value
        result=fn(fetch,clock=clock,**options)
        return result,seen
    def normal():
        rows,seen=collect([page([ticket()],"next"),page([ticket(),ticket("2")])])
        assert [r['id'] for r in rows]==['1','2'] and [s[0] for s in seen]==[None,'next']
    yield "opaque cursors collect all pages and merge exact duplicates",normal
    for rows,label in [
        ([page(cursor='next'),page([ticket(title='changed')])],'conflicting record'),
        ([page(cursor='next'),page([ticket('2')],snapshot='other')],'changed snapshot'),
        ([page(cursor='next'),page(cursor='next')],'cursor cycle'),
        ([{'items':None}],'malformed page'),
    ]:
        yield f"reject {label}",lambda rows=rows:expect(c.LegacyBadResponse,lambda:collect(deepcopy(rows)))
    yield "page cap cannot masquerade as complete",lambda:expect(c.LegacyBadResponse,lambda:collect([page(cursor='next')],max_pages=1))
    def shrinking():
        _,seen=collect([{**page(cursor='next'),'_elapsed':.4},page([ticket('2')])],budget=1)
        assert seen[0][1]==1 and abs(seen[1][1]-.6)<1e-8
    yield "one outer deadline shrinks per-page request budgets",shrinking
    yield "reject a page arriving at the deadline",lambda:expect(c.LegacyBudgetExceeded,lambda:collect([{**page(),'_elapsed':1}],budget=1))
    def failure():
        calls=[]
        def fetch(cursor,*,budget):
            calls.append(cursor)
            raise c.LegacyUnavailable()
        expect(c.LegacyUnavailable,lambda:fn(fetch))
        assert calls==[None]
    yield "failed fetch is not retried by the page loop",failure
    yield "empty complete snapshot is valid",lambda:_assert(collect([page([])])[0]==[])
    yield "invalid page cap is rejected before fetching",lambda:expect(ValueError,lambda:collect([],max_pages=True))


def _write_cases(ns):
    from integrations_course.checkpoints import retries as retry
    contract,event,final=ns['write_contract'],ns['event_record'],ns['final_error']
    yield "only supported writes with a key permit replay",lambda:_assert(
        contract('Title','key-1',supported=True)['replay_safe'] is True
        and contract('Title','key-1',supported=False)=={'payload':{'title':'Title'},'headers':{},'replay_safe':False}
        and contract('Title',supported=True)['replay_safe'] is False)
    for title,key in [('',None),('x'*121,None),('Title','bad key'),('Title','')]:
        yield "reject invalid title or key",lambda title=title,key=key:expect(ValueError,lambda:contract(title,key,supported=True))
    def write(supported):
        target=TicketService({'POST /tickets':[{'error':'post_commit_timeout'}]},idempotency=supported)
        clock=FakeClock();value=contract('A new ticket','operation-1',supported=supported)
        with httpx.Client(base_url='https://tickets.test',transport=target.transport(clock),headers={'Authorization':'Bearer course-write-token'}) as http:
            def send(*,timeout):
                return http.post('/tickets',json=value['payload'],headers=value['headers'],timeout=timeout)
            if supported:
                response=retry.call_with_retry(send,method='POST',replay_safe=value['replay_safe'],clock=clock,sleep=clock.sleep)
                assert response.status_code==201 and target.calls==2
            else:
                expect(retry.UnsafeReplay,lambda:retry.call_with_retry(send,method='POST',replay_safe=value['replay_safe'],clock=clock,sleep=clock.sleep))
                assert target.calls==1
        assert target.side_effects==1
    yield "supported lost-response replay creates one effect",lambda:write(True)
    yield "unsupported lost response stops after one committed effect",lambda:write(False)
    def conflict():
        target=TicketService();a=contract('First','stable',supported=True);b=contract('Changed','stable',supported=True)
        with httpx.Client(base_url='https://tickets.test',transport=target.transport(),headers={'Authorization':'Bearer course-write-token'}) as http:
            assert http.post('/tickets',json=a['payload'],headers=a['headers']).status_code==201
            assert http.post('/tickets',json=b['payload'],headers=b['headers']).status_code==409
        assert target.side_effects==1
    yield "same operation key with a changed payload conflicts",conflict
    def redaction():
        raw={'service':'tickets','request_id':'safe-id','method':'POST','route':'/tickets','status':201,
             'attempt':2,'duration':.5,'delay':.2,'category':'response','outcome':'success','kind':'attempt',
             'headers':{'Authorization':'SECRET_SENTINEL'},'body':'SECRET_SENTINEL','title':'SECRET_SENTINEL',
             'quota_remaining':'7','quota_reset':'2000'}
        before=deepcopy(raw);value=event(raw)
        assert raw==before and 'SECRET_SENTINEL' not in json.dumps(value)
        assert set(value)=={'kind','service','method','route','request_id','status','attempt','delay','duration','category','outcome','quota_remaining','quota_reset'}
        assert value['quota_remaining']==7 and value['kind']=='attempt' and value['attempt']==2
    yield "allowlist drops raw secrets and preserves validated evidence",redaction
    def defaults():
        value=event({'request_id':'email@example.test','route':'/tickets/secret','service':'bad name','method':'BAD',
                     'status':True,'duration':float('inf'),'delay':-1,'category':'secret','outcome':'secret'})
        assert value['request_id']=='invalid' and value['route']=='/unknown' and value['service']=='unknown'
        assert value['duration']==value['delay']==0 and value['status'] is None
        assert value['category']=='integration' and value['outcome']=='failure' and value['method']=='OTHER'
    yield "malformed diagnostic fields receive safe defaults",defaults
    for failure,kind in [(retry.UnsafeReplay('secret',1),c.UnsafeWrite),(retry.BudgetExceeded('secret',2),c.LegacyBudgetExceeded),(retry.RetryAfterRequired('secret',1),c.LegacyRateLimited)]:
        def run(failure=failure,kind=kind):
            value=final(failure,[],request_id='trace-one')
            assert isinstance(value,kind) and value.attempts==failure.attempts and value.request_id=='trace-one' and 'secret' not in str(value)
        yield f"translate {type(failure).__name__} safely",run
    yield "final HTTP auth category survives policy translation",lambda:_assert(isinstance(final(retry.PermanentFailure('hidden',1),[{'status':401}],request_id='trace'),c.LegacyAuthentication))


def _capstone_cases(ns):
    cls=ns['IntegrationClient']
    def make(scripts=None,**options):
        clock=options.pop('clock',FakeClock())
        target=TicketService(scripts,idempotency=options.get('idempotency_supported',False))
        client=cls('https://tickets.test','course-write-token',transport=target.transport(clock),clock=clock,
                   uniform=lambda a,b:b/2,**options)
        return client,target,clock
    def baseline():
        client,target,clock=make({'GET /tickets/{id}':[{'status':503},{'status':503}],
                                  'POST /tickets':[{'error':'post_commit_timeout'}]},idempotency_supported=True)
        with client:
            assert client.get_ticket('1')['id']=='1'
            assert client.create_ticket('New','new-op')['title']=='New'
            assert len(client.list_tickets(page_size=2))==5
        assert target.calls==8 and target.side_effects==1
        assert client.metrics['requests']==8 and client.metrics['retries']==3 and client.metrics['operations']==5
        assert len([e for e in client.events if e['kind']=='final'])==5
        assert client.http.is_closed and len(clock.waits)==3
    yield "integrated read recovery, supported create, pages, counters, and closure",baseline
    def unsafe():
        client,target,_=make({'POST /tickets':[{'error':'post_commit_timeout'}]})
        with client:
            failure=expect(c.UnsafeWrite,lambda:client.create_ticket('New',request_id='unsafe-one'))
            assert failure.attempts==1 and failure.request_id=='unsafe-one'
        assert target.calls==target.side_effects==1 and client.metrics['failures']==1
    yield "unsupported uncertain create never replays",unsafe
    for status,kind in [(401,c.LegacyAuthentication),(403,c.LegacyPermissionDenied),(409,c.LegacyConflict),(500,c.LegacyUnavailable)]:
        def run(status=status,kind=kind):
            client,target,_=make({'GET /tickets/{id}':[{'status':status}]})
            with client:
                expect(kind,lambda:client.get_ticket('1'))
            assert target.calls==1 and client.events[-1]['outcome']=='failure'
        yield f"capstone preserves permanent status {status}",run
    for action in [{'malformed_json':True},{'body':ticket(title=0)}]:
        def run(action=action):
            client,target,_=make({'GET /tickets/{id}':[action]})
            with client:
                expect(c.LegacyBadResponse,lambda:client.get_ticket('1'))
            assert target.calls==1 and client.events[-1]['category']=='bad_response'
        yield "capstone rejects invalid successful response without retry",run
    def version_two():
        scripts={'GET /tickets/{id}':[{'schema':'v2'}], 'POST /tickets':[{'schema':'v2'}],
                 'GET /tickets':[{'schema':'v2'}]*5}
        client,_,_=make(scripts,schema_version=2,idempotency_supported=True)
        with client:
            assert client.get_ticket('1')['id']=='1'
            assert set(client.create_ticket('Version two','v2'))=={'id','title','status'}
            rows=client.list_tickets(page_size=1)
            assert [r['id'] for r in rows]==['1','2','3','4','5']
    yield "version-two adaptation reaches reads, creates, and changed page sizes",version_two
    def ambiguous():
        client,_,_=make(schema_version=2)
        with client:
            expect(c.LegacyBadResponse,lambda:client.decode_ticket({'id':'1','ticket_id':'2','title':'T','status':'open'}))
            expect(c.LegacyBadResponse,lambda:client.decode_ticket(ticket()))
    yield "conflicting or missing version-two identifiers are rejected",ambiguous
    def budget():
        client,target,_=make({'GET /tickets':[{'elapsed':.6},{'elapsed':.6}]})
        with client:
            expect(c.LegacyBudgetExceeded,lambda:client.list_tickets(budget=1))
        assert target.calls==2
    yield "pagination shares one caller budget instead of resetting it",budget
    def hint():
        client,target,clock=make({'GET /tickets/{id}':[{'status':429,'headers':{'Retry-After':'1'}}]})
        with client:
            assert client.get_ticket('1',budget=2)['id']=='1'
        assert target.calls==2 and clock.waits==[1]
    yield "capstone honours service hints through the existing retry owner",hint
    def late_decoder():
        client,_,clock=make()
        def decode(value):
            clock.advance(2)
            return value
        with client:
            expect(c.LegacyBudgetExceeded,lambda:client.request_json('GET','/tickets/1',budget=1,decoder=decode))
    yield "capstone includes response validation in the elapsed budget",late_decoder
    def diagnostic():
        client,_,_=make({'GET /tickets/{id}':[{'body':ticket(title='SECRET_SENTINEL')}]})
        with client:
            client.get_ticket('1',request_id='safe-trace')
        output=json.dumps(client.events)
        assert 'SECRET_SENTINEL' not in output and 'course-write-token' not in output
        assert all(e['request_id']=='safe-trace' for e in client.events)
    yield "capstone emits bounded evidence without payload or credential leakage",diagnostic
    def late_send():
        client,_,_=make({'GET /tickets/{id}':[{'elapsed':2}]})
        with client:
            expect(c.LegacyBudgetExceeded,lambda:client.get_ticket('1',budget=1))
    yield "capstone rejects an in-flight result that arrives too late",late_send


def _resume_cases(ns):
    fn=ns['collect_pages']
    def interruption():
        with TemporaryDirectory() as directory:
            path=Path(directory)/'nested/state.json'
            def first(cursor):
                if cursor is None:return page(cursor='next')
                raise c.LegacyUnavailable('interrupted')
            expect(c.LegacyUnavailable,lambda:fn(first,path,scope='reader'))
            saved=json.loads(path.read_text())
            assert saved['next_cursor']=='next' and saved['records']==[ticket()] and saved['complete'] is False
            calls=[]
            def resume(cursor):
                calls.append(cursor);return page([ticket('2')])
            assert len(fn(resume,path,scope='reader'))==2 and calls==['next']
            assert len(fn(lambda cursor:(_ for _ in ()).throw(AssertionError('Must not fetch')),path,scope='reader',max_pages=1))==2
    yield "publish first page, interrupt, resume, and reuse complete state without fetching",interruption
    def conflict(kind):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'state.json'
            rows=iter([page(cursor='next'),page([ticket(title='changed')]) if kind=='record' else page([ticket('2')],snapshot='other')])
            expect(c.LegacyBadResponse,lambda:fn(lambda cursor:next(rows),path))
            assert json.loads(path.read_text())['records']==[ticket()]
    yield "conflicting records do not replace the last committed page",lambda:conflict('record')
    yield "snapshot changes do not replace the last committed page",lambda:conflict('snapshot')
    def atomic_failure():
        with TemporaryDirectory() as directory:
            path=Path(directory)/'state.json'
            def interrupted(cursor):
                if cursor is None:return page(cursor='next')
                raise c.LegacyUnavailable()
            expect(c.LegacyUnavailable,lambda:fn(interrupted,path))
            before=path.read_bytes()
            with patch('os.replace',side_effect=OSError('injected replace failure')):
                expect(OSError,lambda:fn(lambda cursor:page([ticket('2')]),path))
            assert path.read_bytes()==before and list(path.parent.iterdir())==[path]
    yield "atomic replacement failure preserves the previous file and removes temporary output",atomic_failure
    def corrupted(mutation):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'state.json'
            fn(lambda cursor:page(),path,scope='reader')
            state=json.loads(path.read_text());mutation(state);path.write_text(json.dumps(state))
            calls=[]
            expect(c.LegacyBadResponse,lambda:fn(lambda cursor:calls.append(cursor),path,scope='reader'))
            assert calls==[]
    for label,mutation in [
        ('scope',lambda s:s.update(scope='other')),
        ('version',lambda s:s.update(version=2)),
        ('record shape',lambda s:s.update(records=[{}])),
        ('completion cursor',lambda s:s.update(next_cursor='next')),
        ('duplicate saved IDs',lambda s:s.update(records=[ticket(),ticket()])),
    ]:
        yield f"reject corrupt checkpoint {label} before fetching",lambda mutation=mutation:corrupted(mutation)
    def cycle():
        with TemporaryDirectory() as directory:
            path=Path(directory)/'state.json'
            expect(c.LegacyBadResponse,lambda:fn(lambda cursor:page(cursor='next'),path))
    yield "persistent cursor cycle stops",cycle
    def duplicate():
        with TemporaryDirectory() as directory:
            rows=iter([page(cursor='next'),page([ticket(),ticket('2')])])
            result=fn(lambda cursor:next(rows),Path(directory)/'state.json')
            assert len(result)==2
    yield "persistent exact duplicate is published once",duplicate


def _review_cases(ns):
    from integrations_course.checkpoints import retries as retry
    fn=ns['lookup']
    def bounded():
        clock=FakeClock();send,calls=scripted([{'status':503,'elapsed':.4}]*6,clock)
        expect(retry.RetryExhausted,lambda:fn(send,clock=clock))
        assert len(calls)==3 and abs(clock()-1.2)<1e-8
    yield "repair removes nested attempts and fresh budgets",bounded
    def recovery():
        clock=FakeClock();send,calls=scripted([{'status':503},{'status':200}],clock)
        assert fn(send,clock=clock).status_code==200 and len(calls)==2
    yield "one-owner repair retains safe recovery",recovery
    def budget():
        clock=FakeClock();send,calls=scripted([{'status':503,'elapsed':.8}]*4,clock)
        expect(retry.BudgetExceeded,lambda:fn(send,clock=clock))
        assert len(calls)==2
    yield "late in-flight failure does not trigger a fresh outer budget",budget


CASES={'01':_classification,'02':_client_cases,'03':_retry_cases,'04':_hint_cases,
       '05':_page_cases,'06':_write_cases,'07':_capstone_cases,'08':_resume_cases,'09':_review_cases}


def check(lesson, namespace, *, strict=False, verbose=True):
    if lesson not in CASES:
        raise ValueError(f'Unknown lesson: {lesson}')
    results=[]
    for description,run in CASES[lesson](namespace):
        try:
            run()
        except Exception as error:
            results.append({'check':description,'passed':False,'observed':f'{type(error).__name__}: {error}'})
        else:
            results.append({'check':description,'passed':True,'observed':'Matches the stated contract'})
    failed=[row for row in results if not row['passed']]
    report={'lesson':lesson,'complete':not failed,'passed':len(results)-len(failed),'total':len(results),'results':results}
    if verbose:
        print(f"{'PASS' if report['complete'] else 'INCOMPLETE'}: {report['passed']}/{report['total']} checks")
        for row in failed:
            print(f"FAIL: {row['check']}\n  {row['observed']}")
    if strict and failed:
        raise AssertionError(f"Notebook {lesson} incomplete: " + '; '.join(f"{r['check']}: {r['observed']}" for r in failed))
    return report


def check_extended(capstone, checkpoint):
    """Combine explicitly selected candidate namespaces, without a solution fallback."""
    check('07',capstone,strict=True,verbose=False)
    check('08',checkpoint,strict=True,verbose=False)
    cls=capstone['IntegrationClient'];collector=checkpoint['collect_pages'];adapter=checkpoint['collect_resumed']
    clock=FakeClock()
    target=TicketService({'GET /tickets':[{}, {'status':401}]})
    with TemporaryDirectory() as directory:
        path=Path(directory)/'state.json'
        with cls('https://tickets.test','course-read-token',clock=clock,transport=target.transport(clock)) as client:
            expect(c.LegacyAuthentication,lambda:adapter(client,collector,path,scope='reader'))
            saved=json.loads(path.read_text())
            assert len(saved['records'])==2 and saved['complete'] is False
            result=adapter(client,collector,path,scope='reader',page_size=1)
            assert [row['id'] for row in result]==['1','2','3','4','5']
            before=target.calls
            assert adapter(client,collector,path,scope='reader')==result and target.calls==before
    print('PASS: extended capstone interruption, changed-page-size resume, and completed-state reuse')
