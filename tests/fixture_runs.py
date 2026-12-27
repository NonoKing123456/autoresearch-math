"""Minimal synthetic lineage for tests focused on downstream gates."""
def bind(ar, p, *gates):
    records = p.setdefault("last_runs", {})
    for gate in gates:
        for role in ar.lineage.required_roles(ar, p, gate):
            report = ar.rundir(p["id"]) / ar.ROLES[role]["out"]
            if not report.is_file():
                report.write_text("{}")
            records[role] = dict(run_id=role, model=role, inputs=ar.lineage.inputs(ar, p, role),
                                 report_digest=ar.lineage.digest(report))
            if role == "prove":
                records[role]["proof"] = ar.lineage.proof(ar, p)
            if role == "verify":
                records[role]["verification"] = ar.lineage.verification(ar, p)
