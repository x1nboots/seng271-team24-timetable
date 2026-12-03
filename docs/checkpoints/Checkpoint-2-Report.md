# Checkpoint 2 Report — Code v4

| Field | Value |
| --- | --- |
| Project | Department Course Timetable Management System |
| Course | SENG 271 |
| Team number | Team 24 |
| Member 1 | İbrahim Can Tamursoylu · x1nboots |
| Member 2 | [Name Surname] · [GitHub username] (to be added) |
| Repository | https://github.com/x1nboots/seng271-team24-timetable |
| Code version | Code v4 (tag `code-v4`, commit: to be filled in after the commit) |
| Previous version | Code v1 (tag `code-v1`, commit 296fb80) |
| Documents | SRS v2, SDD v2 (unchanged; the Final versions are updated for Checkpoint 3) |
| Date | 03.12.2026 |

## 1. Implemented Features

Checkpoint 2 (assignment §8.2) asks for input file processing, object management, a working basic scheduling algorithm, conflict detection, room type and capacity checks, timetable display and unscheduled-session reporting. Status of the menu (Screen 1):

| Menu option | Status in Code v4 | Requirements | Class.method |
| --- | --- | --- | --- |
| 1. Load input data | **Implemented.** Reads `courses.csv`, `rooms.csv` (CSV) and `instructors.txt`, `constraints.txt` (TXT); creates Course, Instructor, Room, SpecialRequest and TimeSlot objects; one line per file, warnings and a summary (Screen 2). | FR-01 – FR-08, FR-10, FR-11, FR-27, NFR-01 | `ConsoleMenu.loadData` → `DataLoader.loadAll` |
| 2. Generate timetable automatically | **Implemented.** Two-step first-fit algorithm with all nine hard-constraint checks; one `[OK]`/`[FAIL]` line per session and a summary (Screen 3). Regenerating replaces the previous timetable. | FR-09, FR-12 – FR-17, FR-28 – FR-31 | `ConsoleMenu.generateTimetable` → `Scheduler.generate` |
| 3. View timetable by year group | **Implemented.** Day × hour grid with session id and room, session details (title, instructor, day, time, room) and the unscheduled sessions of that year (Screen 4). | FR-19 | `ReportWriter.printTimetable` |
| 4. View all scheduled sessions | **Implemented.** | FR-20 | `ReportWriter.printAllScheduled` |
| 5. View unscheduled sessions and warnings | **Implemented.** Session, year, hours, students, problem type NO ROOM / CONSTRAINT, reason, and a hint which sessions need a classroom request (Screen 5). The soft-constraint warning list exists but is still empty (see §6). | FR-16, FR-21, FR-28 | `ReportWriter.printUnscheduled`, `printWarnings` |
| 6. Modify / remove an assignment | Not implemented (planned for Code v5); the option says so. `Timetable.remove`, `Session.assign` and `ConstraintChecker.checkAll` that it will use exist. | FR-22, FR-23, FR-35 | – |
| 7. Generate classroom request email | Not implemented (planned for Code v6); the e-mail text builder `ReportWriter.buildClassroomRequestEmail` exists since Code v1. | FR-24, FR-25, FR-32, FR-33 | – |
| 8. Save timetable to file | Not implemented (planned for Code v6). | FR-26, FR-34 | – |
| 0. Exit | Implemented. | NFR-02 | – |

Input handling (Screen 2, FR-02, FR-06, FR-07): a record with a wrong field count, a non-numeric number, a year outside 1–4, zero hours, an unknown instructor, room type, day or request type, a duplicate identifier, or a reference to an unknown course or room is skipped with the warning `file, line n: problem -> record skipped / request ignored`. An invalid period (`Sun 09:00-10:00`, `Mon 08:00-10:00`) is ignored while the instructor or room is still loaded. A missing file produces `File not found: <path>` and the data store stays unloaded; the program never terminates on bad data. Sample run with the data in `data/`:

