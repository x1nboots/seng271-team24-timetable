# Checkpoint 3 — Demonstration Script and Expected Questions (Team 24)

Working notes for the live demonstration (about 5 minutes) and the questions the instructor is likely to ask. Written on 16.12.2026 for the Final release; both members should rehearse it with the real program. The algorithm questions of Checkpoint 2 (`Checkpoint-2-Demo-Notes.md`) still apply.

## 1. Five-minute script

Preparation: terminal in the repository root, `javac -d out src/*.java` done, `output/` visible in a file browser.

| Min | Step | Say | What appears |
| --- | --- | --- | --- |
| 0:00 | `java -cp out GuiMain`, button **1** | "The program reads four files in two formats, CSV and TXT. Faulty lines are skipped with a warning that names file, line and value." | Screen 2 text: 6 courses, 5 instructors, 4 rooms, 4 requests, 2 warnings |
| 0:40 | Button **2** | "Fixed-time requests are placed first, then every remaining session gets the first slot and room that satisfy all nine hard constraints. Red lines are failures with the violated constraint." | Screen 3: SENG301-T fixed on Wednesday; SENG305-T fails with HC-07; SENG101-L and SENG201-L have no laboratory large enough (HC-05); summary 7 / 3 / 0 warnings |
| 1:30 | Button **3**, year 2 | "This is the weekly grid of one year group: Monday to Friday, 09:00 to 17:00, three-hour block in three consecutive rows. Unscheduled sessions of the year are listed in red." | Grid with SENG201-T, SENG203-T, SENG203-L; red line for SENG201-L |
| 2:00 | Button **6**: SENG203-L, Monday, 11:00, B202, *Check and apply* | "Manual changes run exactly the same checks as the automatic scheduler. This move violates three constraints, so it is rejected and nothing changes." | Three red `[X]` lines (HC-01, HC-02, HC-03), "Modification REJECTED" |
| 2:30 | Same session, Tuesday, 13:00, B202, *Check and apply* | "A valid move is applied; the grid and the status bar are updated." | "Assignment updated: SENG203-L -> Tue 13:00-15:00, B202" |
| 2:50 | SENG401-L, Monday, 15:00, B202, *Check and apply* → answer **No** | "Soft constraints never block a change. Here the hard constraints pass, but the instructor's preferred time and a four-hour gap for Year 4 are reported, and the coordinator decides." | `[!] SC-02 …`, `[!] SC-03 …`, dialog "Apply the change anyway?" |
| 3:30 | Button **7**, select SENG201-L, *Save this email to a file* | "For a session that has no suitable room at all, the program distinguishes this from other problems and writes the classroom request to the Student Affairs Office with a time at which the year group and the instructor are free." | Draft with course, 55 students, Computer Laboratory, preferred time; "Saved to output/classroom_request_SENG201.txt" |
| 4:10 | Button **8** | "All results can be saved: one timetable per year group, the list of all sessions and the unscheduled report with the warnings." | "6 files written to output/." — open `output/timetable_year2.txt` |
| 4:30 | Terminal: `java -cp out Main tests/data/soft-constraints`, type `1`, `2`, `5` | "The same classes run behind the console menu. This dataset shows the three soft-constraint warnings: laboratory before theory, instructor preference, and a gap." | `[WARN] SC-02 …`, `[WARN] SC-01 …`, `[WARN] SC-03 …`; Screen 5 lists them |
| 4:50 | Close | "The 21 test scenarios in tests/run_tests.sh and the Test Results document cover everything shown." | – |

If time is short, skip the SENG401-L step (2:50) and the console step (4:30).

## 2. Code v5 and Code v6 in simple terms

**Code v5 — soft constraints and manual modification**

- *Hard vs. soft.* A hard constraint (HC-01 … HC-09) can forbid an assignment; the class `ConstraintChecker` answers "is this slot and room allowed?". A soft constraint (SC-01 … SC-03) can only produce a warning; the new class `SoftConstraintChecker` answers "is there anything to warn about?". Keeping them in two classes makes the difference visible in the code.
- *How preferences influence the search.* `Scheduler.candidateSlots` still lists all slots Monday 09:00 → Friday, but gives points: +4 if the slot is the one a preferred fixed-time request asked for, +2 if a laboratory block would start after the theory block of its course (SC-01), +1 if the instructor prefers the slot (SC-02). The list is sorted by points, ties keep the Monday-first order. The first slot and room that pass all hard constraints win. So a preference changes the *order of trying*, never what is allowed. Example: SENG401-L is now tried right after SENG401-T on Monday.
- *Warnings.* After every successful placement the soft checker looks at that session: is the laboratory before the theory (SC-01)? Is it outside the instructor's preferred periods or outside a preferred fixed time (SC-02)? The texts are printed as `[WARN]` lines under the `[OK]` line and kept in the timetable, so option 5 can list them. At the end of the generation, `checkGaps` looks at every year group and day: two or more free hours between two sessions of that year group is a gap (SC-03). Gaps are judged at the end because a day is only complete then.
- *Why no second search for fewer warnings?* The assignment says a basic approach is sufficient and no scoring or optimization is required; one first-fit pass with an ordered list stays explainable, and the warnings tell the coordinator where to act.
- *Manual modification (option 6).* The new class `AssignmentEditor` is used by the console and the window. To check a move it temporarily takes the session out of the timetable (otherwise the session would conflict with its own old slot), runs the same `ConstraintChecker.checkAll`, and puts the old assignment back. Any violation: the change is rejected and the violated constraints are listed. No violation: the soft checker is asked about the new position and the coordinator confirms or cancels. Remove: the assignment is cleared and the session is listed as unscheduled with the reason "Removed by the coordinator"; it can later be placed by hand with the same form.

