# Code v1 — Java project skeleton and main menu

**Team:** Team 24 · **Tag:** `code-v1` · **Commit:** [short hash of the tagged commit — fill in after tagging] · **Date:** [DD.MM.YYYY of the tag]

## Implemented in this version
| Requirement / constraint | What works now | Menu option / screen |
| --- | --- | --- |
| NFR-02 | Main menu (Screen 1) runs; an invalid option (`9`, `abc`, empty line) is rejected with a message and the menu is shown again; Ctrl+D ends the program cleanly | Screen 1 |
| FR-09 | `Course.createSessions()` splits a course into its T and L blocks | – |
| HC-04, HC-05, HC-06, HC-07, HC-09 (helpers only) | `TimeSlot.overlaps / isWithinWorkingHours`, `Room.isSuitableFor / isAvailable`, `Instructor.isAvailable` exist and were checked with a scratch test; the ConstraintChecker methods that will call them are declared but not implemented | – |
| FR-19, FR-20, FR-21 (views) | `ReportWriter.printTimetable` (grid of Screen 4), `printAllScheduled`, `printUnscheduled`, `printWarnings` exist; they show "no timetable yet" until Code v3 produces one | Options 3, 4, 5 |
| FR-24 (draft text) | `ReportWriter.buildClassroomRequestEmail` builds the e-mail text of Screen 7 | – (menu option 7 in Code v6) |

All other options print which code version implements them. Input files are not read yet (`DataLoader` methods are stubs) and `Scheduler.generate` places nothing.

## Changes since the previous version
- Classes added: all 20 (`Main`, `ConsoleMenu`, `DataLoader`, `DataStore`, `Scheduler`, `ConstraintChecker`, `ReportWriter`, `Course`, `Instructor`, `Room`, `Session`, `SpecialRequest`, `UnscheduledSession`, `Timetable`, `TimeSlot`, enums `Day`, `RoomType`, `SessionType`, `RequestType`, `ProblemType`)
- Classes or methods changed: – (first version)
- Bugs fixed: –

## How to run and what to try
1. `javac -d out src/*.java` then `java -cp out Main`
2. Type `9`, then `abc`, then `1`, then `2`, then `0`
3. You should see the main menu of Screen 1; the two invalid inputs are rejected; option 1 lists the four files it will read and says that file processing is planned for Code v2; option 2 asks you to load data first; `0` ends the program with "Goodbye."

## Design changes
- [x] No change to the class diagram or flowchart (SDD v2 was produced from this code; `tools/diagrams/check_consistency.py` reports CONSISTENT)
- [ ] Changed: –

## Known issues
- None logged. Limitation: no file reading and no scheduling in this version (planned for Code v2 and v3).

## Contributions
| Member | Work in this version | Number of commits |
| --- | --- | --- |
| İbrahim Can Tamursoylu (x1nboots) | Project structure, all 20 classes, sample data files, README, diagram and document generator scripts (with AI assistance, declared in the documents) | [fill in from `git shortlog -s`] |
| [Member 2 name] | [to be completed] | [fill in] |

## Plan for the next version
- Code v2: `DataLoader` reads and validates the four files (FR-01 – FR-08, FR-27), Screen 2 output, instructor–course links; first manual tests of invalid input (TC-12).