```
=== LOAD INPUT DATA ===
Reading data/courses.csv ........ 6 courses loaded
Reading data/instructors.txt .... 5 instructors loaded
Reading data/rooms.csv .......... 4 rooms loaded
Reading data/constraints.txt .... 4 requests loaded (3 mandatory, 1 preferred)

WARNINGS:
  courses.csv, line 8: invalid value "three" for theory hours -> record skipped
  constraints.txt, line 10: course "SENG499" not found -> request ignored

Data loaded with 2 warnings.
```

## 2. Improvements since Checkpoint 1

Code v1 was the skeleton of the 20 classes of the SDD v2 class diagram with a running menu. Code v4 fills in the method bodies that were marked "planned"; the class diagram did not change (`tools/diagrams/check_consistency.py` still reports CONSISTENT for all 20 classes).

| Class | Code v1 | Code v4 |
| --- | --- | --- |
| `DataLoader` | four stubs returning false | `loadInstructors`, `loadRooms`, `loadCourses`, `loadRequests` read and validate the files (instructors and rooms first, so that courses and requests can be checked against them); helper methods `readLines`, `splitCsv`, `splitTxt`, `parsePeriod(s)`, `parseInt`, `skip` |
| `ConstraintChecker` | nine methods returning null | HC-01 … HC-09 implemented, each returning the message of SRS §4.1 |
| `Scheduler` | search methods returning empty lists | fixed-time phase, session ordering, candidate slots and rooms, first-fit search with attempt counting, NO ROOM / CONSTRAINT classification, `[OK]`/`[FAIL]` result lines; helpers `findSpecificRoomRequest`, `noRoomReason`, `fail` |
| `ConsoleMenu` | option 1 printed "not implemented" | Screen 2 output (per-file lines, warnings, summary); Screen 3 summary box; reloading clears the old timetable; optional data folder argument (`Main`) |
| `ReportWriter` | views existed | Screen 5 header row and the two hint lines (classroom request / coordinator); wider title column |
| `tests/` | – | `run_tests.sh` and nine test data folders for the scenarios of §5 |

