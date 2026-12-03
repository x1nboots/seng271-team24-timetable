# Code v4 — Input file processing and working core scheduling (Checkpoint 2)

**Team:** Team 24 · **Tag:** `code-v4` · **Commit:** [fill in after committing] · **Date:** 03.12.2026

## Implemented in this version
| Requirement / constraint | What works now | Menu option / screen |
| --- | --- | --- |
| FR-01 – FR-08, FR-10, FR-11, FR-27 | `DataLoader` reads courses.csv, rooms.csv (CSV) and instructors.txt, constraints.txt (TXT); faulty records are skipped with `file, line n: problem -> record skipped`; a missing file is reported; per-file lines, warnings and a summary | Option 1, Screen 2 |
| FR-09, FR-12 – FR-17, FR-28 – FR-31 | `Scheduler.generate`: fixed-time sessions first, then first-fit over slots (Mon 09:00 → Fri) and rooms (smallest suitable first); `[OK]`/`[FAIL]` line per session, attempt counter, summary; NO ROOM / CONSTRAINT classification; regeneration replaces the timetable | Option 2, Screen 3 |
| HC-01 – HC-09 | All nine checks in `ConstraintChecker`, each with the SRS §4.1 message; special requests FIXED_TIME (mandatory and preferred), SPECIFIC_ROOM, INSTRUCTOR_UNAVAILABLE_DAY handled | Options 2, 5 |
| FR-19, FR-20, FR-21 | Year-group grid with details and unscheduled sessions; all scheduled sessions; unscheduled report with problem type, reason and hints | Options 3, 4, 5 (Screens 4, 5) |
| NFR-01, NFR-02 | No termination on invalid data or invalid menu input | all |

Options 6, 7, 8 still print which code version implements them (v5, v6). Soft-constraint warnings (SC-01 – SC-04) are planned for Code v5; SC-02 already influences the slot order.

## Changes since the previous version
- Classes added: none (the 20 classes of the SDD v2 diagram are unchanged; `tools/diagrams/check_consistency.py` reports CONSISTENT)
- Classes or methods changed: `DataLoader` (all four load methods + private helpers), `ConstraintChecker` (all nine checks), `Scheduler` (all search methods, result lines, private helpers `findSpecificRoomRequest`, `noRoomReason`, `fail`), `ConsoleMenu` (Screen 2/3 output, `dataFolder`, reload clears the timetable), `Main` (optional data folder argument), `ReportWriter.printUnscheduled` (header, hints)
- Bugs fixed: fixed-time failure reason named the wrong constraint when the first room was also occupied (found by TC-04, fixed before tagging)
- Added: `tests/run_tests.sh` and `tests/data/<scenario>/` (nine datasets), `docs/checkpoints/Checkpoint-2-Report.md`, `Checkpoint-2-Demo-Notes.md`

## How to run and what to try
1. `javac -d out src/*.java` then `java -cp out Main`
2. Type `1`, `2`, `3`, `2`, `5`, `0`
3. You should see: 6 courses / 5 instructors / 4 rooms / 4 requests loaded with 2 warnings; 7 of 10 sessions scheduled (SENG301-T fixed Wed 13:00, SENG305-T fails with HC-07, SENG101-L and SENG201-L NO ROOM); the Year 2 grid; the unscheduled table. `bash tests/run_tests.sh` runs 14 scenarios (all PASS).

## Design changes
- [x] No change to the class diagram or flowchart
- [ ] Changed: SDD §6.1 wording only — fixed-time sessions are processed in course order (as in the §6.3 pseudocode), not in constraints.txt order → SDD Final

## Known issues
- No open defects. Limitations: first-fit without backtracking; soft-constraint warnings, manual modification, e-mail and file output not yet implemented (see Checkpoint 2 Report §6).

## Contributions
| Member | Work in this version | Number of commits |
| --- | --- | --- |
| İbrahim Can Tamursoylu (x1nboots) | DataLoader, ConstraintChecker, Scheduler, menu output, test datasets and runner, Checkpoint 2 report (with AI assistance, declared in the report) | [fill in] |
| [Member 2 name] | [to be completed] | [fill in] |

## Plan for the next version
- Code v5: soft-constraint warnings (`checkSoftConstraints`, `[WARN]` lines), option 6 manual modify/remove with the same `checkAll`, SC-01 slot ordering.
