"""Small helpers that write PBIR JSON."""
import os, json, hashlib
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
M = "_Measures"

def hid(*p): return hashlib.md5("|".join(map(str, p)).encode()).hexdigest()[:20]
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def s(v): return lit("'" + v.replace("'", "''") + "'")
def b(v): return lit("true" if v else "false")
def d(v): return lit(f"{v}D")
def color(h): return {"solid": {"color": lit("'" + h + "'")}}
def col(t, c): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
def mea(m): return {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": m}}
def proj(f, name=None):
    k = "Column" if "Column" in f else "Measure"
    x = {"field": f, "queryRef": f"{f[k]['Expression']['SourceRef']['Entity']}.{f[k]['Property']}"}
    if name: x["displayName"] = name
    return x
def P(*items): return {"projections": [proj(*i) if isinstance(i, tuple) else proj(i) for i in items]}

CLEAN = {"background": [{"properties": {"show": b(False)}}], "border": [{"properties": {"show": b(False)}}],
         "dropShadow": [{"properties": {"show": b(False)}}], "title": [{"properties": {"show": b(False)}}]}

def container(page, idx, vtype, box, query=None, objects=None, sort=None, vco=None, sync=None, hidden_header=False):
    x, y, w, h = (round(v, 2) for v in box)
    name = hid(page, idx, vtype)
    v = {"visualType": vtype}
    if query is not None:
        v["query"] = {"queryState": query}
        if sort:
            v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
    if objects: v["objects"] = objects
    vc = dict(CLEAN); vc.update(vco or {})
    if hidden_header: vc["visualHeader"] = [{"properties": {"show": b(False)}}]
    v["visualContainerObjects"] = vc
    if sync: v["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
    v["drillFilterOtherVisuals"] = True
    return name, {"$schema": f"{SCH}/visualContainer/2.0.0/schema.json", "name": name,
                  "position": {"x": x, "y": y, "z": idx * 1000, "height": h, "width": w, "tabOrder": idx * 1000},
                  "visual": v}

def sort_of(spec):
    srt = spec.get("sort")
    if not srt: return None
    if srt[0] == "col": return (col(srt[1], srt[2]), srt[3])
    return (mea(srt[1]), srt[2])


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
