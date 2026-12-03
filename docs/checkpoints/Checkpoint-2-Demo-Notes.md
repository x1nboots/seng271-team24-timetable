# Checkpoint 2 — Demonstration Notes (3–5 minutes)

Before the session: `javac -d out src/*.java`, open a terminal in the repository root, have `data/courses.csv` and `data/constraints.txt` open in the editor to show the formats.

## Demo script

| Step | What to do | What to say (one or two sentences) |
| --- | --- | --- |
| 1. Startup (20 s) | `java -cp out Main` | "Code v4 of our console application. Same main menu as at Checkpoint 1, but options 1 to 5 now work." |
| 2. Load data (40 s) | Option `1` | "Four files in two formats: CSV for courses and rooms, TXT with `\|` for instructors and requests. One line per file, then the warnings: line 8 of courses.csv has `three` as theory hours, so that record is skipped, and the request for the unknown course SENG499 is ignored. The program never crashes on bad data." |
| 3. Generate (60 s) | Option `2` | "Two steps. Step 1 places the mandatory fixed-time sessions: SENG301-T gets exactly Wednesday 13:00. SENG305-T is fixed on Friday but Dr. Sahin is unavailable on Friday, so it fails with HC-07 and is *not* moved. Step 2 takes the remaining sessions, longest and largest first, and tries Monday 09:00 onwards with the smallest suitable room. `after 3 rejected attempts` means three slot/room pairs violated a hard constraint before a valid one was found. The two laboratory blocks with 70 and 55 students fail immediately: no laboratory is big enough, that is a NO ROOM problem." |
| 4. Year view (40 s) | Option `3`, year `2` | "The weekly grid of Year 2: SENG201-T Monday 12:00–15:00 because Dr. Demir is unavailable Monday morning and A101 is busy 09:00–12:00; SENG203-T Tuesday because Dr. Kaya teaches SENG101-T on Monday morning and Year 2 is busy at 12:00. No two Year-2 sessions overlap, every block is in consecutive hours. The unscheduled session of this year is listed below." |
| 5. Unscheduled (40 s) | Option `5` | "Problem types: NO ROOM for the two laboratories (a classroom request can solve them, option 7 in Code v6) and CONSTRAINT for SENG305-T, which the coordinator must resolve. The warnings list is for soft constraints, Code v5." |
| 6. Conflict demo (optional, 30 s) | `java -cp out Main tests/data/year-group-conflict`, options `1`, `2` | "A test dataset: two Year-2 courses both fixed at Monday 09:00. The second fails with HC-03 Year-group conflict; the third course is placed after 12:00. We have one such folder per constraint and `bash tests/run_tests.sh` runs all 14 scenarios." |
| 7. Close (10 s) | Option `0` | "Next: soft-constraint warnings and manual modification in Code v5, e-mail and file output in Code v6." |

## Likely instructor questions

1. **In what order are sessions processed?**
   First every session with a mandatory fixed-time request, in course order. Then the rest sorted by block length (longest first), then number of students (largest first), then course code. Hard-to-place sessions get the first choice of slots and rooms.

2. **How does the algorithm choose a time slot and a room?**
   `candidateSlots` lists every start hour from Monday 09:00 to Friday where the block still ends by 17:00; the instructor's preferred periods are moved to the front. `candidateRooms` lists the rooms of the right type with enough capacity, smallest first. The first (slot, room) pair that passes all nine hard-constraint checks is taken. It is first-fit: no backtracking, nothing already placed is moved.

3. **How are the hard constraints checked?**
   `ConstraintChecker.checkAll` calls one method per constraint, HC-01 to HC-09. Each returns null if the constraint holds or a message such as `HC-03 Year-group conflict: Year 2 already has SENG201-T on Mon 09:00-12:00`. The pair is accepted only if the list of messages is empty. Manual modification in Code v5 will call the same method.

4. **What happens when a conflict is detected?**
   The pair is rejected and the next room of the same slot is tried, then the next slot. The number of rejected pairs is shown as `(after n rejected attempts)`. If every pair is rejected, the session is recorded as unscheduled with the violation that occurred most often as the explanation.

5. **What is the difference between NO ROOM and CONSTRAINT?**
   NO ROOM: no room of the required type with enough capacity exists at all, so no slot is even tried; only these sessions lead to a classroom request. CONSTRAINT: suitable rooms exist but every combination was blocked by other constraints, or a mandatory fixed time violates a hard constraint. The distinction is required by assignment §3.10.

6. **Why is SENG305-T not simply moved to another day?**
   Its request is mandatory. Assignment §3.6 and our FR-29 say a mandatory request in conflict must be reported, not silently changed; moving it would hide the problem from the coordinator, who has to change the request or talk to the instructor.

7. **Which class does what? / What changed since Checkpoint 1?**
   `DataLoader` reads and validates the files into `DataStore`; `Course` splits itself into `Session` blocks; `Scheduler` runs the algorithm; `ConstraintChecker` checks HC-01 to HC-09; `Timetable` stores the assignments and answers "is this slot free for this instructor/room/year?"; `ReportWriter` prints the screens; `ConsoleMenu` ties it together. Since Checkpoint 1 we filled in the method bodies that were stubs (loader, checker, scheduler) and added the Screen 2, 3 and 5 output and the test scenarios; the class diagram did not change, and the consistency script still reports CONSISTENT.

8. **What are the limitations? Could a valid timetable exist although the program reports a failure?**
   Yes. First-fit without backtracking can occupy a slot or room that a later session needed; a different order might succeed. The program therefore reports *why* its search failed, not that no timetable exists. Other limits: blocks are never split, soft constraints only reorder candidates for now, and a session with a specific-room request is tried only in that room.

Extra questions to be ready for: "How do you handle a missing file?" (reported as `File not found`, nothing loaded, menu continues); "How did you test?" (14 scenarios with expected results written first, `tests/run_tests.sh`, plus a re-check of every scheduled session against all constraints); "Why read instructors before courses?" (so the loader can detect a course with an unknown instructor, FR-07).
