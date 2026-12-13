"""Generates the TMDL semantic model (SaudiRealEstate.SemanticModel)."""
import os, uuid, json, textwrap, shutil

ROOT = os.path.join(os.path.dirname(__file__), "..")
SM = os.path.join(ROOT, "SaudiRealEstate.SemanticModel")
DEF = os.path.join(SM, "definition")
NS = uuid.UUID("7d41c2a8-5e9f-4b36-a1c0-93e8f6d2b417")
tag = lambda s: str(uuid.uuid5(NS, s))
T = "\t"

def ind(text, n):
    return "\n".join((T * n + l) if l.strip() else "" for l in textwrap.dedent(text).strip("\n").split("\n"))

# ---------- column specs: (name, mtype, tmdl_type, extra dict) ----------
MT = {"text": ("type text", "string"), "int": ("Int64.Type", "int64"), "num": ("type number", "double"),
      "date": ("type date", "dateTime"), "bool": ("type logical", "boolean")}

def csv_partition(name, spec):
    types = ",\n".join(f'    {{"{c}", {MT[t][0]}}}' for c, t, x in spec["cols"] if not x.get("added"))
    steps = [f'Source = Csv.Document(File.Contents(Text.TrimEnd(DataFolder, "\\") & "\\{spec["file"]}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv])',
             'Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true])']
    prev = "Promoted"
    if spec.get("nulls"):
        cols = ", ".join(f'"{c}"' for c in spec["nulls"])
        steps.append(f'// empty strings -> null so optional dates/numbers convert cleanly\n'
                     f'BlankToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, {{{cols}}})')
        prev = "BlankToNull"
    steps.append(f'// "en-US" culture so ISO dates and decimals parse the same on any regional setting (e.g. ar-SA)\n'
                 f'Typed = Table.TransformColumnTypes(\n  {prev},\n  {{\n{types}\n  }},\n  "en-US"\n)')
    body = ",\n".join(steps)
    if spec.get("extra_steps"):
        body += ",\n" + textwrap.dedent(spec["extra_steps"]).strip("\n")
    last = spec.get("last", "Typed")
    m = "let\n" + textwrap.indent(body, "    ") + f"\nin\n    {last}"
    return m

def q(n):  # quote TMDL / DAX object names when needed
    return f"'{n}'" if any(ch in n for ch in " .-=:'") or n in ("Date",) else n

def col_tmdl(tbl, c, t, x):
    out = [f"{T}column {q(c)}", f"{T*2}dataType: {MT[t][1]}"]
    if x.get("hidden"): out.append(f"{T*2}isHidden")
    if x.get("key"): out.append(f"{T*2}isKey")
    if t == "date": out.append(f"{T*2}formatString: {x.get('fmt', 'yyyy-mm-dd')}")
    elif x.get("fmt"): out.append(f"{T*2}formatString: {x['fmt']}")
    elif t == "int": out.append(f"{T*2}formatString: 0")
    if x.get("cat"): out.append(f"{T*2}dataCategory: {x['cat']}")
    out.append(f"{T*2}lineageTag: {tag(tbl + '.' + c)}")
    out.append(f"{T*2}summarizeBy: {'sum' if x.get('sum') else 'none'}")
    out.append(f"{T*2}sourceColumn: {c}")
    if x.get("sortBy"): out.append(f"{T*2}sortByColumn: {q(x['sortBy'])}")
    out.append("")
    out.append(f"{T*2}annotation SummarizationSetBy = Automatic")
    if t == "date":
        out += ["", f"{T*2}annotation UnderlyingDateTimeDataType = Date"]
    return "\n".join(out)

def table_tmdl(name, cols, m, desc, extra_header=""):
    lines = [f"/// {desc}", f"table {q(name)}", f"{T}lineageTag: {tag(name)}"]
    if extra_header: lines.append(extra_header)
    lines.append("")
    for c, t, x in cols:
        lines += [col_tmdl(name, c, t, x), ""]
    lines += [f"{T}partition {q(name)} = m", f"{T*2}mode: import", f"{T*2}source =", ind(m, 4), "",
              f"{T}annotation PBI_ResultType = Table", ""]
    return "\n".join(lines)

def measures_tmdl():
    lines = ["/// Central home for all DAX measures, grouped in display folders.", "table _Measures",
             f"{T}lineageTag: {tag('_Measures')}", ""]
    for folder, name, fmt, desc, dax in MEASURES:
        dax = dax.strip("\n")
        lines.append(f"{T}/// {desc}")
        if "\n" in dax:
            lines.append(f"{T}measure {q(name)} =")
            lines.append(ind(dax, 3))
        else:
            lines.append(f"{T}measure {q(name)} = {dax}")
        lines += ([f"{T*2}formatString: {fmt}"] if fmt else []) + [f"{T*2}displayFolder: {folder}",
                  f"{T*2}lineageTag: {tag('m.' + name)}", ""]
    lines += [f"{T}column Placeholder", f"{T*2}dataType: string", f"{T*2}isHidden",
              f"{T*2}lineageTag: {tag('_Measures.Placeholder')}", f"{T*2}summarizeBy: none",
              f"{T*2}sourceColumn: Placeholder", "", f"{T*2}annotation SummarizationSetBy = Automatic", "",
              f"{T}partition _Measures = m", f"{T*2}mode: import", f"{T*2}source =",
              ind('let\n    Source = #table(type table [Placeholder = text], {})\nin\n    Source', 4), "",
              f"{T}annotation PBI_ResultType = Table", ""]
    return "\n".join(lines)

