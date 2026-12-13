"""Generates the PBIR report (SaudiRealEstate.Report) on top of the "Blueprint" page artwork."""
import os, json, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import *
from pbir_helpers import *

ROOT = os.path.join(os.path.dirname(__file__), "..")
RP = os.path.join(ROOT, "SaudiRealEstate.Report")
ASSETS = os.path.join(os.path.dirname(__file__), "assets")
THEME = "Blueprint_Theme.json"
MAP = "map_regions.png"
FONT = "Segoe UI"

def sc(h): return {"solid": {"color": h}}

def theme():
    return {
        "name": "Blueprint_Theme", "dataColors": DATA_COLORS,
        "foreground": C["text"], "foregroundNeutralSecondary": C["muted"], "foregroundNeutralTertiary": C["muted"],
        "background": C["bg2"], "backgroundLight": "#123459", "backgroundNeutral": C["line"],
        "tableAccent": C["amber"], "good": C["mint"], "neutral": C["amber"], "bad": C["coral"],
        "maximum": C["amber"], "center": C["cyan"], "minimum": C["bg2"],
        "textClasses": {"title": {"fontFace": FONT, "fontSize": 11, "color": C["text"]},
                        "label": {"fontFace": FONT, "fontSize": 9, "color": C["soft"]},
                        "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 18, "color": C["text"]}},
        "visualStyles": {
            "*": {"*": {
                "background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}], "title": [{"show": False}],
                "categoryAxis": [{"gridlineShow": False, "labelColor": sc(C["soft"]), "fontSize": 8, "showAxisTitle": False}],
                "valueAxis": [{"gridlineColor": sc(C["grid"]), "gridlineStyle": "dotted", "labelColor": sc(C["muted"]), "fontSize": 8,
                               "showAxisTitle": False, "secShowAxisTitle": False, "secLabelColor": sc(C["amber"])}],
                "legend": [{"position": "TopRight", "labelColor": sc(C["soft"]), "fontSize": 8}],
                "labels": [{"color": sc(C["soft"]), "fontSize": 8}]}},
            "slicer": {"*": {
                "header": [{"show": False}],
                "items": [{"fontColor": sc(C["text"]), "background": sc(C["bg2"]), "outline": "None", "textSize": 9}],
                "numericInputStyle": [{"fontColor": sc(C["text"]), "background": sc(C["bg"]), "textSize": 9}],
                "slider": [{"color": sc(C["amber"]), "show": True}]}},
            "tableEx": {"*": {
                "columnHeaders": [{"fontColor": sc(C["amber"]), "backColor": sc(C["bg"]), "fontSize": 9, "outline": "BottomOnly"}],
                "values": [{"fontColorPrimary": sc(C["text"]), "backColorPrimary": sc(C["bg2"]), "fontColorSecondary": sc(C["text"]),
                            "backColorSecondary": sc("#102F52"), "fontSize": 9}],
                "grid": [{"gridHorizontal": True, "gridHorizontalColor": sc(C["grid"]), "gridVertical": False,
                          "outlineColor": sc(C["amber"]), "rowPadding": 4}]}},
            "card": {"*": {"labels": [{"color": sc(C["text"]), "fontSize": 18}], "categoryLabels": [{"show": False}]}},
            "page": {"*": {"outspace": [{"color": sc(C["bg"])}]}},
        }}

def image_ref(name):
    return {"image": {"name": s(name), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": name}}},
                      "scaling": s("Fit")}}

def dp_colors(spec, ys):
    out = []
    if spec.get("fill"): out.append({"properties": {"fill": color(spec["fill"])}})
    for k, hx in (spec.get("colors") or {}).items():
        out.append({"properties": {"fill": color(hx)}, "selector": {"metadata": f"{M}.{k}"}})
    return out

def inner(box):
    x, y, w, h = box
    return (x + 8, y + FIG_HEAD + 4, w - 16, h - FIG_HEAD - 10)

def chart_visual(spec, box):
    t = spec["type"]
    if t == "tableEx":
        vals = [(col(*c), lbl) for c, lbl in spec["cols"]] + [(mea(m), lbl) for m, lbl in spec["values"]]
        return t, inner(box), {"Values": P(*vals)}, None, sort_of(spec)
    if t == "scatterChart":
        lon0, lon1, lat0, lat1, iw, ih = map_extent(box)
        x, y, w, h = box
        q = {"Category": P(col(*RG)), "X": P(mea("Map Longitude")), "Y": P(mea("Map Latitude")),
             "Size": P(mea("Years of Income (Latest Full Year)"))}
        objs = {"categoryAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), "start": d(lon0), "end": d(lon1)}}],
                "valueAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), "start": d(lat0), "end": d(lat1)}}],
                "plotArea": [{"properties": {"transparency": d(0), "image": image_ref(MAP)}}],
                "categoryLabels": [{"properties": {"show": b(True), "fontSize": d(8), "color": color(C["text"])}}],
                "bubbles": [{"properties": {"bubbleSize": d(-20)}}],
                "dataPoint": [{"properties": {"fill": color(C["amber"])}}],
                "legend": [{"properties": {"show": b(False)}}]}
        return t, (x + 8, y + FIG_HEAD, iw, ih), q, objs, None
    objs = {}
    if t == "lineClusteredColumnComboChart":
        ys = spec["cols"] + spec["lines"]
        q = {"Category": P(col(*spec["cat"])), "Y": P(*[mea(m) for m in spec["cols"]]), "Y2": P(*[mea(m) for m in spec["lines"]])}
        spec = dict(spec, colors={spec["cols"][0]: DEALS, spec["lines"][0]: PRICE})
        objs["lineStyles"] = [{"properties": {"strokeWidth": d(3), "showMarker": b(True)}}]
        objs["valueAxis"] = [{"properties": {"secShow": b(True), "secLabelColor": color(C["amber"]), "labelColor": color(C["cyan"])}}]
        objs["legend"] = [{"properties": {"show": b(True), "position": s("Top")}}]
    else:
        ys = spec["ys"]
        q = {"Category": P(col(*spec["cat"])), "Y": P(*[mea(m) for m in ys])}
        objs["labels"] = [{"properties": {"show": b(t != "clusteredColumnChart" or len(ys) == 1), "fontSize": d(8), "color": color(C["soft"])}}]
        if len(ys) > 1: objs["legend"] = [{"properties": {"show": b(True), "position": s("Top")}}]
    dp = dp_colors(spec, ys)
    if dp: objs["dataPoint"] = dp
    return t, inner(box), q, objs, sort_of(spec)

def page_filter(pname, f):
    t, c, v = f
    return {"filters": [{"name": hid(pname, "filter", c), "field": col(t, c), "type": "Categorical",
        "filter": {"Version": 2, "From": [{"Name": "r", "Entity": t, "Type": 0}],
                   "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": c}}],
                                                   "Values": [[{"Literal": {"Value": "'" + v + "'"}}]]}}}]},
        "howCreated": "User"}]}

