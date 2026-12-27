"""Optional G0 lookahead producer for an existing continuous session.

No model calls or queue claims. Worker runner offers go to the same CLI as
autopilot. Admission uses autoscout's locked checks. No research-stage dispatch.
"""
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import argparse
import json
import os
import sqlite3
import subprocess
import sys
import time

import session_cycle as cycle


def note(event, **fields):
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), event=event, **fields),
                     ensure_ascii=False), flush=True)


def scopes(year):
    return [f"{year-i-2} through {year-i}" for i in range(0, 18, 3)] + [f"before {year-17}"]


def headroom(cap, wip_free, offered, occupied, prefetched):
    # Each persisted round can consume one future WIP vacancy and one live seat.
    return max(0, min(20, cap) - max(offered, occupied)) if wip_free > prefetched else 0


def reconcile(ar, autoscout, blocked, active, dry=False):
    """Only an unchanged, validated G3 policy-only cooldown may leave WIP."""
    policy = ar.policy_review
    if not policy.enabled(ar):
        return []
    seen = ar.load_reg()
    queue, cooling = [], []
    today = policy.today().isoformat()
    for p in seen["projects"]:
        pid = p["id"]
        if p.get("parked_by_user") or any(prefix+pid in blocked|active for prefix in
                ("", "director-", "_dir_", "_review_", "coldaudit-")):
            continue
        path = ar.rundir(pid)/policy.RECEIPT
        if cycle.busy(path.parent/".policy.lock"):
            continue
        wait = p.get("policy_wait")
        if wait:
            if (p["stage"] == "PARKED_POLICY" and wait.get("from") == "GATE3_CALIBRATE"
                    and wait.get("kind") == "daily_policy" and
                    (today > wait["day"] or ar.lineage.digest(path) != wait["receipt"]
                     or not policy._read(ar, dict(p,stage="GATE3_CALIBRATE")))):
                queue.append((p,wait))
            continue
        if p["stage"] != "GATE3_CALIBRATE":
            continue
        report = policy._read(ar,p)
        if (report and report["decision"] == policy.PENDING and report["accessed"] == today
                and ar.suggest(p).startswith("AI policy PENDING: see ")
                and policy.plan(ar,p,preview=True,retry=True)):
            cooling.append((p,dict(kind="daily_policy",day=today,receipt=ar.lineage.digest(path),
                                    since=ar.now(), **{"from":p["stage"]})))
    if not queue and not cooling:
        return []
    changes = []
    with ar.reg_lock():
        reg = ar.load_reg()
        entries = {p["id"]:p for p in reg["projects"]}
        for old,wait in cooling + sorted(queue,key=lambda pair:pair[1]["since"]):
            pid=old["id"]
            p=entries.get(pid)
            if p != old or cycle.busy(ar.rundir(pid)/".policy.lock"):
                continue
            if p["stage"] == "GATE3_CALIBRATE":
                if (ar.lineage.digest(ar.rundir(pid)/policy.RECEIPT) != wait["receipt"]
                        or policy.today().isoformat() != today):
                    continue
                p.update(stage="PARKED_POLICY",policy_wait=wait)
                event="policy_wait"
            elif autoscout.need_slots(reg):
                p["stage"]=p.pop("policy_wait")["from"]
                event="policy_resumed"
            else:
                continue
            changes.append((event,pid,wait))
        if changes and not dry and not (ar.ROOT/"session/paused").exists():
            ar.save_reg(reg)
            for event,pid,wait in changes:
                ar.log(event,pid,wait=wait)
                note(event,project=pid)
    return changes


def eligible(root):
    q=root/"session"
    a=root/"autoresearch"
    return (all((q/k).is_file() for k in ("cli.enabled","rolling_refill.enabled"))
            and not any((q/k).exists() for k in ("paused","cli.pause","cli.blocked"))
            and not (a/"autopilot_reload").exists()
            and all(cycle.busy(k) for k in (q/"cycle.lock",q/"cli.lock",a/"autopilot.lock"))
            and not cycle.busy(a/"continuations.lock") and not cycle.mismatches(a))


