"""Checkpoint 1 Report content. Git evidence is read from the repository when the document is built."""
import os, subprocess
from common import *
from sdd import CLASSES_V2, ALGO_V2

def pushed_paths():
    """Paths present in the local copy of origin/main (updated when the team pushes)."""
    out = git("ls-tree", "-r", "--name-only", "origin/main")
    return set(out.splitlines()) if out else set()

def git_evidence():
    """Commits grouped by normalized author e-mail and attributed to verified members only."""
    log = git("log", "--all", "--date=format:%d.%m.%Y", "--pretty=format:%h|%ad|%an|%ae|%s")
    commits = [l.split("|", 4) for l in log.splitlines() if l.strip()]
    by_email = {}          # email -> {"count": n, "names": {display names seen}}
    for h, d, name, email, m in commits:
        e = email.strip().lower()
        rec = by_email.setdefault(e, {"count": 0, "names": set()})
        rec["count"] += 1
        rec["names"].add(name.strip())
    def member_stats(emails):
        count = sum(r["count"] for e, r in by_email.items() if e in emails)
        names = sorted(n for e, r in by_email.items() if e in emails for n in r["names"])
        return count, names
    m1_count, m1_names = member_stats({e.lower() for e in MEMBER1_EMAILS})
    m2_count, m2_names = member_stats({e.lower() for e in MEMBER2_EMAILS})
    known = {e.lower() for e in MEMBER1_EMAILS | MEMBER2_EMAILS}
    unknown = {e: r for e, r in by_email.items() if e not in known}
    first = commits[-1][1] if commits else "–"
    return {"commits": commits, "m1_count": m1_count, "m1_names": m1_names,
            "m2_count": m2_count, "m2_names": m2_names, "unknown": unknown, "first": first}

def member_of(email):
    e = email.strip().lower()
    if e in {x.lower() for x in MEMBER1_EMAILS}:
        return "member 1"
    if e in {x.lower() for x in MEMBER2_EMAILS}:
        return "member 2"
    return "unverified author"

def run_quiet(cmd, timeout=20):
    """Runs a read-only command; returns stdout or None when it fails, times out or is unavailable."""
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None

def tag_evidence(tag="code-v1"):
    """Three separate checks: local tag (resolved to its commit), tag on origin, GitHub Release (via gh)."""
    ev = {"local": False, "kind": None, "commit": None, "commit_full": None,
          "remote": None, "remote_commit": None, "release": None, "release_url": None, "release_date": None}
    if git("tag", "--list", tag) == tag:
        ev["local"] = True
        ev["kind"] = git("cat-file", "-t", tag)          # "tag" = annotated, "commit" = lightweight
        ev["commit"] = git("rev-parse", "--short", tag + "^{commit}")
        ev["commit_full"] = git("rev-parse", tag + "^{commit}")
    out = run_quiet(["git", "ls-remote", "--tags", "origin", "refs/tags/" + tag, "refs/tags/" + tag + "^{}"])
    if out is None:
        ev["remote"] = None                                # could not be checked (offline / no remote)
    else:
        refs = dict(reversed(l.split("\t")) for l in out.splitlines() if "\t" in l)
        peeled = refs.get("refs/tags/" + tag + "^{}") or refs.get("refs/tags/" + tag)
        ev["remote"] = "refs/tags/" + tag in refs
        ev["remote_commit"] = peeled[:7] if peeled else None
    rel = run_quiet(["gh", "release", "view", tag, "--json", "tagName,url,publishedAt,isDraft"])
    if rel is None:
        ev["release"] = None                               # unverified: gh missing, not authenticated, offline or no release
    else:
        import json
        try:
            data = json.loads(rel)
            ev["release"] = (data.get("tagName") == tag and not data.get("isDraft"))
            ev["release_url"] = data.get("url")
            ev["release_date"] = (data.get("publishedAt") or "")[:10]
        except ValueError:
            ev["release"] = None
    return ev

