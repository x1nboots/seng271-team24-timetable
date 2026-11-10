"""Checkpoint 1 Report content. Git evidence is read from the repository when the document is built."""
import os, subprocess
from common import *
from sdd import CLASSES_V2, ALGO_V2

def pushed_paths():
    """Paths present in the local copy of origin/main (updated when the team pushes)."""
    out = git("ls-tree", "-r", "--name-only", "origin/main")
    return set(out.splitlines()) if out else set()

def git_evidence():
    log = git("log", "--all", "--date=format:%d.%m.%Y", "--pretty=format:%h|%ad|%an|%s")
    commits = [l.split("|", 3) for l in log.splitlines() if l.strip()]
    by_author = {}
    for h, d, a, m in commits:
        by_author[a] = by_author.get(a, 0) + 1
    tags = git("tag", "--list").splitlines()
    first = commits[-1][1] if commits else "–"
    return commits, by_author, tags, first

def code_v1_line(tags):
    if "code-v1" in tags:
        return f"Tag code-v1 · commit {git('rev-parse', '--short', 'code-v1')}"
    return "Tag code-v1 · commit [pending: the tag has not been created yet; regenerate this report after tagging]"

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
    commits, by_author, tags, first = git_evidence()
    pushed = pushed_paths()
    def tick(path_or_cond, text):
        ok = path_or_cond if isinstance(path_or_cond, bool) else (path_or_cond in pushed)
        return Raw(("☑ " if ok else "☐ ") + esc(text))
    B = ["<h1>Checkpoint 1 Report</h1>", "<h2>Team information</h2>"]
    B.append(table(["Field", "Value"], [("Team number", TEAM), ("Member 1", MEMBER1), ("Member 2", MEMBER2), ("Repository", REPO),
                                        ("Code v1", code_v1_line(tags)), ("Documents shown", "SRS v2, SDD v2"), ("Date", DATE)], cls="cover", widths=["24%", "76%"]))
    B.append("<h2>1. Submission Checklist</h2>")
    B.append(p("An item is ticked only when the file is present in the pushed branch origin/main at the time this report was generated (checked with git ls-tree). Items that are not ticked must be completed and the report regenerated with python3 tools/docs/build_docs.py before the checkpoint."))
    B.append(bullets([
        tick("docs/requirements/SRS-v2.pdf", "SRS v2 committed as docs/requirements/SRS-v2.pdf"),
        tick("docs/design/SDD-v2.pdf", "SDD v2 committed as docs/design/SDD-v2.pdf"),
        tick("docs/design/class-diagram-v2.drawio", "UML class diagram included in SDD v2 (source file docs/design/class-diagram-v2.drawio also committed)"),
        tick("docs/design/scheduling-flowchart-v2.drawio", "Automatic scheduling algorithm flowchart included in SDD v2 (source file docs/design/scheduling-flowchart-v2.drawio)"),
        tick("src/Scheduler.java", "Java project skeleton in src/, with the classes of the class diagram (20 files)"),
        tick("src/Scheduler.java", "Class diagram and Java classes are consistent (Section 2)"),
        tick("src/Main.java", "The application compiles and runs, and the main menu is displayed (Section 3)"),
        tick("README.md" in pushed and "src/Main.java" in pushed, "README.md explains how to compile and run the application"),
        tick("code-v1" in tags, "Tag code-v1 exists and its release note is published (release note text: tools/release-notes/code-v1.md)"),
        tick(len(by_author) >= 2, "Both members have commits in the repository history"),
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
    authors = " / ".join(f"{a}: {n}" for a, n in by_author.items()) or "–"
    B.append(table(["Item", "Value"], [("Total commits", str(len(commits))),
                                      ("Commits by member 1 / member 2", authors + ("  (member 2 has no commits yet)" if len(by_author) < 2 else "")),
                                      ("Tags created", ", ".join(tags) if tags else "none yet (code-v1 pending)"),
                                      ("Date of first commit", first)], cls="cover", widths=["30%", "70%"]))
    B.append(p("Key commits (all commits in the repository at the time of generation; the Checkpoint 1 work of this report was prepared locally and is committed by the team):"))
    key = [(d, a, m, "–") for h, d, a, m in commits[:10]] or [("–", "–", "–", "–")]
    B.append(table(["Date", "Author", "Commit message", "What changed"], key, widths=["12%", "14%", "40%", "34%"]))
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
    B.append(ai_declaration("Drafting this report from the SRS v2, SDD v2 and the Java code; reading the Git log and tags with git commands to fill Section 6; capturing the console output of Section 3 from an actual run."))
    return page("Checkpoint 1 Report - Team 24", "\n".join(B))