Special requests: mandatory `FIXED_TIME` (placed first, HC-08), mandatory `SPECIFIC_ROOM` (only that room is tried), `INSTRUCTOR_UNAVAILABLE_DAY` (whole day added to the instructor's unavailable periods, checked as HC-07) and preferred `FIXED_TIME` (its slot is tried first) are handled. `LAB_BEFORE_THEORY` is loaded and will be used by the SC-01 warning in Code v5.

Git: Code v2 and Code v3 were not tagged as separate releases; the work of the three versions (input processing, initial algorithm, working core) is delivered together as Code v4. This is stated here rather than back-dated.

## 3. Scheduling Algorithm (SDD v2 §6, implemented in `Scheduler`)

| Question | Answer (as implemented) |
| --- | --- |
| In what order are sessions processed? | **Step 1:** every session with a mandatory `FIXED_TIME` request, in the order of `courses.csv` (theory block before laboratory block). **Step 2:** the remaining sessions sorted by block length (longest first), then number of students (largest first), then course code. The hardest sessions get the first choice. |
| How are candidate time slots selected? | `candidateSlots`: every start hour Monday 09:00, 10:00, … Friday where the whole block ends by 17:00 (`start + length <= 17`), so HC-04 holds by construction. If the instructor has preferred periods, or the session has a preferred fixed time, those slots are moved to the front (SC-02); the order is otherwise unchanged. |
| How are suitable rooms selected? | `candidateRooms`: rooms whose type equals the session's required type and whose capacity ≥ students (`Room.isSuitableFor`), smallest first so big rooms stay free for big courses. A mandatory `SPECIFIC_ROOM` request reduces the list to that one room. An empty list means NO ROOM: the session is reported at once without trying any slot. |
| How are constraints checked? | For every (slot, room) pair `ConstraintChecker.checkAll` runs the nine methods HC-01 … HC-09 and returns the violation messages; the pair is accepted only if the list is empty. |
| How are conflicts handled? | A violation rejects the pair; the next room of the same slot is tried, then the next slot with the first room again. Rejected attempts are counted and shown in the `[OK]` line. Sessions already placed are never moved (no backtracking). |
| When is a session left unassigned? | (a) **NO ROOM**, immediately, when no room of the required type with enough capacity exists (reason `HC-05: no laboratory with capacity >= 70` or `HC-06: no laboratory exists`). (b) **CONSTRAINT**, when a fixed-time session violates a hard constraint at its requested time (`Fixed time Fri 09:00-12:00 violates HC-07 …`, the session is not moved), or when every slot × room pair was rejected (`all 35 slot/room combinations rejected, most often by HC-06 Room type (35x), e.g. …`). |

Sample run (Screen 3):

```
Step 1/2: Processing fixed-time requests...
  [OK]   SENG301-T Wed 13:00-16:00 A101    (fixed by request)
  [FAIL] SENG305-T Fixed time Fri 09:00-12:00 violates HC-07 Instructor availability: Dr. Sahin (I04) is unavailable on Fri 09:00-17:00
Step 2/2: Scheduling remaining sessions...
  [OK]   SENG101-T Mon 09:00-12:00 A101
  [OK]   SENG201-T Mon 12:00-15:00 A101    (after 3 rejected attempts)
  [OK]   SENG203-T Tue 09:00-12:00 A102    (after 12 rejected attempts)
  [FAIL] SENG101-L HC-05: no laboratory with capacity >= 70
  [FAIL] SENG201-L HC-05: no laboratory with capacity >= 55
  [OK]   SENG203-L Mon 15:00-17:00 B202    (after 6 rejected attempts)
  [OK]   SENG401-T Mon 09:00-11:00 A102
  [OK]   SENG401-L Mon 11:00-13:00 B202    (after 2 rejected attempts)    (special request: must use B202)

--------------------------------------------------
SUMMARY Total sessions: 10 | Scheduled: 7 | Unscheduled: 3 | Warnings: 0
--------------------------------------------------
```

Why the numbers are what they are: SENG201-T (Dr. Demir, unavailable Mon 09:00–12:00; 55 students, only A101 fits) is rejected at Mon 09:00, 10:00 and 11:00 (3 attempts) and lands at 12:00. SENG203-T (Dr. Kaya, who teaches SENG101-T Mon 09:00–12:00; Year 2, which has SENG201-T Mon 12:00–15:00) is rejected for 6 Monday starts × 2 rooms = 12 attempts and lands on Tuesday. SENG401-T is placed in the morning because Dr. Aksoy's preferred periods are tried first.

## 4. Hard Constraints

| ID | Constraint | Checked in | Message example (from the test runs) | Test |
| --- | --- | --- | --- | --- |
| HC-01 | Instructor conflict | `ConstraintChecker.checkInstructorConflict` (via `Timetable.getSessionsForInstructor`) | `HC-01 Instructor conflict: I01 already teaches SENG101-T on Mon 09:00-12:00` | TC-02 |
| HC-02 | Room conflict | `checkRoomConflict` (`Timetable.getSessionsForRoom`) | `HC-02 Room conflict: A101 is used by SENG101-T on Mon 09:00-12:00` | TC-03, TC-09 |
| HC-03 | Year-group conflict | `checkYearGroupConflict` (`Timetable.getSessionsForYear`) | `HC-03 Year-group conflict: Year 2 already has SENG201-T on Mon 09:00-12:00` | TC-04 |
| HC-04 | Working hours | `checkWorkingHours` (`TimeSlot.isWithinWorkingHours`); `candidateSlots` only generates valid starts | `HC-04 Working hours: … is outside Mon-Fri 09:00-17:00` | TC-14 (no block ends after 17:00) |
| HC-05 | Room capacity | `checkRoomCapacity`; `candidateRooms` (`Room.isSuitableFor`) | `HC-05: no laboratory with capacity >= 70` (NO ROOM) | TC-05 |
| HC-06 | Room type | `checkRoomType`; `candidateRooms` | `HC-06: no laboratory exists in the rooms file`; `HC-06 Room type: A101 is a CLASSROOM, session requires LABORATORY` | TC-06 |
| HC-07 | Instructor availability | `checkInstructorAvailability` (`Instructor.getUnavailableSlots`, incl. `INSTRUCTOR_UNAVAILABLE_DAY` requests) | `HC-07 Instructor availability: Dr. Sahin (I04) is unavailable on Fri 09:00-17:00` | TC-07, TC-08 |
| HC-08 | Fixed-time requirements | `Scheduler.placeFixedTimeSessions`; `checkFixedTime` | `Fixed time Fri 09:00-12:00 violates HC-07 …` (session not moved); `HC-08 Fixed time: SENG301-T must be on Wed 13:00-16:00` | TC-08 |
| HC-09 | Room availability | `checkRoomAvailability` (`Room.getUnavailableSlots`) | `HC-09 Room availability: B201 is unavailable on Fri 13:00-17:00` | TC-13 |

All nine are checked for every candidate assignment, in automatic generation now and in manual modification from Code v5 on (same `checkAll`).

## 5. Test Results

Environment: OpenJDK 21.0.13 on Ubuntu 24.04; `bash tests/run_tests.sh` compiles the program, runs each scenario through the real menu with piped input on the folders in `tests/data/` (or `data/` for the sample dataset) and checks the console output for the expected lines. Expected results were written into the script before running it. Console output of every run: `out/test-output/<test id>.txt`.

| Test | Scenario | Input data | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- | --- |
| TC-01 | Successful automatic assignment | `tests/data/success` (2 courses, enough rooms) | all 4 sessions scheduled in consecutive hours, nothing unscheduled | `Scheduled: 4 \| Unscheduled: 0`; SENG101-T Mon 09:00-12:00 A101, SENG201-L Mon 09:00-11:00 B201, SENG101-L Mon 12:00-14:00 B201, SENG201-T Mon 12:00-15:00 A101 | PASS |
| TC-02 | Instructor conflict (HC-01) | `instructor-conflict`: one instructor, two sessions fixed at Mon 09:00, one free | 2nd fixed session rejected with HC-01, not moved; free session placed after the busy hours | `[FAIL] SENG201-T … violates HC-01 Instructor conflict: I01 already teaches SENG101-T on Mon 09:00-12:00`; `[OK] SENG301-T Mon 12:00-15:00 A101 (after 6 rejected attempts)` | PASS |
| TC-03 | Room conflict (HC-02) | `room-conflict`: one classroom, two sessions fixed at Mon 09:00 | 2nd fixed session rejected with HC-02; free session moved to 12:00 | `[FAIL] SENG201-T … violates HC-02 Room conflict: A101 is used by SENG101-T …`; `[OK] SENG301-T Mon 12:00-15:00 A101 (after 3 rejected attempts)` | PASS |
| TC-04 | Year-group conflict (HC-03) | `year-group-conflict`: three Year-2 courses, two fixed at Mon 09:00 | 2nd fixed session rejected with HC-03; third session after 12:00 | `[FAIL] SENG203-T … violates HC-03 Year-group conflict: Year 2 already has SENG201-T …`; `[OK] SENG205-T Mon 12:00-15:00 … (after 6 rejected attempts)` | PASS (after fix, see defect 1) |
| TC-05 | Insufficient capacity (HC-05) | sample `data/` (SENG101-L 70, SENG201-L 55 students; largest laboratory 50) | both laboratory blocks NO ROOM with the HC-05 reason; hint to use a classroom request | `[FAIL] SENG101-L HC-05: no laboratory with capacity >= 70`, same for SENG201-L (55); Screen 5 lists them as NO ROOM | PASS |
| TC-06 | Incorrect room type (HC-06) | `room-type`: no laboratory exists; SENG201-L forced into classroom A101 by `SPECIFIC_ROOM` | SENG101-L NO ROOM (no laboratory); SENG201-L CONSTRAINT with HC-06 after all 35 slots | `[FAIL] SENG101-L HC-06: no laboratory exists in the rooms file`; `[FAIL] SENG201-L … all 35 slot/room combinations rejected, most often by HC-06 Room type (35x) …` | PASS |
| TC-07 | Unavailable instructor (HC-07) | `instructor-unavailable`: periods in the file, an `INSTRUCTOR_UNAVAILABLE_DAY` request, a fixed time inside an unavailable period | no session in an unavailable hour; fixed session fails with HC-07 | `[OK] SENG101-T Tue 12:00-15:00 … (after 9 rejected attempts)`; `[OK] SENG201-T Tue 09:00-12:00 … (after 6 …)`, never on Monday; `[FAIL] SENG301-T Fixed time Mon 13:00-16:00 violates HC-07 … Dr. Kaya (I01) is unavailable on Mon 09:00-17:00` | PASS |
| TC-08 | Fixed-time requirement (HC-08) | sample `data/` | SENG301-T exactly at Wed 13:00-16:00; SENG305-T (Friday, instructor unavailable) reported, not moved | `[OK] SENG301-T Wed 13:00-16:00 A101 (fixed by request)`; `[FAIL] SENG305-T Fixed time Fri 09:00-12:00 violates HC-07 …`; SENG305-T appears nowhere in the grids | PASS |
| TC-09 | Alternative room / time slot | `alternative-room`: A101 fixed for SENG101-T at Mon 09:00; SENG201-T free | SENG201-T takes the second room at the same time | `[OK] SENG201-T Mon 09:00-12:00 A102 (after 1 rejected attempts)` | PASS |
| TC-10 | Unscheduled session report | sample `data/`, options 5 and 3 | Screen 5 with session, year, hours, students, NO ROOM / CONSTRAINT, reason, hints; Screen 4 lists the year's unscheduled sessions | table with 3 rows, `-> Session(s) 2, 3 can be solved with a classroom request`, `-> Session(s) 1 must be resolved by the coordinator`; `Not scheduled for Year 1: SENG101-L (2 h) -> see option 5` | PASS |
| TC-12 | Invalid input data | `invalid-input`: 21 faulty records of all kinds, one valid record per file | every faulty record skipped with file, line and value; valid records used; program continues | 21 warnings as expected (`courses.csv, line 3: invalid value "three" for theory hours -> record skipped`, …); `1 courses, 3 instructors, 1 rooms, 2 requests loaded`; timetable generated | PASS |
| TC-12b | Missing input file | `missing-file` (no rooms.csv), nonexistent folder | error naming the file, nothing loaded, option 2 refused, no crash | `File not found: tests/data/missing-file/rooms.csv`, `Input data not loaded …`, `No input data loaded. Please use option 1 first.` | PASS |
| TC-13 | Room unavailable (HC-09) | `room-availability`: B201 unavailable Mon 09:00-12:00 and Fri 13:00-17:00; SENG101-L fixed Fri 13:00 | fixed session fails with HC-09; free session skips the unavailable hours | `[FAIL] SENG101-L Fixed time Fri 13:00-15:00 violates HC-09 Room availability: B201 is unavailable on Fri 13:00-17:00`; `[OK] SENG201-L Mon 12:00-14:00 B201 (after 3 rejected attempts)` | PASS |
| TC-14 | Multiple simultaneous constraints, consecutive blocks | sample `data/` (all request types, availability periods and capacity limits at once) | 7 scheduled / 3 unscheduled; 3-hour block fills three consecutive grid rows; no block ends after 17:00 | as expected; SENG101-T occupies Mon 09:00, 10:00 and 11:00 in the Year 1 grid | PASS |

**Result: 14 of 14 scenarios pass.** TC-11 (classroom request e-mail) is not included because option 7 is planned for Code v6.

Additional verification: a scratch program (not part of the repository) loaded every dataset, generated the timetable and re-checked each scheduled session against all nine constraints with the session temporarily removed; no violation was found in any of the 10 datasets (24 scheduled sessions). Menu robustness was checked by hand: options 2–8 before loading, option 3 with `abc` and `7`, regeneration (option 2 twice) and reloading (option 1 after option 2, which clears the timetable) all behave as described.

Defects found while testing:

| # | Found by | Description | Cause | Fix |
| --- | --- | --- | --- | --- |
| 1 | TC-04 | A fixed-time session that no room could take was explained with `HC-02 Room conflict` although every room was blocked by the year group (HC-03). | The reason was the first violation of the first room; the first room also happened to be occupied. | `Scheduler.placeFixedTimeSessions` now reports the violation of the room with the fewest violations (the room that came closest). Retest: PASS. |
| – | TC-06, TC-10, TC-12 | First run failed because of errors in the test script, not the program: wrong expected count of slot combinations (7 instead of 7 × 5 days = 35), wrong expected warning total (20 instead of 21), menu input without option 3. | Counting mistakes while writing the expectations. | Expectations corrected after checking the actual output line by line. |

## 6. Known Limitations

- **First-fit without backtracking** (SDD v2 §6.5): a session placed early is never moved. A later session can stay unscheduled although swapping would give a valid timetable. The report explains why the search failed (most frequent violation); it does not claim that no valid timetable exists.
- **Soft constraints:** SC-01 (theory before laboratory), SC-03 (gaps) and SC-04 are not evaluated yet; SC-02 (instructor preferences) and a preferred fixed time only change the order in which slots are tried. The warnings list of Screen 5 is therefore still empty; the warnings are planned for Code v5. In the sample run SENG203-L (Monday) is placed before SENG203-T (Tuesday); the course has a `LAB_BEFORE_THEORY` request, so no SC-01 warning would be due here.
- **Options 6, 7, 8** (manual modification, classroom request e-mail, saving to file) are not implemented.
- **Fixed-time requests** must name a period whose length equals the block (e.g. 3 h for SENG301-T); a request without `-T`/`-L` is applied to the theory block if the course has one. Two mandatory fixed-time sessions that collide are reported; the algorithm does not decide which one should move (SRS FR-29: never silently moved).
- **Views show the instructor id** (I01); the name is shown in HC-07 messages. Course titles longer than 37 characters are not cut, so that column may misalign.
- **SRS/SDD:** the documents are still v2. The SDD v2 traceability table marks HC-01 … HC-09 as "planned"; the Final SDD (Week 13) will carry the implemented status and the small change in §6.1 (fixed-time sessions are processed in course order, as the SDD pseudocode shows, not in the order of `constraints.txt`).

## 7. Remaining Work for Checkpoint 3

| Version | Planned work | Requirements |
| --- | --- | --- |
| Code v5 | `Scheduler.checkSoftConstraints`: SC-01 (respecting `LAB_BEFORE_THEORY`), SC-02, SC-03 warnings and `[WARN]` lines; option 6 manual modify/remove with `checkAll` and confirmation on soft violations (Screen 6); SC-01 ordering of laboratory slots after the theory block | FR-18, FR-22, FR-23, FR-35; SC-01 – SC-04 |
| Code v6 | Option 7 classroom request e-mail (list NO ROOM sessions, suggest a time, show and save the draft); option 8 save timetables and the unscheduled report to `output/`; `docs/testing/Test-Results.pdf` from the `tests/` scenarios plus TC-11 and TC-13 (manual modification); sample outputs in `output/` | FR-24 – FR-26, FR-32 – FR-34 |
| Final | SRS Final and SDD Final consistent with the code (traceability status, §6.1 order, flowchart check), README, final tag and release, both members' commits | – |

## 8. Compiling and Running

```
javac -d out src/*.java
java -cp out Main                       # uses data/
java -cp out Main tests/data/room-type  # any other folder with the four files
bash tests/run_tests.sh                 # all Checkpoint 2 scenarios
python3 tools/diagrams/check_consistency.py   # class diagram vs. src/ (prints CONSISTENT)
```

Requirements: JDK 21 (developed with OpenJDK 21.0.13 on Ubuntu 24.04), no external libraries. The compiled classes go to `out/` (not committed).

## AI-Use Declaration

| Tool | Used for | How we checked the result |
| --- | --- | --- |
| Claude Code (Anthropic, model Claude Fable 5.1), used by member 1 in VS Code | Implementing the method bodies of `DataLoader`, `ConstraintChecker` and `Scheduler` and the Screen 2/3/5 output according to SRS v2, SDD v2 and the existing class skeleton; writing the test data folders, `tests/run_tests.sh`, this report and the demo notes. | The program was compiled and run on the sample data and on nine test datasets; the 14 scenarios of `tests/run_tests.sh` were written with their expected results before running and checked against the console output (one defect in the program and three errors in the test expectations were found and corrected, §5); every scheduled session was re-checked against HC-01 … HC-09 by a separate program; `tools/diagrams/check_consistency.py` reports CONSISTENT. Member 2 review: pending. |
