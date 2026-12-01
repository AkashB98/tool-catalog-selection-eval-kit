"""Minimal schema lint: missing description, missing params, ambiguous name pairs."""
def lint_tool(tool):
    issues=[]
    desc=(tool.get("description") or "").strip()
    if not desc: issues.append("missing_description")
    elif len(desc.split())<3: issues.append("vague_description")
    if not tool.get("params"): issues.append("missing_params")
    return issues
def ambiguous_pairs(catalog):
    pairs=[]
    names=[t["name"] for t in catalog]
    def toks(n): return n.split("_")
    for i,a in enumerate(names):
        for b in names[i+1:]:
            ta,tb=toks(a),toks(b)
            if len(ta)==len(tb) and ta[:-1]==tb[:-1] and ta[-1].isdigit() and tb[-1].isdigit():
                continue  # numbered filler siblings, not a naming collision
            sa,sb=set(ta),set(tb)
            if sa <= sb or sb <= sa or ta[:2]==tb[:2]:
                pairs.append((a,b))
    return pairs
def lint_catalog(catalog):
    per_tool={t["name"]: lint_tool(t) for t in catalog}
    pairs=ambiguous_pairs(catalog)
    ambiguous=set()
    for a,b in pairs: ambiguous.add(a); ambiguous.add(b)
    total_issues=sum(len(v) for v in per_tool.values())+len(pairs)
    n=len(catalog) or 1
    score=max(0.0, 1.0 - total_issues/(2*n))
    return {"per_tool": per_tool, "ambiguous_pairs": pairs, "ambiguous_tools": sorted(ambiguous), "lint_score": round(score,4), "total_issues": total_issues}