def tickets(root):
    with closing(sqlite3.connect((root/"session/jobs.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        return [r[0] for r in db.execute(
            "SELECT project FROM jobs WHERE stage IN ('pending','claimed','submitted')")]


class Feed:
    def __init__(self, root, jobs, ar, autoscout, pilot, budget):
        self.root,self.jobs,self.ar,self.scout,self.pilot,self.budget=root,jobs,ar,autoscout,pilot,budget
        self.path=root/"session/rolling_refill.json"
        self.state=cycle.read(self.path,dict(rounds={},seen={}))
        self.children={}
        self.last_policy=0

    def save(self):
        self.pilot.jsave(self.path,self.state)

    def reap(self):
        for name,proc in list(self.children.items()):
            if proc.poll() is not None:
                del self.children[name]
                note("worker_exit",round=name,code=proc.returncode)

    def launch(self, entry, mode, cmd):
        rd=Path(entry["dir"])
        if not eligible(self.root):
            return
        entry["mode"]=mode
        entry["started"]=time.time()
        self.save()
        with (rd/(mode+".log")).open("ab") as log:
            self.children[rd.name]=subprocess.Popen(cmd,cwd=self.root,env=cycle.backend(self.root),
                stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        note("offer",round=rd.name,mode=mode,bucket=entry["key"],period=entry["period"],level=entry["target"])

    def tick(self):
        self.reap()
        if not eligible(self.root):
            return
        ar,sc,pilot=self.ar,self.scout,self.pilot
        state=cycle.read(ar.AR/"autopilot_state.json",{})
        base=state.get("_refill",{})
        holds=cycle.read(ar.AR/"autopilot_hold.json",{})
        live=tickets(self.root)
        external=pilot.external_busy(ar.AR,set())
        if time.monotonic()-self.last_policy>30:
            reconcile(ar,sc,pilot.exclusions(set())|set(holds),set(live)|set(external))
            self.last_policy=time.monotonic()
        reg=ar.load_reg()
        free=sc.need_slots(reg)
        cap=min(self.jobs,int(reg["max_jobs"]),int(state.get("_job_limit",0)),20)
        rounds=self.state["rounds"]
        buckets=dict(sc.pick_buckets(reg,[]))
        if ("_refill" in holds or "_triage" in holds or not free
                or pilot.free_commit_gb()<2 or not buckets):
            return
        # Respect the original refill request, holds and cooldown. Do not
        # start a second search for a failed, suspended or exhausted source.
        used=max(len(external),sum(state.get("_tracks",{}).get("occupied",{}).values()))
        room=max(0,cap-max(used,len(live)))
        for name,e in list(rounds.items()):
            if name in self.children or any(k.lower().endswith(name.lower()) for k in live+external):
                continue
            rd=Path(e["dir"])
            if rd.parent != ar.RUNS/"_refill" or rd.name!=name or rd.is_symlink():
                raise ValueError("invalid refill directory")
            if e["mode"]=="scout":
                report=sc.valid_scout_reports(rd).get(e["key"])
                if report and report["candidates"] and e["key"] in buckets:
                    if not room:
                        continue
                    text=sc.triage_task(reg,rd,1)
                    (rd/"triage_task.md").write_text(text,encoding="utf-8")
                    self.launch(e,"triage",sc.triage_cmd(rd))
                    room-=1
                    continue
            elif e["mode"]=="triage" and sc.read_triage(rd):
                if not eligible(self.root):
                    return
                with ar.reg_lock():
                    fresh=ar.load_reg()
                    if not sc.need_slots(fresh):
                        return
                    made=sc.create_projects(rd,1,lambda m:note("admission_check",detail=m))
                note("admission",round=name,projects=made)
                if made:
                    room=max(0,room-1)
                    reg=ar.load_reg()
                    free=sc.need_slots(reg)
            note("round_closed",round=name,stage=e["mode"])
            del rounds[name]
            self.save()
        if (base.get("phase") not in ("scouting","triage") or base.get("source_period")
                or time.time()<base.get("cooldown_until",0)):
            return
        # Headroom is measured again on every tick. The CLI also enforces
        # the hard limit atomically with manual and dedicated seats.
        room=min(room,headroom(cap,free,len(live),used,len(rounds)),free-len(rounds))
        if room<=0:
            return
        levels=state.get("_tracks",{}).get("projects",{})
        counts=Counter(levels.get(p["id"],"L3") for p in reg["projects"] if ar.in_wip(p))
        counts.update(e["target"] for e in rounds.values())
        counts.update(base.get("targets",{}).values())
        for period in scopes(datetime.now(timezone.utc).year):
            for key,label in buckets.items():
                if room<=0 or not eligible(self.root):
                    return
                uid=key+"/"+period
                if ("_scout_"+key in holds or self.state["seen"].get(uid,0)>time.time()-86400
                        or any(e["key"]==key and e["period"]==period for e in rounds.values())):
                    continue
                target=self.budget.choose(max(cap,counts.total()+1),counts,("L3","L4","L5"))
                counts[target]+=1
                rd=sc.new_round_dir()
                task=sc.scout_task(reg,(key,label))
                task+= (f"\nOnly questions first explicitly published {period} inclusive (for 'before', "
                        f"exclude the named year). Check later literature without date restrictions. "
                        f"Prioritize {target} full results. Never inflate levels. Return at most one "
                        "strong, distinct candidate. Empty results welcome.\n")
                (rd/f"task_{key}.md").write_text(task,encoding="utf-8")
                (rd/"source_period.txt").write_text(period,encoding="utf-8")
                entry=dict(dir=str(rd),key=key,period=period,target=target,mode="scout")
                rounds[rd.name]=entry
                self.state["seen"][uid]=time.time()
                self.launch(entry,"scout",sc.scout_cmd(rd,(key,label)))
                room-=1


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--engine",type=Path,required=True)
    parser.add_argument("--jobs",type=int,choices=range(1,21),required=True)
    args=parser.parse_args()
    root=args.engine.resolve(strict=True)
    sys.path.insert(0,str(root/"autoresearch"))
    import ar, autoscout, autopilot, track_budget
    from autopilot_process import instance_lock
    if ar.ROOT!=root:
        raise RuntimeError("wrong engine")
    q=root/"session"
    with instance_lock(q/"rolling_refill.lock") as held:
        if not held:
            return
        feed=Feed(root,args.jobs,ar,autoscout,autopilot,track_budget)
        note("attached",pid=os.getpid())
        while cycle.busy(q/"cycle.lock") and (q/"rolling_refill.enabled").exists():
            try:
                feed.tick()
            except (ValueError,KeyError,TypeError,OSError,RuntimeError,sqlite3.Error) as exc:
                note("refill_error",error=str(exc)[:240])
                time.sleep(15)
            time.sleep(3)


if __name__=="__main__":
    main()
