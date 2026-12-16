# Code v6 — Classroom request e-mail, file output, manual testing

**Team:** Team 24 · **Tag:** `code-v6` · **Commit:** `9db3aaf` (the same commit carries both tags) · **Date:** 16.12.2026

> **History note (accurate):** the Code v5 and Code v6 work (soft constraints, manual modification, classroom request e-mail, file output and the Swing window) was developed in one working session on 16.12.2026, after the Code v4 commit of 03.12.2026, and committed as one commit. The tags `code-v5` and `code-v6` therefore point to the same commit; the two release notes describe which part of that commit belongs to which planned version. No earlier intermediate state existed in the repository.

## Implemented in this version
| Requirement / constraint | What works now | Menu option / screen |
| --- | --- | --- |
| FR-24, FR-32, FR-33 | Option 7 lists the NO ROOM sessions (`Timetable.getNoRoomSessions`, `ReportWriter.noRoomSummary`), suggests a time at which the year group and the instructor are free (`Scheduler.suggestTime`) and shows the e-mail draft (`ReportWriter.buildClassroomRequestEmail`) | Option 7, Screen 7 |
| FR-25 | "Save this email to a file? (y/n)" writes `output/classroom_request_<COURSE>.txt` (`ReportWriter.saveText`, `classroomRequestPath`) | Option 7 |
| FR-26, FR-34 | Option 8 writes `output/timetable_year1-4.txt`, `output/timetable_all.txt` and `output/unscheduled_sessions.txt` (with the soft-constraint warnings) through `ReportWriter.saveAll`; the file texts are built by the same `build…` methods as the screens | Option 8 |
| FR-36 | GUI screens for options 7 (`ClassroomRequestPanel`) and 8 (file list) | GUI |
| Testing | `docs/testing/Test-Results.pdf` (21 scenarios, all PASS) generated from the real run by `tools/docs/testresults.py`; sample outputs committed in `output/` | – |

## Changes since the previous version
- Classes added: `ClassroomRequestPanel` (GUI)
- Classes or methods changed: `ReportWriter` (`buildTimetable`, `buildAllScheduled`, `buildUnscheduled`, `buildWarnings`, `writeAllScheduled`, `noRoomSummary`, `classroomRequestPath`, `saveAll`; `saveText`, `writeTimetable`, `writeUnscheduledReport` implemented), `Timetable.getNoRoomSessions`, `Scheduler.suggestTime`, `ConsoleMenu` (options 7 and 8), `MainWindow` (options 7 and 8)
- Bugs fixed: none found by the Code v6 tests
- Tests: TC-11 (e-mail and file), TC-20 (six output files); `tests/run_tests.sh` regenerates the sample outputs in `output/` at the end; `.gitignore` no longer ignores `output/*.txt`

## How to run and what to try
1. `javac -d out src/*.java` then `java -cp out Main`
2. Type `1`, `2`, `7`, `2`, `y`: the draft for SENG201-L with "Preferred Time: Tue 12:00-14:00", saved to `output/classroom_request_SENG201.txt`; then `8`: "6 files written to output/."
3. `bash tests/run_tests.sh`: 21 scenarios PASS (TC-19 needs a display); `java -cp out GuiMain`, buttons 7 and 8 show the same results.

## Design changes
- [ ] No change to the class diagram or flowchart
- [x] Changed: `ClassroomRequestPanel` added, `ReportWriter` methods → SDD Final (class diagram v3; flowchart unchanged since Code v5)

## Known issues
- No open defects. Limitations: first-fit without backtracking; soft constraints influence the order and produce warnings only; the suggested time of the request does not check rooms (none exists for a NO ROOM session).

## Contributions
| Member | Work in this version | Number of commits |
| --- | --- | --- |
| İbrahim Can Tamursoylu (x1nboots) | Options 7 and 8 in both interfaces, ReportWriter file output, test scenarios TC-11/TC-20, Test-Results.pdf generator (with AI assistance, declared in docs/checkpoints/Checkpoint-3-Notes.md) | 3 (9db3aaf code, 524721d documents, one hash-fill commit; the same commits as Code v5) |
| [Member 2 name] | [to be completed] | [fill in] |

## Plan for the next version
- Final: SRS-final.pdf, SDD-final.pdf, README, tag `final`; member 2 review of all Code v5/v6 changes.
