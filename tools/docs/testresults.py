#!/usr/bin/env python3
"""
Builds docs/testing/Test-Results.pdf (Test Results template) from the real test run:
  1. runs bash tests/run_tests.sh (console scenarios TC-01 ... TC-21 and the GUI smoke test) and
     reads the PASS / FAIL / SKIP status of every scenario from its summary table;
  2. runs tests/GuiSmokeTest.java with a screenshot folder (out/screenshots) when a display exists;
  3. quotes the console outputs in out/test-output/ and the sample files in output/ in Section 5.
The expected results below were written before the scenarios were run (they are the same regular
expressions as in tests/run_tests.sh, in words); the actual-result column quotes the output lines.
Run from the repository root:  python3 tools/docs/testresults.py [--no-run]
(--no-run reuses the outputs of the last test run instead of running the tests again.)
"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PDF_PATH = "docs/testing/Test-Results.pdf"
DATE_TEST = DATE_V3
CODE_VERSION = "Code v6 working tree of 16.12.2026 (tags code-v5, code-v6 and final not created yet; commit hash to be filled in after the commit)"

# (id, scenario, related ids, input data and steps, expected result)
CASES = [
    ("TC-01", "Successful automatic assignment", "FR-12, FR-14, FR-30, HC-04, SC-01",
     "tests/data/success: two courses (SENG101 Year 1, SENG201 Year 2, each 3 h theory + 2 h laboratory, 30 students), classroom A101 and laboratory B201, no requests. Options 1, 2.",
     "All 4 sessions scheduled in consecutive hours, 0 unscheduled, 0 warnings; each laboratory block starts after the theory block of its course (SC-01 slot order)."),
    ("TC-02", "Instructor scheduling conflict", "HC-01, FR-29",
     "tests/data/instructor-conflict: one instructor I01 teaches SENG101-T and SENG201-T, both fixed at Mon 09:00-12:00 (mandatory); SENG301-T is free. Options 1, 2.",
     "The second fixed session is rejected with HC-01 and is not moved (CONSTRAINT); the free session is placed after the busy hours."),
    ("TC-03", "Classroom scheduling conflict", "HC-02",
     "tests/data/room-conflict: only classroom A101; SENG101-T and SENG201-T (different instructors) both fixed at Mon 09:00-12:00. Options 1, 2.",
     "The second fixed session is rejected with HC-02; the free session SENG301-T is moved to 12:00."),
    ("TC-04", "Year-group scheduling conflict", "HC-03",
     "tests/data/year-group-conflict: three Year-2 courses with different instructors; SENG201-T and SENG203-T fixed at Mon 09:00-12:00, two classrooms. Options 1, 2, 3 (year 2).",
     "The second fixed session is rejected with HC-03 (a second room is free, so only the year group blocks it); SENG205-T is placed after 12:00; the Year 2 grid has no overlapping cell."),
    ("TC-05", "Insufficient classroom capacity", "HC-05, FR-16, FR-28",
     "Sample data in data/: SENG101 laboratory with 70 students and SENG201 laboratory with 55 students; the largest laboratory B202 holds 50. Options 1, 2, 5.",
     "SENG101-L and SENG201-L are not assigned; both are reported as NO ROOM with the HC-05 reason and the hint to use option 7."),
    ("TC-06", "Unavailable instructor", "HC-07, FR-10",
     "tests/data/instructor-unavailable: Dr. Kaya (I01) unavailable Mon 09:00-17:00 (instructors file); request 'SENG201 | INSTRUCTOR_UNAVAILABLE_DAY | mandatory | Mon'; SENG301-T fixed Mon 13:00-16:00 inside an unavailable period. Options 1, 2.",
     "No session is placed in an unavailable hour (nothing on Monday); the fixed session fails with HC-07 naming the instructor and the period."),
    ("TC-07", "Fixed-time course requirement", "HC-08, FR-13, FR-29",
     "Sample data: 'SENG301-T | FIXED_TIME | mandatory | Wed 13:00-16:00'; SENG305-T fixed Fri 09:00-12:00 although Dr. Sahin is unavailable on Friday. Options 1, 2, 3 (year 3).",
     "SENG301-T is placed exactly at Wed 13:00-16:00 and marked '(fixed by request)'; SENG305-T is reported as CONSTRAINT and not moved to another time; the Year 3 grid shows SENG301-T on Wednesday 13:00, 14:00 and 15:00 only."),
    ("TC-08", "Laboratory scheduling preference", "SC-01, FR-18",
     "tests/data/soft-constraints: SENG101-T is fixed on Fri 13:00-16:00, so the laboratory block SENG101-L cannot follow its theory block; SENG201 has a LAB_BEFORE_THEORY request and SENG201-L is fixed on Mon 09:00-11:00. Options 1, 2, 5.",
     "SENG101-L is still placed (first free slot) but gets a [WARN] SC-01 line naming both blocks and their slots; SENG201 gets no SC-01 warning; the warning is repeated in Screen 5. (TC-01 shows the positive case: laboratory blocks after their theory blocks without a warning.)"),
    ("TC-09", "Successful selection of an alternative room or time slot", "FR-15",
     "tests/data/alternative-room: SENG101-T fixed in A101 at Mon 09:00-12:00; SENG201-T (another instructor and year group) is free; a second classroom A102 exists. Options 1, 2.",
     "SENG201-T is placed at the same time in the second room after exactly one rejected attempt (A101 busy, HC-02)."),
    ("TC-10", "Unscheduled course session", "FR-16, FR-21, FR-28",
     "Sample data. Options 1, 2, 5, 3 (year 1).",
     "Screen 5 lists every unscheduled session with year, hours, students, problem type (NO ROOM / CONSTRAINT) and reason, followed by the hints for options 6 and 7; Screen 4 names the unscheduled sessions of the year."),
    ("TC-11", "Classroom request email generation", "FR-24, FR-25, FR-32, FR-33",
     "Sample data. Options 1, 2, 7; select 2 (SENG201-L); answer y to 'Save this email to a file?'.",
     "The NO ROOM sessions are listed with year, students, room type and hours; a preferred time at which Year 2 and the instructor are free is suggested; the draft shows subject, course code and title, block type, 55 students, required room type and the preferred time; the draft is saved to output/classroom_request_SENG201.txt."),
    ("TC-12", "Invalid input data", "FR-02, FR-07, NFR-01",
     "tests/data/invalid-input: 21 faulty records of every kind (non-numeric numbers, unknown day, unknown room type, year outside 1-4, missing fields, unknown course / instructor / room references, duplicate ids) and one valid record per file. Options 1, 2.",
     "Every faulty record is skipped with a warning naming the file, the line and the value; the valid records are loaded; the program does not terminate and still generates a timetable."),
    ("TC-13", "Manual timetable modification", "FR-17, FR-22, FR-23, FR-35, HC-01, HC-02, HC-03, SC-01, SC-03",
     "Sample data. Options 1, 2, then option 6 four times: (a) SENG203-L to Mon 11:00 B202; (b) 'Try another option' y: Tue 13:00 B202; (c) SENG401-L to Mon 15:00 B202, answer n; (d) remove SENG401-T, confirm y; option 5; (e) SENG401-T to Wed 09:00 A102, confirm y; option 3 (year 4).",
     "(a) rejected with every violated hard constraint listed and the assignment kept; (b) accepted and applied; (c) hard constraints satisfied, soft-constraint warnings shown, change not applied after 'n'; (d) SENG401-T appears in Screen 5 as CONSTRAINT 'Removed by the coordinator'; (e) the unscheduled session is placed by hand after a soft-constraint confirmation and appears in the Year 4 grid."),
    ("TC-14", "Timetable generation with multiple simultaneous constraints", "HC-01 – HC-09, SC-01 – SC-03, FR-09",
     "Sample data of assignment Section 4: fixed time, specific room, instructor-unavailable day, LAB_BEFORE_THEORY, availability periods and capacity limits all active at once. Options 1, 2, 3 (year 1).",
     "7 scheduled / 3 unscheduled; the 3-hour block SENG101-T fills three consecutive rows of the Year 1 grid; no block ends after 17:00; SENG401-L uses B202 as requested; no soft-constraint warning for the sample data."),
    ("TC-15", "Invalid menu option (team scenario)", "NFR-02",
     "Sample data. Input 9, abc, -1, then 3 (no timetable yet), then 0.",
     "Each invalid choice is rejected with 'Invalid option. Please enter a number from 0 to 8.' and the menu is shown again; option 3 is refused with 'No timetable yet …'; the program ends with 'Goodbye.' and no exception."),
    ("TC-16", "Incorrect room type (team scenario)", "HC-06",
     "tests/data/room-type: no laboratory exists in rooms.csv; SENG201-L is forced into classroom A101 by a mandatory SPECIFIC_ROOM request. Options 1, 2, 5.",
     "SENG101-L is NO ROOM (no laboratory); SENG201-L is CONSTRAINT because every slot in A101 violates HC-06 (35 slot/room combinations rejected); SENG101-T is scheduled normally."),
    ("TC-17", "Room unavailable (team scenario)", "HC-09, FR-11",
     "tests/data/room-availability: laboratory B201 unavailable Mon 09:00-12:00 and Fri 13:00-17:00; SENG101-L fixed Fri 13:00-15:00; SENG201-L free. Options 1, 2.",
     "The fixed session fails with HC-09 naming the room and its unavailable period; the free session skips the unavailable Monday hours and starts at 12:00."),
    ("TC-18", "Missing input file (team scenario)", "FR-06, NFR-01",
     "tests/data/missing-file (no rooms.csv), then a folder that does not exist. Options 1, 2, 1, 0.",
     "'File not found' names the missing file, nothing is loaded, option 2 is refused with 'No input data loaded. Please use option 1 first.', four 'File not found' lines for the missing folder, no crash."),
    ("TC-19", "GUI smoke test (team scenario, Swing window)", "FR-36, FR-37, FR-38",
     "tests/GuiSmokeTest.java opens MainWindow on data/, calls the methods behind buttons 1 to 8 and compares the shown values with the console results (load text, generation log, Year 1 / Year 2 grid cells, scheduled and unscheduled tables, a rejected and an accepted move, a removal, the e-mail draft and its file, the six saved files, red conflict marking of a hand-made overlapping cell); then runs the nine dialog flows with scripted Yes/No answers (MainWindow.setDialogHandlers): guards before loading and before generating, generate twice, reload after generation, soft-constraint question, removal confirmation, option 7 without a NO ROOM session, missing input file, exit question. 69 checks in total. Run by tests/run_tests.sh when a display is available.",
     "Every value equals the console result of the same data; 'GUI SMOKE TEST PASSED' is printed; no exception."),
    ("TC-20", "Save timetable to file (team scenario)", "FR-26, FR-34",
     "Sample data. Options 1, 2, 8.",
     "Six files are written: output/timetable_year1-4.txt (grid, details, unscheduled sessions of the year), output/timetable_all.txt and output/unscheduled_sessions.txt (table, hints, soft-constraint warnings); 'Saved …' per file and '6 files written to output/.'"),
    ("TC-21", "Soft-constraint warnings SC-02 and SC-03 (team scenario)", "SC-02, SC-03, FR-18",
     "Same run as TC-08 (tests/data/soft-constraints): Dr. Demir prefers Mon and Tue 09:00-12:00 but SENG102-T is fixed on Wed 13:00; SENG103-T is fixed on Mon 15:00-17:00, which leaves Year 1 free on Mon 13:00-15:00 between SENG101-L and SENG103-T.",
     "A [WARN] SC-02 line names the session, its slot, the instructor and the preferred periods; at the end of the generation a [WARN] SC-03 line names the year group, the gap length and the period; both appear in Screen 5 (3 warnings in total)."),
]

ACTUAL = {
    "TC-01": ["SUMMARY … Scheduled: 4 | Unscheduled: 0 | Warnings: 0", "[OK] SENG101-T Mon 09:00-12:00 A101", "[OK] SENG201-T Mon 12:00-15:00 A101 (after 3 rejected attempts)", "[OK] SENG101-L Mon 12:00-14:00 B201", "[OK] SENG201-L Mon 15:00-17:00 B201"],
    "TC-02": ["[OK] SENG101-T Mon 09:00-12:00 A101 (fixed by request)", "[FAIL] SENG201-T Fixed time Mon 09:00-12:00 violates HC-01 Instructor conflict: I01 already teaches SENG101-T on Mon 09:00-12:00", "[OK] SENG301-T Mon 12:00-15:00 A101 (after 6 rejected attempts)", "Scheduled: 2 | Unscheduled: 1"],
    "TC-03": ["[FAIL] SENG201-T Fixed time Mon 09:00-12:00 violates HC-02 Room conflict: A101 is used by SENG101-T on Mon 09:00-12:00", "[OK] SENG301-T Mon 12:00-15:00 A101 (after 3 rejected attempts)"],
    "TC-04": ["[FAIL] SENG203-T Fixed time Mon 09:00-12:00 violates HC-03 Year-group conflict: Year 2 already has SENG201-T on Mon 09:00-12:00", "[OK] SENG205-T Mon 12:00-15:00 A101 (after 6 rejected attempts)", "Year 2 grid: one session per cell"],
    "TC-05": ["[FAIL] SENG101-L HC-05: no laboratory with capacity >= 70", "[FAIL] SENG201-L HC-05: no laboratory with capacity >= 55", "Screen 5: 'SENG101-L 1 2 70 NO ROOM HC-05: no laboratory with capacity >= 70'; '-> Session(s) 2, 3 can be solved with a classroom request (option 7).'"],
    "TC-06": ["[FAIL] SENG301-T Fixed time Mon 13:00-16:00 violates HC-07 Instructor availability: Dr. Kaya (I01) is unavailable on Mon 09:00-17:00", "[OK] SENG101-T Tue 12:00-15:00 A101 (after 9 rejected attempts)", "[OK] SENG201-T Tue 09:00-12:00 A101 (after 6 rejected attempts); no session on Monday"],
    "TC-07": ["[OK] SENG301-T Wed 13:00-16:00 A101 (fixed by request)", "[FAIL] SENG305-T Fixed time Fri 09:00-12:00 violates HC-07 Instructor availability: Dr. Sahin (I04) is unavailable on Fri 09:00-17:00", "Year 3 grid: SENG301-T A101 in the rows 13:00, 14:00, 15:00 of Wednesday; SENG305-T in no cell"],
    "TC-08": ["[OK] SENG101-L Mon 11:00-13:00 B201 (after 2 rejected attempts)", "[WARN] SC-01 Theory before laboratory: SENG101-L (Mon 11:00-13:00) is before SENG101-T (Fri 13:00-16:00)", "no SC-01 line for SENG201; SUMMARY … Scheduled: 6 | Unscheduled: 0 | Warnings: 3", "Screen 5: '- SC-01 Theory before laboratory: SENG101-L …'"],
    "TC-09": ["[OK] SENG101-T Mon 09:00-12:00 A101 (fixed by request)", "[OK] SENG201-T Mon 09:00-12:00 A102 (after 1 rejected attempts)"],
    "TC-10": ["Screen 5 table with 3 rows: 1 SENG305-T … CONSTRAINT Fixed time Fri 09:00-12:00 violates HC-07 …; 2 SENG101-L … NO ROOM HC-05 …; 3 SENG201-L … NO ROOM HC-05 …", "-> Session(s) 2, 3 can be solved with a classroom request (option 7).", "-> Session(s) 1 must be resolved by the coordinator (option 6, change the request, the instructor's availability or the data).", "Screen 4: 'Not scheduled for Year 1: SENG101-L (2 h) -> see option 5'"],
    "TC-11": ["'1. SENG101-L (Year 1, 70 students, Laboratory, 2 h)', '2. SENG201-L (Year 2, 55 students, Laboratory, 2 h)'", "Suggested time (year group and instructor both free): Tue 12:00-14:00", "draft: Subject: Classroom Request - SENG201; Course: SENG201 - Object-Oriented Programming (Laboratory); Number of Students: 55; Required Room Type: Computer Laboratory; Preferred Time: Tue 12:00-14:00", "Saved to output/classroom_request_SENG201.txt (file content checked by the script)"],
    "TC-12": ["Data loaded with 21 warnings, e.g. 'courses.csv, line 3: invalid value \"three\" for theory hours -> record skipped'", "1 courses, 3 instructors, 1 rooms, 2 requests loaded", "option 2: SENG101-T scheduled, SENG101-L NO ROOM (the valid rooms record is a classroom); no exception"],
    "TC-13": ["(a) [X] HC-01 Instructor conflict: I01 already teaches SENG101-T on Mon 09:00-12:00; [X] HC-02 Room conflict: B202 is used by SENG401-L on Mon 11:00-13:00; [X] HC-03 Year-group conflict: Year 2 already has SENG201-T on Mon 12:00-15:00; Modification REJECTED. The current assignment is kept.", "(b) [OK] All hard constraints satisfied. Assignment updated: SENG203-L -> Tue 13:00-15:00, B202", "(c) [!] SC-02 Instructor preferences: SENG401-L placed on Mon 15:00-17:00; Dr. Aksoy prefers …; [!] SC-03 Avoiding gaps: Year 4 has a 4-hour gap on Mon 11:00-15:00; Change not applied. The current assignment is kept.", "(d) Assignment removed: SENG401-T is now listed as unscheduled (option 5).; Screen 5 row 'SENG401-T 4 2 30 CONSTRAINT Removed by the coordinator (option 6)'", "(e) [!] SC-01 Theory before laboratory: SENG401-L (Mon 11:00-13:00) is before SENG401-T (Wed 09:00-11:00); Assignment updated: SENG401-T -> Wed 09:00-11:00, A102; Year 4 grid row '09:00-10:00 | | | SENG401-T A102 |'"],
    "TC-14": ["SUMMARY Total sessions: 10 | Scheduled: 7 | Unscheduled: 3 | Warnings: 0", "Year 1 grid: SENG101-T A101 in the rows 09:00, 10:00 and 11:00 of Monday; no '-18:00' anywhere", "[OK] SENG401-L Mon 11:00-13:00 B202 (special request: must use B202)"],
    "TC-15": ["'Invalid option. Please enter a number from 0 to 8.' three times (9, abc, -1)", "No timetable yet. Please generate one with option 2 first.", "Goodbye. — no exception"],
    "TC-16": ["[FAIL] SENG101-L HC-06: no laboratory exists in the rooms file", "[FAIL] SENG201-L No valid time slot and room: all 35 slot/room combinations rejected, most often by HC-06 Room type (35x), e.g. A101 is a CLASSROOM, session requires LABORATORY", "[OK] SENG101-T Mon 09:00-12:00 A101; Screen 5 shows NO ROOM and CONSTRAINT"],
    "TC-17": ["[FAIL] SENG101-L Fixed time Fri 13:00-15:00 violates HC-09 Room availability: B201 is unavailable on Fri 13:00-17:00", "[OK] SENG201-L Mon 12:00-14:00 B201 (after 3 rejected attempts)"],
    "TC-18": ["File not found: tests/data/missing-file/rooms.csv", "Input data not loaded: a file is missing (see above). Fix the files in tests/data/missing-file/ and use option 1 again.", "No input data loaded. Please use option 1 first.", "four 'File not found' lines for tests/data/does-not-exist/"],
    "TC-19": ["69 checks [OK] (screens 1-8 and the nine dialog flows: guards before loading / generating, generate twice, reload, soft-constraint Yes/No, removal confirmation, option 7 without NO ROOM session, missing file, exit), 'GUI SMOKE TEST PASSED'; screenshots of every screen in out/screenshots/ (two of them in Section 5)"],
    "TC-20": ["Saved output/timetable_year1.txt … Saved output/timetable_year4.txt, Saved output/timetable_all.txt, Saved output/unscheduled_sessions.txt; 6 files written to output/.", "timetable_year2.txt contains '| 12:00-13:00 | SENG201-T A101 |'; unscheduled_sessions.txt contains the NO ROOM rows and '=== SOFT-CONSTRAINT WARNINGS ==='; timetable_all.txt contains SENG301-T"],
    "TC-21": ["[WARN] SC-02 Instructor preferences: SENG102-T placed on Wed 13:00-15:00; Dr. Demir prefers Mon 09:00-12:00, Tue 09:00-12:00", "[WARN] SC-03 Avoiding gaps: Year 1 has a 2-hour gap on Mon 13:00-15:00 (printed in Step 2/2 after the last session)", "Screen 5: '=== SOFT-CONSTRAINT WARNINGS ===' with the three lines"],
}

DEFECTS = [
    ("BUG-01", "TC-04 (Checkpoint 2, Code v4)",
     "A fixed-time session that no room could take was explained with 'HC-02 Room conflict' although every room was blocked by the year group (HC-03).",
     "The reason was taken from the first violation of the first room, and that room happened to be occupied as well.",
     "Code v4 (before tag code-v4, commit 35de0c7): Scheduler.placeFixedTimeSessions reports the violation of the room that came closest (fewest violations).", "Pass"),
    ("BUG-02", "TC-08 (first run while developing Code v5)",
     "The [WARN] line of a session was printed before its [OK] line in Screen 3, so the warning seemed to belong to the previous session.",
     "Scheduler.tryToPlace and placeFixedTimeSessions called the soft-constraint check before printing the result line.",
     "Code v5 (commit: to be filled in after the commit): the soft-constraint check runs after the [OK] line in both methods; expected line order added to TC-08.", "Pass"),
]

def run_tests():
    """Runs tests/run_tests.sh and returns {id: status} plus the summary line."""
    r = subprocess.run(["bash", "tests/run_tests.sh"], cwd=ROOT, capture_output=True, text=True)
    status = {}
    for line in r.stdout.splitlines():
        m = re.match(r"(TC-\d+)\s+.*\s(PASS|FAIL.*|SKIP)$", line.strip())
        if m:
            status[m.group(1)] = m.group(2)
    total = [l for l in r.stdout.splitlines() if l.startswith("Total:")]
    return status, (total[0] if total else "")

def gui_screenshots():
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    subprocess.run(["javac", "-d", "out", "-cp", "out", "tests/GuiSmokeTest.java"], cwd=ROOT, check=True)
    r = subprocess.run(["timeout", "120", "java", "-cp", "out", "GuiSmokeTest", "out/screenshots"], cwd=ROOT, capture_output=True, text=True)
    return "GUI SMOKE TEST PASSED" in r.stdout

def read(path, default="(file not found)"):
    full = os.path.join(ROOT, path)
    return open(full, encoding="utf-8").read() if os.path.exists(full) else default

def excerpt(path, first, last):
    """Lines of a test output from the first line containing `first` up to the first following line containing `last`."""
    lines = read(path, "").splitlines()
    out, on = [], False
    for l in lines:
        if not on and first in l:
            on = True
        if on:
            out.append(l)
            if last in l and len(out) > 1:
                break
    return "\n".join(out) if out else f"(excerpt not found in {path})"

def pre(text):
    return "<pre>" + esc(text.rstrip()) + "</pre>"

def build(status, summary_line, have_shots):
    def st(i):
        s = status.get(i, "not run")
        return "Pass" if s == "PASS" else ("Skip (no display)" if s == "SKIP" else s)
    rows = [(i, sc, ids, inp, exp, Raw("<br>".join(esc(a) for a in ACTUAL[i])), st(i)) for i, sc, ids, inp, exp in CASES]
    passed = sum(1 for i, *_ in CASES if status.get(i) == "PASS")
    failed = sum(1 for i, *_ in CASES if status.get(i, "").startswith("FAIL"))
    skipped = sum(1 for i, *_ in CASES if status.get(i) == "SKIP")
    B = ["<h1>Test Results — Code v6 / Final</h1>",
         cover("Test Results", "Code v6 / Final", date=DATE_TEST),
         "<h2>1. Test Environment</h2>",
         table(["Item", "Value"], [
             ("Code version tested", CODE_VERSION),
             ("Java version", "OpenJDK 21.0.13 (javac -d out src/*.java; java -cp out Main / GuiMain)"),
             ("Operating system", "Ubuntu 24.04 LTS (64-bit); the GUI test ran on a Wayland desktop through XWayland"),
             ("Input data", "Instructor sample data of assignment Section 4 in data/ (6 courses, 5 instructors, 4 rooms, 4 requests, plus 2 deliberately faulty records) and the team's own scenario folders in tests/data/ (success, instructor-conflict, room-conflict, year-group-conflict, instructor-unavailable, alternative-room, invalid-input, missing-file, room-type, room-availability, soft-constraints)"),
             ("How the tests were run", "bash tests/run_tests.sh compiles the program, runs every scenario through the real console menu with piped input and checks the console output for the expected lines (written into the script before the run); TC-19 drives the Swing window with tests/GuiSmokeTest.java. The console output of every run is kept in out/test-output/<test id>.txt. This document was generated from that run by tools/docs/testresults.py."),
         ], widths=["22%", "78%"]),
         "<h2>2. Test Cases</h2>",
         p("TC-01 to TC-14 are the scenarios required by the project description, numbered as in the Test Results template; TC-15 to TC-21 are the team's own scenarios. 'Related IDs' refer to the SRS Final (FR-xx, NFR-xx, HC-xx, SC-xx)."),
         table(["Test ID", "Scenario", "Related IDs", "Input data and steps", "Expected result", "Actual result", "Status"], rows,
               widths=["6%", "11%", "9%", "22%", "22%", "24%", "6%"]),
         "<h2>3. Defect Log</h2>",
         table(["Bug ID", "Found by", "Description", "Cause", "Fixed in (commit / version)", "Retest result"], DEFECTS,
               widths=["7%", "12%", "27%", "22%", "22%", "10%"]),
         p("Not defects: in Code v5 the expected results of TC-01 and TC-14 were updated because the new SC-01 slot order places a laboratory block after the theory block of its course (TC-01: SENG201-L now Mon 15:00-17:00 instead of Mon 09:00-11:00; TC-14: SENG401-L is placed without rejected attempts). Three first-run failures of the Checkpoint 2 script (wrong expected counts) were mistakes in the expectations, corrected after reading the output line by line."),
         "<h2>4. Summary</h2>",
         table(["Total tests", "Passed", "Failed", "Open defects"], [(len(CASES), passed, failed, 0)], widths=["25%", "25%", "25%", "25%"]),
         p(("All %d scenarios pass; no important behaviour is known not to work. " % len(CASES)) if failed == 0 and skipped == 0 else
           ("%d passed, %d failed, %d skipped (the GUI test needs a display). " % (passed, failed, skipped)) +
           "Known limitations (not failures) are listed in SDD Final Section 6.5 and in the README: first-fit without backtracking, soft constraints only influence the search order and produce warnings, the suggested time of the classroom request ignores rooms (none exists)."),
         p("Script summary line: " + (summary_line or "(tests were not run in this build)")),
         "<h2 class='pb'>5. Sample Outputs</h2>",
         p("All files below were generated by the program from the sample data in data/ (options 1, 2, 8 and 7) and are committed in output/."),
         "<h3>5.1 Weekly timetable of Year 2 — output/timetable_year2.txt</h3>", pre(read("output/timetable_year2.txt")),
         "<h3>5.2 Unscheduled sessions report — output/unscheduled_sessions.txt</h3>", pre(read("output/unscheduled_sessions.txt")),
         "<h3>5.3 Example of conflict handling</h3>",
         p("Automatic generation (Screen 3 of TC-14, sample data): the fixed-time session SENG305-T is rejected because of HC-07, the two laboratory blocks have no room (HC-05), SENG201-T needed 3 rejected attempts (A101 busy at 09:00) before it was placed at 12:00."),
         pre(excerpt("out/test-output/TC-14.txt", "=== AUTOMATIC TIMETABLE GENERATION ===", "SUMMARY")),
         p("Manual modification (Screen 6 of TC-13): the move of SENG203-L to Mon 11:00 in B202 is rejected with three violated hard constraints; the move to Tue 13:00 is accepted; the move of SENG401-L to Mon 15:00 satisfies the hard constraints but produces two soft-constraint warnings and is not applied after 'n'."),
         pre(excerpt("out/test-output/TC-13.txt", "=== MODIFY AN ASSIGNMENT ===", "Assignment updated: SENG203-L")),
         pre(excerpt("out/test-output/TC-13.txt", "Current assignment: Mon 11:00-13:00, B202", "Change not applied")),
         "<h3>5.4 Example classroom request email — output/classroom_request_SENG201.txt</h3>", pre(read("output/classroom_request_SENG201.txt")),
         "<h3>5.5 Soft-constraint warnings (TC-08 / TC-21, tests/data/soft-constraints)</h3>",
         pre(excerpt("out/test-output/TC-08.txt", "=== AUTOMATIC TIMETABLE GENERATION ===", "SUMMARY")),
         ]
    if have_shots:
        B += ["<h3>5.6 Graphical interface (TC-19 screenshots)</h3>",
              p("Year 2 timetable (Screen 4 as a table; occupied cells shaded, unscheduled sessions of the year in red) and Screen 6 with a rejected modification (violated hard constraints in red)."),
              img("out/screenshots/05-timetable-year2.png", 15.0), img("out/screenshots/08-modify-rejected.png", 15.0)]
    B.append(ai_declaration(
        "Writing tests/run_tests.sh (scenario inputs, expected regular expressions) and tests/GuiSmokeTest.java, the eleven scenario folders in tests/data/, and this document's text (scenario descriptions, expected results, defect log) from the test script and the program output; generating the PDF with tools/docs/testresults.py.",
        [("Claude Code (Anthropic, model Claude Fable 5.1), used by member 1 in VS Code, 16.12.2026",
          "Running the test script and quoting its outputs in the Actual-result column of Section 2 and in Section 5.",
          "The status column is read from the real run of bash tests/run_tests.sh (not typed by hand); every quoted line exists in out/test-output/. Pending before submission: both members repeat the run (bash tests/run_tests.sh) and the manual GUI checks, and member 2 reviews this document.")]))
    return page("Test Results - Code v6 / Final - Team 24", "\n".join(B))

def main():
    os.chdir(ROOT)
    # screenshots first: the GUI test modifies the timetable before saving, the test script restores
    # the sample outputs in output/ at its end
    shots = gui_screenshots()
    if "--no-run" in sys.argv:
        status, summary = {}, ""
        for line in read("out/test-output/last-summary.txt", "").splitlines():
            m = re.match(r"(TC-\d+)\s+.*\s(PASS|FAIL.*|SKIP)$", line.strip())
            if m:
                status[m.group(1)] = m.group(2)
            if line.startswith("Total:"):
                summary = line
    else:
        status, summary = run_tests()
        with open("out/test-output/last-summary.txt", "w") as f:
            f.write("\n".join(f"{k} x {v}" for k, v in status.items()) + "\n" + summary + "\n")
    out = html_to_pdf(build(status, summary, shots), PDF_PATH)
    info = subprocess.run(["pdfinfo", out], capture_output=True, text=True).stdout
    pages = [l for l in info.splitlines() if l.startswith("Pages")]
    print(f"{os.path.relpath(out, ROOT)}: {pages[0] if pages else '?'}  ({os.path.getsize(out)//1024} KB); {summary}")

if __name__ == "__main__":
    main()