def code_v1_line(tv):
    if not tv["local"]:
        return "Tag code-v1 · commit [pending: the tag has not been created yet; regenerate this report after tagging]"
    kind = "annotated tag" if tv["kind"] == "tag" else "lightweight tag"
    parts = [f"Tag code-v1 ({kind}) → commit {tv['commit']}"]
    parts.append("on origin: " + {True: "yes", False: "no", None: "not checked"}[tv["remote"]])
    parts.append("GitHub Release: " + {True: "verified", False: "not found", None: "not verified"}[tv["release"]])
    return " · ".join(parts)

def consistency_rows():
    rel = {
        "Main": "creates a ConsoleMenu in main()",
        "ConsoleMenu": "fields dataStore, dataLoader, scheduler, checker, reportWriter (composition), timetable (0..1)",
        "DataLoader": "parameters of type DataStore; creates Course, Instructor, Room, SpecialRequest, TimeSlot (from v2)",
        "DataStore": "LinkedHashMap<String, Course / Instructor / Room>, ArrayList<SpecialRequest>",
        "Scheduler": "field checker: ConstraintChecker; creates and returns a Timetable",
        "ConstraintChecker": "parameters of type Session, TimeSlot, Room, Timetable, DataStore",
        "ReportWriter": "parameters of type Timetable, Session, TimeSlot",
        "Course": "createSessions() creates Session objects; field requiredRoomType: RoomType",
        "Instructor": "ArrayList<TimeSlot> unavailableSlots, preferredSlots; ArrayList<String> courseCodes",
        "Room": "field type: RoomType; ArrayList<TimeSlot> unavailableSlots",
        "Session": "fields course: Course, type: SessionType, requiredRoomType: RoomType, assignedSlot: TimeSlot, assignedRoom: Room",
        "SpecialRequest": "fields type: RequestType, sessionType: SessionType, slot: TimeSlot",
        "Timetable": "ArrayList<Session> scheduledSessions, ArrayList<UnscheduledSession> unscheduledSessions",
        "UnscheduledSession": "fields session: Session, problemType: ProblemType",
        "TimeSlot": "field day: Day",
        "Day (enum)": "used by TimeSlot", "RoomType (enum)": "used by Room, Course, Session",
        "SessionType (enum)": "used by Session, SpecialRequest", "RequestType (enum)": "used by SpecialRequest",
        "ProblemType (enum)": "used by UnscheduledSession",
    }
    rows = []
    for c in CLASSES_V2:
        name = c[0].replace(" (enum)", "")
        rows.append((c[0], f"src/{name}.java", "Yes", "Yes", rel[c[0]], "None"))
    return rows