def visual_filter(vname, specs):
    out = []
    for t, c, vals, neg in specs:
        cond = {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "v"}}, "Property": c}}],
                       "Values": [[{"Literal": {"Value": v}}] for v in vals]}}
        if neg: cond = {"Not": {"Expression": cond}}
        out.append({"name": hid(vname, "vf", c), "field": col(t, c), "type": "Categorical",
                    "filter": {"Version": 2, "From": [{"Name": "v", "Entity": t, "Type": 0}], "Where": [{"Condition": cond}]}})
    return {"filters": out}

def build():
    bg_dir = os.path.join(RP, "StaticResources", "RegisteredResources")
    keep = {f: open(os.path.join(bg_dir, f), "rb").read() for f in os.listdir(bg_dir) if f.startswith(("bg_", "map_"))} if os.path.isdir(bg_dir) else {}
    if MAP not in keep: sys.exit("Run render_backgrounds.py first")
    shutil.rmtree(RP); os.makedirs(bg_dir)
    for f, data in keep.items(): open(os.path.join(bg_dir, f), "wb").write(data)
    write(f"{RP}/definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
                                    "version": "4.0", "datasetReference": {"byPath": {"path": "../SaudiRealEstate.SemanticModel"}}})
    write(f"{RP}/.platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                              "metadata": {"type": "Report", "displayName": "SaudiRealEstate"},
                              "config": {"version": "2.0", "logicalId": "3b9d6f2e-8a41-4c7d-b5e0-1f2a9c8d7e64"}})
    os.makedirs(f"{RP}/StaticResources/SharedResources/BaseThemes")
    shutil.copy(f"{ASSETS}/CY24SU10.json", f"{RP}/StaticResources/SharedResources/BaseThemes/CY24SU10.json")
    write(f"{bg_dir}/{THEME}", theme())
    write(f"{RP}/definition/version.json", {"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    write(f"{RP}/definition/report.json", {
        "$schema": f"{SCH}/report/1.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.61", "type": "SharedResources"},
                            "customTheme": {"name": THEME, "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
        "layoutOptimization": "None",
        "objects": {"outspacePane": [{"properties": {"expanded": b(False), "visible": b(True)}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": THEME, "path": THEME, "type": "CustomTheme"}] + [{"name": f, "path": f, "type": "Image"} for f in sorted(keep)]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    names = [hid("re-page", i) for i in range(len(PAGES))]
    nvis = 0
    for pi, pg in enumerate(PAGES):
        pname = names[pi]; base = f"{RP}/definition/pages/{pname}"; bg = f"bg_{pi + 1}_{pg['key']}.png"
        page = {"$schema": f"{SCH}/page/1.4.0/schema.json", "name": pname, "displayName": NAV[pi][1].title(),
                "displayOption": "FitToPage", "height": H, "width": W,
                "objects": {"background": [{"properties": {"image": image_ref(bg), "transparency": d(0)}}],
                            "outspace": [{"properties": {"color": color(C["bg"]), "transparency": d(0)}}]}}
        if pg.get("filter"): page["filterConfig"] = page_filter(pname, pg["filter"])
        write(f"{base}/page.json", page)
        items = []
        for i, bx in enumerate(nav_boxes()):
            if i == pi: continue
            items.append(("actionButton", bx, None, {"icon": [{"properties": {"shapeType": s("blank")}}],
                          "fill": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}]}, None,
                          {"visualLink": [{"properties": {"show": b(True), "type": s("PageNavigation"), "navigationSection": s(names[i]),
                                                          "tooltip": s("Go to " + NAV[i][1].title())}}]}, None, True))
        for (x, y, w, h), (key, t, c_, _w, mode) in slicer_boxes(pg["slicers"]):
            objs = {"data": [{"properties": {"mode": s(mode)}}], "header": [{"properties": {"show": b(False)}}],
                    "items": [{"properties": {"fontColor": color(C["text"]), "background": color(C["bg2"]), "textSize": d(9)}}]}
            items.append(("slicer", (x + 6, y + 16, w - 12, h - 18), {"Values": P(col(t, c_))}, objs, None, None, "sync_" + key, True))
        for (x, y, w, h), (m, label, *_r) in zip(kpi_boxes(len(pg["kpis"])), pg["kpis"]):
            objs = {"labels": [{"properties": {"fontSize": d(18), "color": color(C["text"]), "fontFamily": s("Segoe UI Semibold"), "labelDisplayUnits": d(1)}}],
                    "categoryLabels": [{"properties": {"show": b(False)}}]}
            items.append(("card", (x + 4, y + 21, w - 8, 37), {"Values": P((mea(m), label.title()))}, objs, None, None, None, True))
        for spec, bx in zip(pg["charts"], split(X0, CH_Y, X1 - X0, CH_H, [ch["w"] for ch in pg["charts"]])):
            t, ib, q, objs, srt = chart_visual(spec, bx)
            items.append((t, ib, q, objs, srt, None, None, False, spec.get("vfilter")))
        for idx, it in enumerate(items):
            vtype, bx, q, objs, srt, vco, sync, hh = it[:8]
            name, obj = container(pname, idx, vtype, bx, q, objs, srt, vco, sync, hh)
            if len(it) > 8 and it[8]: obj["filterConfig"] = visual_filter(name, it[8])
            write(f"{base}/visuals/{name}/visual.json", obj); nvis += 1
    write(f"{RP}/definition/pages/pages.json", {"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json", "pageOrder": names, "activePageName": names[0]})
    print(f"Report written: {len(PAGES)} pages, {nvis} visuals")

if __name__ == "__main__":
    build()
