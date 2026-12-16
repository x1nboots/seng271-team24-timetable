"""SRS v1, v2 and Final (v3) content (SRS Template). v2 = v1 plus the rows/columns marked below;
v3 (Final) = v2 plus the graphical user interface (FR-36 to FR-38, Sections 1.2, 2.1, 2.3, 6, 8) and the
soft-constraint texts as implemented in Code v5 (Section 4.2, 4.3). v1 and v2 must stay unchanged."""
from common import *

def fr_rows(v):
    R = []
    def fr(i, group, v1_text, prio, src, screen, v2_text=None, added_in_v2=False, since=1):
        if (added_in_v2 and v == 1) or v < since:
            return
        text = v2_text if (v >= 2 and v2_text) else v1_text
        R.append((f"FR-{i:02d}", group, text, prio, src, screen))
    fr(1, "Data loading", "The system shall read the course and curriculum data from the CSV file data/courses.csv.", "Must", "§3.7", "Screen 2")
    fr(2, "Data loading", "The system shall handle a record with an invalid value without terminating.", "Must", "§3.7", "Screen 2",
       "If a record contains an invalid value (non-numeric number, unknown day, unknown room type or year outside 1–4), the system shall skip the record and show a warning with the file name, line number and invalid value, and continue with the next record.")
    fr(3, "Data loading", "The system shall read the instructor data (identifier, name, unavailable periods, preferred periods) from the text file data/instructors.txt.", "Must", "§3.7, §3.2", "Screen 2")
    fr(4, "Data loading", "The system shall read the room data (identifier, type, capacity, unavailable periods) from the CSV file data/rooms.csv.", "Must", "§3.7, §3.4", "Screen 2")
    fr(5, "Data loading", "The system shall read the special scheduling requests from the text file data/constraints.txt and classify each request as mandatory or preferred.", "Must", "§3.7, §3.6", "Screen 2")
    fr(6, "Data loading", "If an input file is missing, the system shall show an error message naming the file and return to the main menu without terminating.", "Must", "§3.7", "Screen 2")
    fr(7, "Data loading", "The system shall detect references to nonexistent courses, instructors or rooms.", "Must", "§3.7", "Screen 2",
       "If a record refers to a course, instructor or room that does not exist, the system shall ignore the record and show a warning with the file name, line number and the unknown identifier.")
    fr(8, "Data management", "The system shall store, for each course, its code, title, year group (1–4), instructor, weekly theoretical hours, weekly laboratory hours, estimated number of students and required room type.", "Must", "§3.1", "–")
    fr(9, "Data management", "The system shall split each course into at most two teaching blocks (one theory block and one laboratory block), each scheduled completely in consecutive one-hour slots of one day.", "Must", "§3.3", "–")
    fr(10, "Data management", "The system shall store, for each instructor, the identifier, name, assigned courses, unavailable time slots and, if given, preferred teaching times.", "Must", "§3.2", "–")
    fr(11, "Data management", "The system shall store, for each room, the identifier, type (Classroom or Laboratory), capacity and unavailable periods.", "Must", "§3.4", "–")
    fr(12, "Automatic generation", "On request, the system shall generate a weekly timetable for all four year groups from the loaded data.", "Must", "§3.8", "Screen 3")
    fr(13, "Automatic generation", "The system shall process sessions with a mandatory fixed-time request before all other sessions and check that the requested time satisfies all hard constraints.", "Must", "§3.8, §3.6", "Screen 3")
    fr(14, "Automatic generation", "The system shall assign each session to a time slot and a room that satisfy all hard constraints HC-01 to HC-09.", "Must", "§3.8", "Screen 3",
       "The system shall assign each remaining session to the first time slot and room, in the search order defined in the SDD, that satisfy all hard constraints HC-01 to HC-09.")
    fr(15, "Automatic generation", "When a candidate time slot or room violates a hard constraint, the system shall try the next room and then the next time slot before giving up.", "Must", "§3.8", "Screen 3")
    fr(16, "Automatic generation", "If no time slot and room combination satisfies the hard constraints, the system shall leave the session unassigned and record the reason.", "Must", "§3.8", "Screens 3, 5")
    fr(17, "Conflict handling", "The system shall check all hard constraints HC-01 to HC-09 before every assignment, both during automatic generation and during manual modification.", "Must", "§3.5, §3.8, §3.9", "Screens 3, 6")
    fr(18, "Conflict handling", "When an assignment violates a soft constraint SC-01 to SC-04, the system shall keep the assignment and show a warning naming the constraint and the session.", "Must", "§3.5", "Screens 3, 5")
    fr(19, "Viewing and modification", "The system shall display the weekly timetable of a selected year group as a grid of days and one-hour slots showing the session id and room of each occupied slot.", "Must", "§3.9, §3.11", "Screen 4")
    fr(20, "Viewing and modification", "The system shall list all scheduled sessions with course code, title, instructor, day, time and room.", "Must", "§3.11", "Screen 4")
    fr(21, "Viewing and modification", "The system shall list all unscheduled sessions with year group, hours, number of students and the reason.", "Must", "§3.9, §3.11", "Screen 5")
    fr(22, "Viewing and modification", "The system shall allow the coordinator to move a scheduled session to a new day, start time and room, and shall reject the change with a message naming the violated constraint if any hard constraint is violated.", "Must", "§3.9", "Screen 6")
    fr(23, "Viewing and modification", "The system shall allow the coordinator to remove an assignment; the session then appears in the unscheduled list.", "Must", "§3.9", "Screen 6")
    fr(24, "Classroom request", "For a session without a suitable room, the system shall generate a classroom request e-mail draft stating the course, the number of students, the required room type and a requested time.", "Must", "§3.10", "Screen 7",
       "For a selected session with a NO ROOM problem, the system shall generate a classroom request e-mail draft addressed to the Student Affairs Office stating the course code and title, the block type, the number of students, the required room type and a preferred time, and display it on screen.")
    fr(25, "Classroom request", "The system shall save the e-mail draft to the file output/classroom_request_<COURSE>.txt when the coordinator confirms.", "Must", "§3.10", "Screen 7")
    fr(26, "Output", "The system shall save the weekly timetable of each year group to a text file in the output/ folder.", "Should", "§3.11", "Screen 8")
    # ---- added in v2 ----
    fr(27, "Data loading", "After loading, the system shall show how many courses, instructors, rooms and requests (mandatory and preferred) were loaded and how many warnings occurred.", "Must", "§3.7", "Screen 2", added_in_v2=True)
    fr(28, "Conflict handling", "The system shall classify every unscheduled session as a NO ROOM problem (no room of the required type with enough capacity exists) or a CONSTRAINT problem (any other hard-constraint reason).", "Must", "§3.10, §3.8", "Screen 5", added_in_v2=True)
    fr(29, "Conflict handling", "If a mandatory special request conflicts with a hard constraint, the system shall not move the session; it shall leave it unassigned and report it as a CONSTRAINT problem naming the violated constraint.", "Must", "§3.6", "Screens 3, 5", added_in_v2=True)
    fr(30, "Automatic generation", "During generation the system shall show one result line per session ([OK] with day, time and room; [FAIL] with the reason; [WARN] for soft constraints) followed by a summary with the numbers of scheduled and unscheduled sessions and warnings.", "Should", "§3.8", "Screen 3", added_in_v2=True)
    fr(31, "Viewing and modification", "The system shall allow the coordinator to regenerate the timetable from the loaded data, replacing the previous timetable.", "Must", "§3.9", "Screen 1", added_in_v2=True)
    fr(32, "Classroom request", "The system shall list the sessions with a NO ROOM problem (year group, number of students, room type, hours) and let the coordinator select one for the request.", "Must", "§3.10", "Screen 7", added_in_v2=True)
    fr(33, "Classroom request", "The system shall suggest a preferred time for the request at which the year group and the instructor are both free.", "Should", "§3.10", "Screen 7", added_in_v2=True)
    fr(34, "Output", "The system shall save the list of unscheduled sessions with problem type and reason to the file output/unscheduled_sessions.txt.", "Should", "§3.11", "Screen 8", added_in_v2=True)
    fr(35, "Viewing and modification", "If a manual modification violates only a soft constraint, the system shall show the warning and ask the coordinator to confirm before applying the change.", "Must", "§3.9", "Screen 6", added_in_v2=True)
    # ---- added in the Final version (v3): graphical user interface ----
    fr(36, "User interface", "The system shall offer a graphical user interface (a Swing window started with java -cp out GuiMain) with the same nine options as the console menu; both interfaces shall use the same loading, scheduling, constraint-checking and reporting functions, and the console menu shall remain available.", "Should", "§4, §5 (GUI optional)", "GUI", since=3)
    fr(37, "User interface", "In the graphical interface the system shall show the weekly timetable of a selected year group as a table of one-hour slots (rows) and working days (columns) and shall highlight scheduling conflicts in red: failed assignments in the generation log, unscheduled sessions in the lists, and any cell in which two sessions of the year group overlap.", "Should", "§3.9, §3.11", "GUI", since=3)
    fr(38, "User interface", "The graphical interface shall ask for confirmation before an action that discards the current timetable (loading the files again, regenerating) and before exiting, and shall show the error messages of the console menu (no data loaded, no timetable yet, missing file) as dialogs.", "Should", "§3.7, §3.9", "GUI", since=3)
    return R

