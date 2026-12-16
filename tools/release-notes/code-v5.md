# Code v5 — Soft constraints, manual timetable modification, Swing GUI

**Team:** Team 24 · **Tag:** `code-v5` · **Commit:** `9db3aaf` (the same commit carries both tags) · **Date:** 16.12.2026

> **History note (accurate):** the Code v5 and Code v6 work (soft constraints, manual modification, classroom request e-mail, file output and the Swing window) was developed in one working session on 16.12.2026, after the Code v4 commit of 03.12.2026, and committed as one commit. The tags `code-v5` and `code-v6` therefore point to the same commit; the two release notes describe which part of that commit belongs to which planned version. No earlier intermediate state existed in the repository.

## Implemented in this version
| Requirement / constraint | What works now | Menu option / screen |
| --- | --- | --- |
| SC-01, SC-02, FR-18, FR-30 | `Scheduler.candidateSlots` sorts the slots by points (+4 preferred fixed time, +2 after the theory block of the course, +1 preferred period of the instructor); after each placement `SoftConstraintChecker.checkSession` prints `[WARN] SC-01 …` / `[WARN] SC-02 …` lines and stores them in the timetable | Option 2, Screen 3; option 5, Screen 5 |
| SC-03 | `SoftConstraintChecker.checkGaps`: a gap of two or more free hours between two sessions of a year group on one day gives `[WARN] SC-03 Avoiding gaps: Year n has a k-hour gap on …` at the end of the generation and after every manual change | Options 2, 5, 6 |
| FR-17, FR-22, FR-23, FR-35 | `AssignmentEditor`: move a session to a new day, time and room (same `ConstraintChecker.checkAll` as the automatic scheduling, violations listed as `[X]` lines and the change rejected), soft-constraint warnings shown with "Apply the change anyway? (y/n)", remove an assignment (the session appears in Screen 5 as CONSTRAINT "Removed by the coordinator"), place an unscheduled session by hand | Option 6, Screen 6 |
| FR-36, FR-37, FR-38 | Swing window (`java -cp out GuiMain`) with the same options as the console menu; weekly grid as a `JTable`, conflicts in red, confirmation and error dialogs | GUI |

Options 7 and 8 are completed in Code v6.

## Changes since the previous version
- Classes added: `SoftConstraintChecker`, `AssignmentEditor`; GUI: `GuiMain`, `MainWindow`, `TimetablePanel`, `TimetableTableModel`, `ModifyPanel`, `ConsoleCapture`
- Classes or methods changed: `Scheduler` (`softChecker`, slot points in `candidateSlots`, `theoryBlockToFollow`, `checkSoftConstraints`, `checkGaps`), `Timetable` (`findUnscheduled`, `removeUnscheduled`, `getAllSessions`, `setWarnings`), `ConsoleMenu` (option 6, `readSlot`, `readRoom`; Screen 2/3 texts moved to `ReportWriter.printLoadSummary` / `printGenerationSummary`), `Day.getFullName`
- Bugs fixed: BUG-02 — the `[WARN]` line was printed before the `[OK]` line of the same session (found while running the soft-constraints dataset, TC-08)
- Tests: `tests/data/soft-constraints` (TC-08, TC-21), TC-13 (manual modification), TC-15 (invalid menu option), GUI smoke test `tests/GuiSmokeTest.java` (TC-19); the script now uses the numbering of the Test Results template. TC-01 and TC-14 expectations updated because laboratory blocks now follow their theory block (intended SC-01 behaviour).

## How to run and what to try
1. `javac -d out src/*.java` then `java -cp out Main tests/data/soft-constraints`
2. Type `1`, `2`, `5`: three warnings (SC-02 for SENG102-T, SC-01 for SENG101-L, SC-03 for Year 1 on Monday).
3. `java -cp out Main`, then `1`, `2`, `6`, `SENG203-L`, `1`, `Mon`, `11:00`, `B202`: rejected with HC-01, HC-02, HC-03; `y`, `Tue`, `13:00`, `B202`: applied. `java -cp out GuiMain` shows the same in the window (button 6).

## Design changes
- [ ] No change to the class diagram or flowchart
- [x] Changed: two new logic classes, six GUI classes, new `Scheduler` / `Timetable` / `ConsoleMenu` methods; flowchart elements 4, 9 and 11 name the soft-constraint steps → SDD Final (class diagram v3, flowchart v3)

## Known issues
- No open defects. Options 7 (classroom request e-mail) and 8 (save to file) are still the Code v4 stubs in this version; completed in Code v6.

## Contributions
| Member | Work in this version | Number of commits |
| --- | --- | --- |
| İbrahim Can Tamursoylu (x1nboots) | SoftConstraintChecker, AssignmentEditor, Scheduler changes, option 6, Swing GUI, tests (with AI assistance, declared in docs/checkpoints/Checkpoint-3-Notes.md and in the SDD/SRS Final) | 3 (9db3aaf code, 524721d documents, one hash-fill commit; the same commits as Code v6) |
| [Member 2 name] | [to be completed] | [fill in] |

## Plan for the next version
- Code v6: option 7 (e-mail draft with suggested time, save to file), option 8 (six output files), GUI screens for options 7 and 8, Test-Results.pdf, final SRS/SDD.