**Code v6 — classroom request and file output**

- *Classroom request (option 7).* Only sessions with a NO ROOM problem are offered, because only a missing room can be solved by the Student Affairs Office; other problems (instructor unavailable, year-group overlap) are the coordinator's job. `Scheduler.suggestTime` proposes the first slot at which the year group and the instructor are free (rooms are not checked, since no suitable room exists by definition). `ReportWriter.buildClassroomRequestEmail` fills the text of Screen 7; the coordinator sees it and decides whether to save it to `output/classroom_request_<COURSE>.txt`.
- *File output (option 8).* `ReportWriter` has one `build…` method per text; `print…` writes it to the screen and `write…`/`saveAll` to a file. Therefore the file is identical to what option 3, 4 or 5 shows. Six files are written: four year-group timetables, all sessions, and the unscheduled report with the warnings.
- *GUI.* `GuiMain` opens `MainWindow`; its buttons call the same methods as the console menu. The screens for options 6 and 7 are small forms (`ModifyPanel`, `ClassroomRequestPanel`) that call `AssignmentEditor`, `Scheduler` and `ReportWriter`. No scheduling rule exists twice.

## 3. Likely questions and short answers

| Question | Answer |
| --- | --- |
| In what order are sessions processed? | First every session with a mandatory fixed time, in course order. Then the rest: longest block first, then most students, then course code. Big, hard-to-place blocks go first. |
| How do you pick a slot and a room? | Slots Monday 09:00 → Friday 16:00 where the block ends by 17:00, sorted by preference points; rooms of the right type with enough capacity, smallest first. The first pair that passes all nine checks is taken. |
| What happens on a conflict? | The pair is rejected; next room, then next slot. The number of rejected attempts is shown. If everything is rejected the session is recorded as unscheduled with the most frequent violation as reason. |
| Why can a session stay unscheduled although a timetable exists? | First-fit never moves a placed session (no backtracking). The report says why it failed; it does not claim that no timetable exists. The coordinator can fix it with option 6. |
| Difference between NO ROOM and CONSTRAINT? | NO ROOM: no room of the needed type with enough capacity exists at all → classroom request (option 7). CONSTRAINT: a room exists, but time conflicts, availability or a fixed time prevent the assignment → coordinator (option 6, data). |
| How are soft constraints "considered"? | Twice: as points in the slot order before the search, and as warnings after the placement (plus the gap check at the end). They never block an assignment; a manual change asks for confirmation. |
| What exactly is a gap (SC-03)? | Two or more free hours between two sessions of the same year group on the same day. Free time before the first or after the last session is not a gap. The threshold is the constant `GAP_HOURS`. |
| Why is the session detached before a manual check? | Otherwise moving SENG203-L one hour later would conflict with SENG203-L itself (same instructor, room and year group). Detaching, checking and restoring reuses the same nine checks without a special case. |
| How do you handle a mandatory request that cannot be satisfied? | It is never moved silently: the session is reported as CONSTRAINT with the violated rule (FR-29). Example: SENG305-T fixed on Friday while Dr. Sahin is unavailable on Friday. |
| What does the input validation catch? | Missing files, non-numeric values, wrong field counts, unknown day or room type, year outside 1–4, references to unknown courses, instructors or rooms, duplicate ids. Each gives a warning with file, line and value; the program continues (TC-12, TC-18). |
| How did you test? | 21 scenarios in `tests/run_tests.sh`: each runs the real menu with piped input on a prepared data folder and checks the output lines; expected results were written first. TC-19 drives the window. Results and sample outputs are in Test-Results.pdf. |
| Is the class diagram consistent with the code? | Yes: `tools/diagrams/check_consistency.py` parses `src/` and compares every class, attribute and method with the diagram model (29 classes, CONSISTENT). |
| Which parts were made with AI assistance and how were they checked? | Declared in the AI-Use table of every document and in `Checkpoint-3-Notes.md`: Claude Code was used by member 1 for the Code v5/v6 implementation, tests and documents; the checks run were the test script, screenshots, the consistency script and the byte-identity of the older documents. Review by both members is listed as pending until it has been done. |
| Where is the contribution of member 2? | [To be answered truthfully by the team: member 2's commits, reviews and tasks. Placeholders in the documents must be replaced before the submission.] |

## 4. Things to have open during the demonstration

- `data/constraints.txt` (to show the four request types) and `tests/data/soft-constraints/constraints.txt`.
- `src/SoftConstraintChecker.java` (short, readable), `src/AssignmentEditor.java` (`checkMove` with detach/restore), `src/Scheduler.java` (`candidateSlots` points).
- `docs/design/class-diagram-v3.png`, `docs/design/scheduling-flowchart-v3.png`, `docs/testing/Test-Results.pdf` Section 2.