def nfr_rows(v):
    R = [("NFR-01", "Reliability", "The system shall not terminate unexpectedly on invalid input; it shall show an understandable message instead."),
         ("NFR-02", "Usability", "The system shall reject an invalid menu choice with a message and show the menu again."),
         ("NFR-03", "Performance", "The system shall generate the timetable for the sample data of the assignment (6 courses, 10 sessions, 4 rooms) within 5 seconds on an ordinary laptop."),
         ("NFR-04", "Maintainability", "Each Java class shall be in its own file in src/ with one clearly stated responsibility, and the application shall use only the Java 21 standard library" + (" (Swing, part of the JDK, for the graphical interface)." if v >= 3 else "."))]
    if v >= 2:
        R.append(("NFR-05", "Portability", "The application shall compile and run with the commands javac -d out src/*.java and java -cp out Main on Windows, Linux and macOS with JDK 21, without an IDE."))
    return R

HC = [
    ("HC-01", "Instructor conflict", "An instructor teaches at most one session in any hour; two sessions of the same instructor must not overlap.", "Instructor of each course; day, start hour and length of every scheduled session.", "HC-01 Instructor conflict: <instructor> already teaches <session> on <day time>"),
    ("HC-02", "Room conflict", "A room hosts at most one session in any hour.", "Room of every scheduled session with its day, start hour and length.", "HC-02 Room conflict: <room> is used by <session> on <day time>"),
    ("HC-03", "Year-group conflict", "Two sessions of courses of the same year group must not overlap, because the students are assumed to be the same.", "Year group of each course; slots of every scheduled session.", "HC-03 Year-group conflict: Year <n> already has <session> on <day time>"),
    ("HC-04", "Working hours", "A session block lies completely inside Monday–Friday, 09:00–17:00; it never crosses 17:00 or a day boundary.", "Day, start hour and length of the candidate slot.", "HC-04 Working hours: <day time> is outside Mon–Fri 09:00–17:00"),
    ("HC-05", "Room capacity", "A session may be placed only in a room whose capacity is at least the estimated number of students of the course.", "Estimated students (courses file); room capacity (rooms file).", "HC-05 Room capacity: <room> holds <capacity>, <students> students expected (or: no <type> with capacity >= <students>)"),
    ("HC-06", "Room type", "A theory block is placed in a Classroom; a laboratory block is placed in a room of the course's required room type (Laboratory).", "Block type of the session; required room type (courses file); room type (rooms file).", "HC-06 Room type: <room> is a <type>, session requires <required type>"),
    ("HC-07", "Instructor availability", "A session is never placed in an hour that overlaps an unavailable period of its instructor.", "Unavailable periods (instructors file, plus INSTRUCTOR_UNAVAILABLE_DAY requests); candidate slot.", "HC-07 Instructor availability: <instructor> is unavailable on <day time>"),
    ("HC-08", "Fixed-time requirements", "A session with a mandatory fixed-time request is placed exactly at the requested day and time, or not at all.", "Mandatory FIXED_TIME requests (constraints file); candidate slot.", "HC-08 Fixed time: <session> must be on <day time>; request conflicts with <HC-xx>"),
    ("HC-09", "Room availability", "A session is never placed in a room during one of the room's unavailable periods.", "Unavailable periods (rooms file); candidate slot and room.", "HC-09 Room availability: <room> is unavailable on <day time>"),
]
SC = [
    ("SC-01", "Theory before laboratory", "When both blocks of a course are placed, the laboratory block should start after the theory block ends (later in the week, or later on the same day). A LAB_BEFORE_THEORY request switches this check off for that course.", "SC-01 <course>-L is scheduled before <course>-T"),
    ("SC-02", "Instructor preferences", "If an instructor has preferred periods, a slot inside a preferred period is tried first; a slot outside is still accepted.", "SC-02 <session> placed on <day time>; <instructor> prefers <periods>"),
    ("SC-03", "Avoiding unnecessary gaps", "After an assignment or a manual change the system looks for free hours between two sessions of the same year group on the same day; a gap of two or more hours produces a warning.", "SC-03 Year <n> has a <k>-hour gap on <day> (<from>–<to>)"),
    ("SC-04", "Consecutive teaching hours", "Every block is placed in consecutive hours by construction, so this constraint is always satisfied; no extra grouping of related sessions is done.", "(never shown)"),
]
SC_V3 = [
    ("SC-01", "Theory before laboratory", "When both blocks of a course are placed, the laboratory block should start after the theory block ends (later in the week, or later on the same day). During the search a slot after the already placed theory block gets priority (+2 points in the slot order); after the placement a warning is shown if the laboratory block is still before the theory block. A LAB_BEFORE_THEORY request switches both off for that course.", "SC-01 Theory before laboratory: <course>-L (<day time>) is before <course>-T (<day time>)"),
    ("SC-02", "Instructor preferences", "If an instructor has preferred periods, a slot inside a preferred period gets priority (+1 point); a preferred FIXED_TIME request gets the highest priority (+4). A slot outside is still accepted, with a warning.", "SC-02 Instructor preferences: <session> placed on <day time>; <instructor> prefers <periods> — or — SC-02 Preferred time: <session> placed on <day time>; the preferred request asked for <day time>"),
    ("SC-03", "Avoiding unnecessary gaps", "At the end of the automatic generation and after every manual change the system looks at each year group and day for free hours between two sessions; a gap of two or more hours produces a warning. Before a manual change is applied, the warnings of the new position are shown so that the coordinator can confirm or cancel.", "SC-03 Avoiding gaps: Year <n> has a <k>-hour gap on <day> <from>-<to>"),
    ("SC-04", "Consecutive teaching hours", "Every block is placed in consecutive hours by construction, so this constraint is always satisfied; no extra grouping of related sessions is done.", "(never shown)"),
]
REQUESTS = [
    ("Fixed time", "SENG301-T must be on Wednesday, 13:00–16:00", "Mandatory", "The session is placed at the requested time in the first phase of the algorithm. If a hard constraint is violated there, the session stays unassigned and is reported as a CONSTRAINT problem; it is never moved."),
    ("Specific room", "SENG401-L must use Laboratory B202", "Mandatory", "Only the requested room is tried for this session. If the room is never free or unsuitable, the session is reported as a CONSTRAINT problem."),
    ("Instructor unavailable day", "SENG201: instructor unavailable on Friday", "Mandatory", "The whole day is added to the instructor's unavailable periods and checked as HC-07."),
    ("Laboratory before theory", "SENG203-L may precede SENG203-T", "Preferred", "The SC-01 check is switched off for this course, so no warning is shown if the laboratory comes first."),
    ("Preferred time", "SENG401-T preferably Monday 09:00–11:00", "Preferred", "The requested slot is tried first; if it is not valid, the normal search continues and a warning is shown."),
]
REQUESTS_V3 = REQUESTS[:4] + [("Preferred time", "SENG401-T preferably Monday 09:00–11:00", "Preferred", "The requested slot is tried first (highest points in the slot order); if it is not valid, the normal search continues and the warning 'SC-02 Preferred time: …' is shown.")]