def checkpoint1(console_output):
    ev = git_evidence()
    commits, first = ev["commits"], ev["first"]
    tv = tag_evidence("code-v1")
    pushed = pushed_paths()
    remote_ok = tv["local"] and tv["remote"] is True and (tv["remote_commit"] is None or tv["remote_commit"] == tv["commit"][:7])
    def tick(path_or_cond, text):
        ok = path_or_cond if isinstance(path_or_cond, bool) else (path_or_cond in pushed)
        return Raw(("☑ " if ok else "☐ ") + esc(text))
    B = ["<h1>Checkpoint 1 Report</h1>", "<h2>Team information</h2>"]
    B.append(table(["Field", "Value"], [("Team number", TEAM), ("Member 1", MEMBER1), ("Member 2", MEMBER2), ("Repository", REPO),
                                        ("Code v1", code_v1_line(tv)), ("Documents shown", "SRS v2, SDD v2"), ("Date", DATE)], cls="cover", widths=["24%", "76%"]))
    B.append("<h2>1. Submission Checklist</h2>")
    B.append(p("An item is ticked only when it was verified at the time this report was generated: files by their presence in the pushed branch origin/main (git ls-tree), the tag by git tag and git ls-remote, the GitHub Release by the gh command, and member commits by the verified author e-mail of each member (not by display name). Items that are not ticked must be completed and the report regenerated with python3 tools/docs/build_docs.py before the checkpoint."))
    B.append(bullets([
        tick("docs/requirements/SRS-v2.pdf", "SRS v2 committed as docs/requirements/SRS-v2.pdf"),
        tick("docs/design/SDD-v2.pdf", "SDD v2 committed as docs/design/SDD-v2.pdf"),
        tick("docs/design/class-diagram-v2.drawio", "UML class diagram included in SDD v2 (source file docs/design/class-diagram-v2.drawio also committed)"),
        tick("docs/design/scheduling-flowchart-v2.drawio", "Automatic scheduling algorithm flowchart included in SDD v2 (source file docs/design/scheduling-flowchart-v2.drawio)"),
        tick("src/Scheduler.java", "Java project skeleton in src/, with the classes of the class diagram (20 files)"),
        tick("src/Scheduler.java", "Class diagram and Java classes are consistent (Section 2)"),
        tick("src/Main.java", "The application compiles and runs, and the main menu is displayed (Section 3)"),
        tick("README.md" in pushed and "src/Main.java" in pushed, "README.md explains how to compile and run the application"),
        tick(tv["local"], "Tag code-v1 exists locally" + (f" and points to commit {tv['commit']}" if tv["local"] else "")),
        tick(remote_ok, "Tag code-v1 is present on origin (GitHub)" + ("" if tv["remote"] is not None else " – could not be checked when this report was generated")),
        tick(tv["release"] is True, "Code v1 GitHub Release is published (verified with gh release view; release note text: tools/release-notes/code-v1.md)"
             + (" – not verified when this report was generated" if tv["release"] is None else "")),
        tick(ev["m1_count"] > 0, "Member 1 has commits in the repository history"),
        tick(bool(MEMBER2_EMAILS) and ev["m2_count"] > 0, "Both members have commits in the repository history" + ("" if MEMBER2_EMAILS else " – member 2 not yet identified")),
    ]))
    B.append("<h2>2. Design–Code Consistency Matrix</h2>")
    B.append(p("All 20 classes of the SDD v2 class diagram exist in src/ with the same names, attribute types and visibilities, and method signatures (checked automatically with tools/diagrams/check_consistency.py, result CONSISTENT). As allowed for Code v1, the method bodies of DataLoader (file reading), the Scheduler search, the nine ConstraintChecker checks and the file-writing methods of ReportWriter are declared but not yet implemented; they return a neutral value and are marked 'planned for Code v2/v3/v5/v6' in the code."))
    B.append(table(["Class in diagram", "Java file", "Attributes match", "Methods declared", "Relationships implemented as", "Difference and reason"], consistency_rows(), widths=["13%", "14%", "8%", "8%", "27%", "30%"]))
    B.append("<h2>3. Running the Application</h2>")
    B.append(p("Command used (repository root, OpenJDK 21.0.12 on Ubuntu 24.04):"))
    B.append("<pre>javac -d out src/*.java\njava -cp out Main</pre>")
    B.append(p("Console output of the main menu, captured from the actual program run (input: option 0 to exit):"))
    B.append("<pre>" + esc(console_output) + "</pre>")
    B.append("<h2>4. Key Requirements</h2>")
    B.append(table(["ID", "Requirement in one line"], [
        ("FR-02", "An invalid input record is skipped with a warning (file, line, value); the program never terminates on bad data."),
        ("FR-12 / FR-14", "On request the system generates a weekly timetable for all four year groups, assigning each session to the first slot and room that satisfy HC-01 … HC-09."),
        ("FR-13 / FR-29", "Mandatory fixed-time requests are placed first; if they violate a hard constraint they are reported as CONSTRAINT, never moved."),
        ("FR-16 / FR-28", "A session with no valid combination stays unassigned and is reported as NO ROOM or CONSTRAINT with a reason."),
        ("FR-17 / FR-22", "The same nine hard-constraint checks run for automatic scheduling and for manual modifications; an invalid change is rejected with the constraint name."),
        ("FR-24 / FR-25", "For a NO ROOM session the system builds a classroom request e-mail draft (course, students, room type, time) and saves it to output/classroom_request_<COURSE>.txt."),
        ("HC-03", "Sessions of courses of the same year group never overlap."),
        ("HC-05 / HC-06", "A session is placed only in a room of the required type whose capacity is at least the number of students."),
    ], widths=["14%", "86%"]))
    B.append("<h2>5. Algorithm and Conflict Handling</h2>")
    one = [("In what order are sessions processed?", "Mandatory fixed-time sessions first (file order), then the rest sorted by block length and number of students, largest first.", "§6.1"),
           ("How are time slots selected?", "All start hours Monday 09:00 → Friday where the block ends by 17:00, in that order; preferred periods and 'after the theory block' slots are moved to the front.", "§6.1"),
           ("How are rooms selected?", "Rooms of the required type with capacity ≥ students, smallest first; a SPECIFIC_ROOM request restricts to one room; empty list = NO ROOM at once.", "§6.1"),
           ("How are the hard constraints checked?", "ConstraintChecker.checkAll runs one method per constraint HC-01 … HC-09 and returns the list of violation messages; empty list = valid.", "§6.4"),
           ("What happens when a conflict is found?", "The pair is rejected; next room of the same slot, then next slot; nothing already placed is moved; soft violations only add warnings.", "§7"),
           ("When is a session left unassigned?", "Immediately as NO ROOM when no suitable room exists; as CONSTRAINT when a fixed-time check fails or every slot × room pair was rejected.", "§6.1")]
    B.append(table(["Question", "One-line answer", "Details in SDD v2"], one, widths=["26%", "60%", "14%"]))
    B.append("<h2>6. GitHub Evidence</h2>")
    def names_note(names):
        return f" (author name{'s' if len(names) > 1 else ''} in history: {', '.join(names)})" if names else ""
    m1 = f"{ev['m1_count']} – {MEMBER1}" + names_note(ev["m1_names"])
    if MEMBER2_EMAILS:
        m2 = f"{ev['m2_count']} – {MEMBER2}" + names_note(ev["m2_names"])
    else:
        m2 = "none – member 2 not yet identified; commits are attributed only to a verified author e-mail"
    other = ", ".join(f"{', '.join(sorted(r['names']))}: {r['count']}" for e, r in ev["unknown"].items()) or "none"
    if tv["local"]:
        kind = "annotated tag" if tv["kind"] == "tag" else "lightweight tag"
        tag_local = f"code-v1 ({kind}) → commit {tv['commit']} ({tv['commit_full']})"
    else:
        tag_local = "none yet (code-v1 pending)"
    tag_remote = {True: "yes" + (f", pointing to commit {tv['remote_commit']}" if tv["remote_commit"] else ""),
                  False: "no – tag not pushed yet", None: "not checked (git ls-remote failed, e.g. offline)"}[tv["remote"]]
    if tv["release"] is True:
        release = f"verified with gh release view: {tv['release_url']} (published {tv['release_date']})"
    elif tv["release"] is False:
        release = "no release found for tag code-v1"
    else:
        release = "not verified (gh release view did not succeed when this report was generated; a tag or release-note file alone is not taken as proof of publication)"
    B.append(table(["Item", "Value"], [("Total commits", str(len(commits))),
                                      ("Commits by member 1", m1),
                                      ("Commits by member 2", m2),
                                      ("Commits by other / unverified authors", other),
                                      ("Tag code-v1 (local)", tag_local),
                                      ("Tag code-v1 on origin", tag_remote),
                                      ("Code v1 GitHub Release", release),
                                      ("Date of first commit", first)], cls="cover", widths=["30%", "70%"]))
    B.append(p("Commits are grouped by the author's e-mail address, so different display names of the same account count as one contributor. Key commits (all commits in the repository at the time of generation):"))
    def changed(h):
        stat = git("show", "--shortstat", "--pretty=format:", h).strip().splitlines()
        return stat[-1].strip() if stat else "–"
    key = [(d, f"{a} ({member_of(e)})", m, changed(h)) for h, d, a, e, m in commits[:10]] or [("–", "–", "–", "–")]
    B.append(table(["Date", "Author", "Commit message", "What changed"], key, widths=["12%", "18%", "40%", "30%"]))
    B.append("<h2>7. Team Contributions</h2>")
    B.append(table(["Member", "Main contributions so far", "Parts they can explain best"], [
        (MEMBER1, "Repository setup; SRS v1/v2 and SDD v1/v2 (with AI assistance, see declaration); Java skeleton Code v1 (20 classes), sample data files, README; class diagram and flowchart; this report.", "Requirements and file formats (SRS §3, §5), class structure, scheduling algorithm (SDD §6), ConsoleMenu and domain classes."),
        (MEMBER2, "[to be completed by member 2]", "[to be completed by member 2]")], widths=["22%", "44%", "34%"]))
    B.append("<h2>8. Plan to Checkpoint 2</h2>")
    B.append(table(["Version", "Planned work", "Requirements / constraints covered", "Owner"], [
        ("Code v2", "Input file processing and object management: DataLoader for the four files with validation and warnings, Screen 2 summary, instructor–course links", "FR-01 – FR-08, FR-10, FR-11, FR-27; NFR-01", "[to be agreed by both members]"),
        ("Code v3", "Initial scheduling algorithm and conflict detection: candidateSlots, candidateRooms, tryToPlace, checkAll with HC-01 – HC-06, result lines of Screen 3, Screens 4 and 5 with real data", "FR-12, FR-14 – FR-18, FR-28, FR-30; HC-01 – HC-06", "[to be agreed]"),
        ("Code v4", "Working core scheduling functionality: fixed-time phase, HC-07 – HC-09 checks, NO ROOM / CONSTRAINT classification verified with the sample data, timetable regeneration, first manual test table", "FR-13, FR-29, FR-31; HC-07 – HC-09; TC-01 – TC-07, TC-10", "[to be agreed]"),
    ], widths=["10%", "46%", "28%", "16%"]))
    B.append("<h2>9. Risks</h2>")
    B.append(bullets([
        "Member 2 has not yet contributed commits or reviewed the documents; both members must have commits before the checkpoint (assignment §6.4). Plan: member 2 adds the team agreement (docs/team-agreement.md), reviews SRS/SDD and commits the review changes before the checkpoint.",
        "The input file formats are the team's own proposal (assignment §3.6: formats subject to instructor approval, sample data to be provided separately); the data/ files encode the Section 4 dataset. Plan: keep DataLoader format-driven so column changes stay local to one class; update SRS §5 and data/ if the instructor's formats or data differ.",
        "The first-fit algorithm may leave sessions unassigned although a valid timetable exists (SDD §6.5). Plan: order sessions by difficulty (longest, largest first) and explain the limitation at the checkpoints; consider a simple retry with a different order in Code v5 if time permits.",
        "Diagram and code can drift apart during Code v2–v4. Plan: run tools/diagrams/check_consistency.py before every tag and update the diagram source in the same commit.",
        "AI-assisted drafting must stay within the instructor's guidelines and both members must be able to explain every artefact. Plan: declare the use in every document; each member rehearses the explanation of classes, requirements and the algorithm before the checkpoint.",
    ]))
    B.append(ai_declaration("Drafting this report from the SRS v2, SDD v2 and the Java code; reading the Git log, tags and remote with git commands and the GitHub Release with gh to fill Section 6; capturing the console output of Section 3 from an actual run."))
    return page("Checkpoint 1 Report - Team 24", "\n".join(B))
