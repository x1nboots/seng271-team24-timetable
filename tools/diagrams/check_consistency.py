#!/usr/bin/env python3
"""
Compares a class diagram model (make_diagrams.class_model(version)) with the Java code in
src/. Prints one line per class and exits with 1 if anything differs. The default version is
the latest diagram (3 = SDD Final, with the GUI classes); `2` checks the SDD v2 diagram, which
only matches the code of Code v1.
Run from the repository root:  python3 tools/diagrams/check_consistency.py [version]
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_diagrams import class_model

FIELD = re.compile(r'\b(private|public|protected)\s+(?:static\s+)?(?:final\s+)?([\w<>\[\], ]+?)\s+(\w+)\s*(?:=[^;]*)?;')
METHOD = re.compile(r'\b(private|public|protected)\s+(?:static\s+)?([\w<>\[\], ]+?)\s+(\w+)\s*\(([^)]*)\)\s*\{', re.S)
ENUM_BODY = re.compile(r'\benum\s+\w+\s*\{(.*?)(?:;|\})', re.S)

def strip_comments(text):
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return re.sub(r'//[^\n]*', '', text)

def parse_java(path):
    """Returns (fields, methods, enum constants) declared in one Java file."""
    text = strip_comments(open(path).read())
    fields, methods, consts = {}, {}, []
    for m in METHOD.finditer(text):
        vis, ret, name, params = m.groups()
        params = " ".join(params.split())
        nparams = 0 if not params.strip() else len(params.split(","))
        methods[name] = (vis, " ".join(ret.split()), nparams)
    for f in FIELD.finditer(text):
        vis, typ, name = f.groups()
        if name not in methods:
            fields[name] = (vis, " ".join(typ.split()))
    e = ENUM_BODY.search(text)
    if e:
        body = re.sub(r'\([^)]*\)', '', e.group(1))
        consts = [c.strip() for c in body.split(",") if c.strip()]
    return fields, methods, consts

def parse_diagram_entry(text):
    text = re.sub(r'\s*\{.*\}\s*$', '', text)          # strip {HC-01} notes
    text = text.split("=")[0].strip()                  # strip default values
    vis = {"+": "public", "-": "private", "#": "protected"}.get(text[0], None)
    body = text[1:].strip() if vis else text
    if "(" in body:
        name = body.split("(")[0].strip()
        params = body[body.index("(") + 1:body.rindex(")")]
        ret = body[body.rindex(")") + 1:].strip().lstrip(":").strip()
        nparams = 0 if not params.strip() else len(params.split(","))
        return ("method", vis, name, ret, nparams)
    if ":" in body:
        name, typ = [x.strip() for x in body.split(":", 1)]
        return ("field", vis, name, typ, None)
    return ("const", None, body.strip(), None, None)

def main():
    version = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    rows, classes, edges = class_model(version)
    print(f"Checking class diagram v{version} against src/")
    problems = 0
    for name, (stereo, attrs, methods) in classes.items():
        path = f"src/{name}.java"
        if not os.path.exists(path):
            print(f"MISSING  {name}: {path} does not exist"); problems += 1; continue
        jf, jm, jc = parse_java(path)
        issues = []
        for entry in attrs + methods:
            kind, vis, ename, etype, nparams = parse_diagram_entry(entry)
            if kind == "field":
                if ename not in jf: issues.append(f"field {ename} not in code")
                elif jf[ename][0] != vis: issues.append(f"field {ename}: visibility {vis} vs {jf[ename][0]}")
                elif jf[ename][1] != etype: issues.append(f"field {ename}: type {etype} vs {jf[ename][1]}")
            elif kind == "method":
                if ename not in jm: issues.append(f"method {ename} not in code")
                else:
                    jv, jr, jn = jm[ename]
                    if jv != vis: issues.append(f"method {ename}: visibility {vis} vs {jv}")
                    if jr != etype: issues.append(f"method {ename}: return {etype} vs {jr}")
                    if jn != nparams: issues.append(f"method {ename}: {nparams} params in diagram vs {jn} in code")
            else:
                if ename not in jc: issues.append(f"enum constant {ename} not in code")
        # code elements not shown in the diagram (public methods only; getters/setters/toString may be omitted)
        shown = {parse_diagram_entry(e)[2] for e in attrs + methods}
        hidden_fields = [f for f in jf if f not in shown]
        hidden_methods = [m for m, (v, r, n) in jm.items() if m not in shown and v == "public"
                          and not m.startswith(("get", "set", "is", "add", "toString"))]
        if issues:
            problems += 1
            print(f"DIFF     {name}: " + "; ".join(issues))
        else:
            extra = ""
            if hidden_fields: extra += f"  [fields in code only: {', '.join(hidden_fields)}]"
            if hidden_methods: extra += f"  [public methods in code only: {', '.join(hidden_methods)}]"
            print(f"OK       {name}: {len(attrs)} attributes, {len(methods)} methods match{extra}")
    java_files = {f[:-5] for f in os.listdir("src") if f.endswith(".java")}
    for extra in sorted(java_files - set(classes)):
        print(f"MISSING  {extra}.java exists in src/ but is not in the diagram"); problems += 1
    print("RESULT:", "CONSISTENT" if problems == 0 else f"{problems} class(es) differ")
    sys.exit(0 if problems == 0 else 1)

if __name__ == "__main__":
    main()