def srs(v):
    V = {1: "v1", 2: "v2", 3: "Final"}[v]
    date = DATE_V3 if v == 3 else DATE
    hist = [("v1", DATE, AUTHORS, "Initial requirements from the project description")]
    if v >= 2:
        hist.append(("v2", DATE, AUTHORS, "Requirements revised while preparing SDD v1/v2 and Code v1: FR-02, FR-07, FR-14, FR-24 made testable; FR-27 to FR-35 and NFR-05 added; messages on violation and request handling added in Section 4; assumptions extended (Section 2.4)."))
    if v == 3:
        hist.append(("Final", DATE_V3, AUTHORS, "Graphical user interface (Swing) added as an optional feature next to the console menu: FR-36 to FR-38 added; Sections 1.2, 2.1, 2.3, 6 and NFR-04 updated. Section 4.2 and the 'Preferred time' row of 4.3 state the soft-constraint handling and warning texts as implemented in Code v5. All other requirements unchanged; all are implemented in Code v6 (status: SDD Final Section 9, tests: docs/testing/Test-Results.pdf)."))
    B = []
    B.append(f"<h1>Software Requirements Specification (SRS) — {V}</h1>")
    B.append(cover("Software Requirements Specification", V, date=date))
    B.append(revision_history(hist))
    B.append("<h2>1. Introduction</h2><h3>1.1 Purpose</h3>")
    B.append(p("This document specifies what the Department Course Timetable Management System must do: the data it reads, the timetable it generates, the constraints it respects and the outputs it produces. It is written for the two team members who design, implement and test the system, and for the instructor who evaluates it at the checkpoints."))
    B.append("<h3>1.2 Scope</h3>")
    B.append("<p><b>In scope</b></p>" + bullets([
        "Reading course, instructor, room and special-request data from files in at least two formats (CSV and TXT).",
        "Automatic generation of a weekly timetable (Monday–Friday, 09:00–17:00, one-hour slots) for the four year groups of the Software Engineering program.",
        "Checking the nine hard constraints HC-01 to HC-09 and warning about the four soft constraints SC-01 to SC-04.",
        "Handling special scheduling requests (fixed time, specific room, instructor unavailable day, laboratory before theory), mandatory or preferred.",
        "Viewing the timetable per year group, listing scheduled and unscheduled sessions, modifying and removing assignments with the same constraint checks.",
        "Generating a classroom request e-mail draft for sessions without a suitable room and saving it to a file.",
        "Saving timetables and reports as text files in output/."]
        + (["A simple graphical user interface (Java Swing) that offers the same options as the console menu and shows the weekly timetable as a table (optional feature of assignment §5; added in the Final version)."] if v >= 3 else [])))
    B.append("<p><b>Out of scope</b> (assignment Section 5, “Not Required”)</p>" + bullets([
        "Database integration, web application, network communication.",
        "Automatic e-mail sending (only a text draft is produced).",
        "Advanced optimization algorithms, external constraint-solving libraries; the timetable does not have to be optimal.",
        "Elective-course and student-level enrollment conflicts (assignment §3.1).",
        ] + (["Graphical user interface (optional; the team builds a console interface)."] if v < 3 else []) + [
        "Automated testing frameworks, CI/CD pipelines, advanced Git branching."]))
    B.append("<h3>1.3 Definitions</h3>")
    defs = [
        ("Session (block)", "One theory block or one laboratory block of a course, placed in consecutive one-hour slots of one day. Named with the course code and -T or -L, e.g. SENG201-T (3 h) and SENG201-L (2 h)."),
        ("Time slot", "A day (Monday–Friday), a start hour (09:00–16:00) and a length in hours; e.g. Wed 13:00–16:00 is the time slot (Wednesday, 13, 3). A block occupies consecutive one-hour slots."),
        ("Year group", "The students of one study year (1–4). Each course belongs to exactly one year group; sessions of the same year group must not overlap (HC-03)."),
        ("Hard constraint", "A rule (HC-01 to HC-09) that a timetable must never violate; a violation prevents the assignment."),
        ("Soft constraint", "A preference (SC-01 to SC-04); a violation is accepted but produces a warning."),
        ("Special request", "A scheduling wish for one course or session from data/constraints.txt, classified as mandatory (treated like a hard constraint) or preferred (treated like a soft constraint)."),
        ("Unscheduled session", "A session for which no valid time slot and room was found; it stays unassigned and is reported with a reason."),
        ("Assignment", "The combination session + time slot + room recorded in the timetable."),
        ("Coordinator", "The Department Course Timetable Coordinator, the only user of the system."),
    ]
    if v >= 2:
        defs += [("NO ROOM problem", "An unscheduled session for which no room of the required type with enough capacity exists at all; the only problem type that leads to a classroom request (§3.10)."),
                 ("CONSTRAINT problem", "An unscheduled session that has a suitable room in principle but no valid combination because of other hard constraints (instructor, year group, availability, fixed time)."),
                 ("Fixed-time session", "A session with a mandatory FIXED_TIME request; it is placed first and never moved by the algorithm.")]
    B.append(table(["Term", "Definition"], defs, widths=["22%", "78%"]))
    B.append("<h3>1.4 References</h3>" + bullets([
        "SENG 271 Software Project Assignment: Department Course Timetable Management System (sections cited as §x.y).",
        "SENG 271 Term Project Guide: Requirements, Design and Teamwork (22.10.2026).",
        "SENG 271 Deliverable Templates (SRS Template, SDD Template, Checkpoint 1 Report, Test Results, README Template, Code Version Notes)."]))
    B.append("<h2>2. Overall Description</h2><h3>2.1 Product Perspective</h3>")
    B.append(p("The system is a stand-alone Java 21 " + ("application" if v >= 3 else "console application") + " without external libraries. It reads four input files from the data/ folder (courses.csv, instructors.txt, rooms.csv, constraints.txt), keeps all data in memory, generates the timetable and shows the results on the console"
               + (" or, with the same classes, in a Swing window (GuiMain); the user chooses the interface when starting the program" if v >= 3 else "")
               + ". It writes weekly timetables, the unscheduled sessions report and classroom request e-mail drafts as text files into the output/ folder. There is no database and no network connection."))
    B.append("<h3>2.2 User</h3>")
    B.append(table(["User", "Main goals", "Characteristics"], [("Department Course Timetable Coordinator",
        "Load the semester's data; obtain a valid weekly timetable for every year group quickly; see which sessions could not be placed and why; correct the timetable by hand; request extra rooms from the Student Affairs Office.",
        "Knows the courses, instructors and rooms of the department; is not a programmer; uses the program a few times per semester; needs clear messages rather than technical output.")]))
    B.append("<h3>2.3 Operating Environment</h3>")
    B.append(p("Java 21 (OpenJDK 21 or newer), any operating system with a JDK (developed on Ubuntu 24.04, also expected to run on Windows and macOS). The program is started from a terminal in the repository root with javac -d out src/*.java followed by java -cp out Main"
               + (" (console menu) or java -cp out GuiMain (Swing window; needs a desktop session)" if v >= 3 else "")
               + ", or from VS Code with the Java extension. Input files are expected in data/, output files are written to output/."))
    B.append("<h3>2.4 Assumptions and Constraints</h3>")
    A = [
        "Working days are Monday–Friday, 09:00–17:00, in one-hour slots; 12:00–13:00 is a normal slot, not a lunch break (§3.3 lists it as a slot).",
        "Each course belongs to exactly one year group and has exactly one instructor (§3.1, §3.2).",
        "Theory and laboratory hours are separate blocks; each block is placed completely in consecutive slots of one day and is never split (§3.3).",
        "A theory block always needs a Classroom; the required room type given in the courses file applies to the laboratory block (normally Laboratory). A course with laboratory hours and no theory hours uses its required room type for its only block.",
        "A laboratory block may be on the same day as the theory block of the course, as long as it starts after the theory block ends; otherwise SC-01 produces a warning.",
        "Sessions of the same year group must not overlap; elective courses and student-level enrollment are not modelled (§3.1).",
        "An instructor who is 'unavailable on Friday' is unavailable for all eight slots of that day.",
        "Preferred teaching times of instructors are soft (SC-02); unavailable times are hard (HC-07).",
        "The sample dataset of assignment Section 4 (6 courses, 5 instructors, 4 rooms) is used for development and testing. The assignment (§3.6) states that sample data will be provided separately and that file formats are subject to instructor approval; the formats of Section 5 are the team's proposal.",
    ]
    if v >= 2:
        A += ["Two blocks of the same course may be placed on the same day; a free hour between them counts as a gap for SC-03.",
              "The problem type of an unscheduled session is NO ROOM only when no room of the required type with enough capacity exists in the rooms file; in every other case it is CONSTRAINT.",
              "Mandatory special requests are never relaxed by the algorithm; the coordinator resolves conflicts manually (§3.6)."]
    B.append(bullets(A))
    B.append("<h2>3. Functional Requirements</h2>")
    B.append(p("Priority: Must = required by the project description · Should = preference or optional feature. Source = section of the assignment; Screen = example screen in assignment Section 4."))
    B.append(table(["ID", "Group", "Requirement", "Priority", "Source", "Screen"], fr_rows(v), widths=["7%", "14%", "53%", "7%", "10%", "9%"]))
    B.append("<h2>4. Scheduling Constraints</h2><h3>4.1 Hard Constraints (must never be violated)</h3>")
    if v >= 2:
        B.append(table(["ID", "Constraint", "Rule in our own words", "Data needed to check it", "Message on violation (v2)"], HC, widths=["6%", "13%", "33%", "24%", "24%"]))
    else:
        B.append(table(["ID", "Constraint", "Rule in our own words", "Data needed to check it", "Message on violation (v2)"], [r[:4] + ("",) for r in HC], widths=["6%", "13%", "35%", "30%", "16%"]))
    B.append("<h3>4.2 Soft Constraints (preferences; a violation produces a warning)</h3>")
    B.append(table(["ID", "Constraint", "How our system considers it", "Warning shown"], SC_V3 if v >= 3 else (SC if v >= 2 else [r[:3] + ("to be defined in v2",) for r in SC]), widths=["6%", "16%", "48%", "30%"]))
    B.append("<h3>4.3 Special Scheduling Requests</h3>")
    B.append(p("Each request line names a course and, optionally, the block (-T or -L); a mandatory request is treated as a hard constraint, a preferred request as a soft constraint. When a mandatory request conflicts with a hard constraint, the session stays unassigned and is reported as a CONSTRAINT problem for the coordinator; the system never produces an invalid assignment and never silently moves a mandatory request (§3.6)."))
    B.append(table(["Request type", "Example", "Mandatory or preferred", "How the system handles it"], REQUESTS_V3 if v >= 3 else (REQUESTS if v >= 2 else [r[:3] + ("to be refined in v2",) for r in REQUESTS[:4]]), widths=["15%", "25%", "12%", "48%"]))
    B.append("<h2>5. Input Data Requirements</h2>")
    B.append(p("All files are plain text (UTF-8). Lines starting with # and empty lines are ignored. CSV files have a header line; TXT files use the separator |. A period is written as Day HH:00-HH:00 with Day = Mon, Tue, Wed, Thu, Fri; several periods are separated by ;, and - means none. The team chose these formats; they are subject to instructor approval (§3.7)."))
    files = [
        ("data/courses.csv", "CSV", "code, title, year, instructorId, theoryHours, labHours, students, roomType", "SENG201,Object-Oriented Programming,2,I02,3,2,55,Laboratory",
         "code unique and not empty; year 1–4; theoryHours and labHours whole numbers ≥ 0, not both 0; students > 0; instructorId must exist in instructors.txt; roomType is Classroom or Laboratory."),
        ("data/instructors.txt", "TXT", "id | name | unavailable periods | preferred periods", "I04 | Dr. Sahin | Fri 09:00-17:00 | -",
         "id unique and not empty; name not empty; every period has a valid day and hours between 09:00 and 17:00 with end after start."),
        ("data/rooms.csv", "CSV", "id, type, capacity, unavailable", "B201,Laboratory,30,Fri 13:00-17:00",
         "id unique; type Classroom or Laboratory; capacity whole number > 0; unavailable is empty or a list of valid periods."),
        ("data/constraints.txt", "TXT", "session | requestType | mandatory/preferred | detail", "SENG301-T | FIXED_TIME | mandatory | Wed 13:00-16:00",
         "session = existing course code, optionally with -T or -L; requestType one of FIXED_TIME (detail = period), SPECIFIC_ROOM (detail = existing room id), INSTRUCTOR_UNAVAILABLE_DAY (detail = day), LAB_BEFORE_THEORY (detail = -); third field mandatory or preferred."),
    ]
    B.append(table(["File", "Format", "Fields (in order)", "Example line", "Validation rules"], files, widths=["13%", "6%", "22%", "24%", "35%"]))
    B.append("<p><b>Input error handling</b></p>")
    errs = [("Missing file", "rooms.csv not found", "Error message 'File not found: data/rooms.csv'; nothing is loaded from that file; the menu is shown again (FR-06)."),
            ("Invalid numeric value", "\"three\" for theory hours", "Warning 'courses.csv, line 8: invalid value \"three\" for theory hours -> record skipped'; loading continues (FR-02)."),
            ("Incomplete record", "A course line with a missing field", "Warning with file name and line number ('expected 8 fields, found 6'); record skipped (FR-02)."),
            ("Reference to a nonexistent item", "A request for course SENG499, which is not in courses.csv", "Warning 'constraints.txt, line 5: course \"SENG499\" not found -> request ignored' (FR-07)."),
            ("Duplicate identifier", "Two rooms with id A101", "Warning; the second record is skipped."),
            ("Invalid period", "Instructor unavailable 'Sun 09:00-10:00'", "Warning with file name, line and value; the period is ignored, the instructor is still loaded.")]
    B.append(table(["Error", "Example", "System reaction"], errs, widths=["20%", "28%", "52%"]))
    B.append("<h2>6. Output Requirements</h2>")
    outs = [("Weekly timetable per year group", "Grid day × hour with session id and room; below it the session details: day, time, course code and title, instructor, room; then the unscheduled sessions of that year", "Yes", "output/timetable_year<N>.txt (FR-26)"),
            ("All scheduled sessions", "Session id, course title, instructor, day and time, room, for every year group", "Yes", "output/timetable_all.txt" if v >= 2 else "–"),
            ("Unscheduled sessions", "Session, year, hours, students, problem type (NO ROOM / CONSTRAINT), reason", "Yes", "output/unscheduled_sessions.txt (FR-34)" if v >= 2 else "–"),
            ("Warnings", "Soft-constraint warnings (SC-xx, session, explanation) and input warnings (file, line, value)", "Yes", "included in the unscheduled report" if v >= 2 else "–"),
            ("Classroom request email draft", "Subject, course code and title, block type, number of students, required room type, preferred time, closing text", "Yes", "output/classroom_request_<COURSE>.txt, e.g. output/classroom_request_SENG201.txt (FR-25)")]
    B.append(table(["Output", "Content", "Shown on screen", "Saved to file"], outs, widths=["20%", "45%", "10%", "25%"]))
    if v >= 3:
        B.append(p("Graphical interface (FR-36 to FR-38): the same outputs are shown in the window. The load result (Screen 2), the generation log (Screen 3) and the soft-constraint warnings are shown as text produced by the same methods as on the console; the weekly timetable of a year group is a table with one row per hour and one column per day (occupied cells shaded, the unscheduled sessions of the year in red below it); scheduled and unscheduled sessions are tables; [FAIL] lines, unscheduled sessions and the violated constraints of a rejected manual change are shown in red. The e-mail draft is shown in a text area with a 'Save this email to a file' button; option 8 lists the written files. The files in output/ are identical for both interfaces because they are built by the same methods."))
    B.append("<h2>7. Non-Functional Requirements</h2>")
    B.append(table(["ID", "Category", "Requirement"], nfr_rows(v), widths=["9%", "16%", "75%"]))
    B.append("<h2>8. Changes from the Previous Version</h2>")
    if v == 1:
        B.append(p("Not applicable: this is the first version."))
    elif v == 3:
        ch = [("FR-36, FR-37, FR-38", "Added: graphical user interface (Swing window with the same options; weekly grid as a table; conflicts in red; confirmations and error dialogs), priority Should", "The assignment (§4, §5) allows an optional GUI; the team added a simple one on top of the console classes. Should, because the console interface already satisfies the mandatory requirements."),
              ("Section 1.2", "Changed: the GUI moved from 'out of scope' to 'in scope'", "Same reason."),
              ("Sections 2.1, 2.3", "Changed: start command of the GUI (java -cp out GuiMain), desktop session needed", "Both interfaces must be documented for the README and the demonstration."),
              ("Section 6", "Added: how the outputs appear in the window", "Output requirements must cover both interfaces."),
              ("NFR-04", "Changed: Swing named as part of the standard library", "No external library is used; the constraint stays true."),
              ("Section 4.2", "Changed: how SC-01 to SC-03 are considered (points in the slot order, warning after the placement, gap check at the end of the generation and after manual changes) and the exact warning texts", "Code v5 implements the soft constraints; the v2 texts were drafts written before the implementation. The rules themselves are unchanged."),
              ("Section 4.3, 'Preferred time'", "Changed: names the warning 'SC-02 Preferred time: …'", "Same reason."),
              ("FR-01 – FR-35, NFR-01 – NFR-05, Sections 4.1, 5", "Unchanged; all requirements are implemented in Code v6", "The GUI does not change what the system does, only how the coordinator reaches it. Status per requirement: SDD Final Section 9; test results: docs/testing/Test-Results.pdf.")]
        B.append(table(["ID or section", "Change (added / changed / removed)", "Reason for the change"], ch, widths=["14%", "44%", "42%"]))
    else:
        ch = [("FR-02", "Changed: 'handle a record with an invalid value without terminating' → skip the record and show file name, line number and invalid value", "The v1 sentence could not be tested (Guide §2.2); Screen 2 shows the expected message."),
              ("FR-07", "Changed: made testable (ignore the record, warning with file, line and unknown identifier)", "Same reason; needed to write TC-12."),
              ("FR-14", "Changed: 'first time slot and room in the search order defined in the SDD'", "The first-fit search was decided in SDD v1/v2; the requirement now says which assignment is chosen."),
              ("FR-24", "Changed: draft is addressed to the Student Affairs Office and includes the course title and block type; shown on screen before saving", "Screen 7 of the assignment shows these contents; §3.10 item 6 requires viewing before saving."),
              ("FR-27", "Added: summary line after loading", "Screen 2; useful for TC-12."),
              ("FR-28", "Added: NO ROOM / CONSTRAINT classification", "§3.10 requires distinguishing room shortage from other problems; only NO ROOM leads to a classroom request."),
              ("FR-29", "Added: mandatory request in conflict is reported, not moved", "§3.6; the Guide §3.1 example SENG305-T."),
              ("FR-30", "Added: per-session result lines and summary during generation (Should)", "Screen 3; helps explaining the algorithm at checkpoints."),
              ("FR-31", "Added: regenerate the timetable", "§3.9 last sentence."),
              ("FR-32, FR-33", "Added: selection of a NO ROOM session and suggested time", "§3.10 items 1–4 and Screen 7."),
              ("FR-34", "Added: save unscheduled report (Should)", "§3.11 recommends saving results; needed for the final submission's sample outputs."),
              ("FR-35", "Added: confirmation on soft-constraint violation of a manual change", "Screen 6 shows the confirmation dialogue."),
              ("NFR-05", "Added: portability (compile and run with plain JDK commands)", "The README template and the Guide expect plain javac/java commands; no build tool or library is needed."),
              ("Section 4.1, 4.2, 4.3", "Added: messages on violation, warning texts, handling of each request type", "Required from v2 on by the template; decided together with the ConstraintChecker design in SDD v2."),
              ("Section 2.4", "Added: four assumptions (same-day blocks, NO ROOM definition, mandatory requests, lunch slot)", "Open questions from Guide §3.3 answered while designing the algorithm."),
              ("Section 5", "Changed: constraints.txt now names the block (-T/-L) and the detail column; rooms.csv has an 'unavailable' column", "Needed to represent HC-08 and HC-09 and to apply a request to one block.")]
        B.append(table(["ID or section", "Change (added / changed / removed)", "Reason for the change"], ch, widths=["14%", "44%", "42%"]))
    extra = [("Claude Code (Anthropic, model Claude Fable 5.1), used by member 1 in VS Code (Final, 16.12.2026)",
              "Drafting FR-36 to FR-38, the GUI sentences of Sections 1.2, 2.1, 2.3, 6 and 8, and the Section 4.2 / 4.3 texts of the implemented soft constraints from the Java code of Code v5/v6.",
              "Compared with the running program (console and java -cp out GuiMain) and with the test outputs of tests/run_tests.sh (TC-08, TC-13, TC-21 show the warning texts) in the session. Still pending before submission: review by both members (member 2 details not yet added).")] if v == 3 else []
    B.append(ai_declaration("Drafting the text of all sections from the assignment, the Guide and the SRS template; proposing the file formats of Section 5 and the message texts of Section 4; exporting the document to PDF.", extra))
    return page(f"SRS {V} - Team 24", "\n".join(B))
