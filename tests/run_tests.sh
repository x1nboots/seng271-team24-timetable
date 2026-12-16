#!/usr/bin/env bash
# Test scenarios of the Test Results template (TC-01 ... TC-14, numbered as in the template) plus the team's
# own scenarios TC-15 ... TC-21. docs/testing/Test-Results.pdf is generated from the results of this script.
# Compiles the program, runs it with piped menu input on a test data folder and checks the
# console output for the expected lines. Run from the repository root:  bash tests/run_tests.sh
# The console output of every scenario is kept in out/test-output/<test id>.txt.
cd "$(dirname "$0")/.." || exit 1
javac -d out src/*.java || { echo "COMPILE FAILED"; exit 1; }
mkdir -p out/test-output
pass=0; fail=0

# run <data folder> <menu input>  -> prints the console output
run() { printf '%b' "$2" | java -cp out Main "$1" 2>&1; }

# check <id> <scenario> <output file> <expected> <regex...>
# every regex must match a line of the output; a regex starting with '!' must NOT match any line
check() {
  local id="$1" scenario="$2" file="$3" expected="$4"; shift 4
  local ok=1 why=""
  for re in "$@"; do
    if [[ "$re" == !* ]]; then
      grep -q -E -- "${re:1}" "$file" && { ok=0; why="unexpected: ${re:1}"; }
    else
      grep -q -E -- "$re" "$file" || { ok=0; why="missing: $re"; }
    fi
  done
  if [[ $ok == 1 ]]; then pass=$((pass+1)); status="PASS"; else fail=$((fail+1)); status="FAIL ($why)"; fi
  printf '%-6s %-48s %-70s %s\n' "$id" "$scenario" "$expected" "$status"
}

printf '%-6s %-48s %-70s %s\n' "ID" "Scenario" "Expected result" "Status"
printf '%-6s %-48s %-70s %s\n' "----" "--------" "---------------" "------"

# TC-01 successful automatic assignment (all sessions placed)
f=out/test-output/TC-01.txt; run tests/data/success '1\n2\n4\n0\n' > $f
check TC-01 "Successful automatic assignment" $f "4 sessions scheduled, 0 unscheduled, consecutive hours, labs after theory" \
  'Scheduled: 4 \| Unscheduled: 0' '\[OK\]   SENG101-T Mon 09:00-12:00 A101$' '\[OK\]   SENG201-T Mon 12:00-15:00 A101' \
  '\[OK\]   SENG101-L Mon 12:00-14:00 B201' '\[OK\]   SENG201-L Mon 15:00-17:00 B201' '!\[FAIL\]' '!\[WARN\]'

# TC-02 instructor conflict HC-01
f=out/test-output/TC-02.txt; run tests/data/instructor-conflict '1\n2\n0\n' > $f
check TC-02 "Instructor scheduling conflict (HC-01)" $f "2nd fixed session rejected with HC-01; free session moved to 12:00" \
  '\[OK\]   SENG101-T Mon 09:00-12:00 A101    \(fixed by request\)' \
  '\[FAIL\] SENG201-T Fixed time Mon 09:00-12:00 violates HC-01 Instructor conflict: I01 already teaches SENG101-T on Mon 09:00-12:00' \
  '\[OK\]   SENG301-T Mon 12:00-15:00 A101    \(after 6 rejected attempts\)' 'Scheduled: 2 \| Unscheduled: 1'

# TC-03 room conflict HC-02
f=out/test-output/TC-03.txt; run tests/data/room-conflict '1\n2\n0\n' > $f
check TC-03 "Classroom scheduling conflict (HC-02)" $f "2nd fixed session rejected with HC-02; free session moved to 12:00" \
  '\[FAIL\] SENG201-T Fixed time Mon 09:00-12:00 violates HC-02 Room conflict: A101 is used by SENG101-T on Mon 09:00-12:00' \
  '\[OK\]   SENG301-T Mon 12:00-15:00 A101    \(after 3 rejected attempts\)' 'Scheduled: 2 \| Unscheduled: 1'

# TC-04 year-group conflict HC-03
f=out/test-output/TC-04.txt; run tests/data/year-group-conflict '1\n2\n3\n2\n0\n' > $f
check TC-04 "Year-group scheduling conflict (HC-03)" $f "2nd fixed session rejected with HC-03; year-2 grid has no overlap" \
  '\[FAIL\] SENG203-T Fixed time Mon 09:00-12:00 violates HC-03 Year-group conflict: Year 2 already has SENG201-T on Mon 09:00-12:00' \
  '\[OK\]   SENG205-T Mon 12:00-15:00 A10[12]    \(after 6 rejected attempts\)' 'Scheduled: 2 \| Unscheduled: 1'

# TC-05 insufficient capacity HC-05 (sample data: SENG101-L 70 and SENG201-L 55 students, largest laboratory 50)
f=out/test-output/TC-05.txt; run data '1\n2\n5\n0\n' > $f
check TC-05 "Insufficient classroom capacity (HC-05)" $f "SENG101-L / SENG201-L reported as NO ROOM with HC-05 reason" \
  '\[FAIL\] SENG101-L HC-05: no laboratory with capacity >= 70' '\[FAIL\] SENG201-L HC-05: no laboratory with capacity >= 55' \
  'SENG101-L  1      2     70        NO ROOM      HC-05: no laboratory with capacity >= 70' 'can be solved with a classroom request'

# TC-16 wrong room type HC-06 (team scenario)
f=out/test-output/TC-16.txt; run tests/data/room-type '1\n2\n5\n0\n' > $f
check TC-16 "Incorrect room type (HC-06)" $f "no laboratory -> NO ROOM; lab forced into classroom -> CONSTRAINT HC-06" \
  '\[FAIL\] SENG101-L HC-06: no laboratory exists in the rooms file' \
  '\[FAIL\] SENG201-L No valid time slot and room: all 35 slot/room combinations rejected, most often by HC-06 Room type \(35x\), e.g. A101 is a CLASSROOM, session requires LABORATORY' \
  '\[OK\]   SENG101-T Mon 09:00-12:00 A101$' 'NO ROOM' 'CONSTRAINT'

# TC-06 instructor unavailable HC-07 (instructors file, INSTRUCTOR_UNAVAILABLE_DAY request, fixed time in unavailable period)
f=out/test-output/TC-06.txt; run tests/data/instructor-unavailable '1\n2\n0\n' > $f
check TC-06 "Unavailable instructor (HC-07)" $f "sessions skip unavailable hours; fixed time in unavailable period fails" \
  '\[FAIL\] SENG301-T Fixed time Mon 13:00-16:00 violates HC-07 Instructor availability: Dr. Kaya \(I01\) is unavailable on Mon 09:00-17:00' \
  '\[OK\]   SENG101-T Tue 12:00-15:00 A101    \(after 9 rejected attempts\)' \
  '\[OK\]   SENG201-T Tue 09:00-12:00 A101    \(after 6 rejected attempts\)' '!SENG201-T Mon'

# TC-07 mandatory fixed-time request HC-08 (sample data)
f=out/test-output/TC-07.txt; run data '1\n2\n3\n3\n0\n' > $f
check TC-07 "Fixed-time course requirement (HC-08)" $f "SENG301-T at Wed 13:00-16:00; SENG305-T not moved, reported as CONSTRAINT" \
  '\[OK\]   SENG301-T Wed 13:00-16:00 A101    \(fixed by request\)' \
  '\[FAIL\] SENG305-T Fixed time Fri 09:00-12:00 violates HC-07 Instructor availability: Dr. Sahin \(I04\) is unavailable on Fri 09:00-17:00' \
  '!SENG305-T (Mon|Tue|Wed|Thu|Fri) [0-9]{2}:00-[0-9]{2}:00 A10' '\| 13:00-14:00 \|.*\| SENG301-T A101 \|'

# TC-09 alternative room / time slot (FR-15)
f=out/test-output/TC-09.txt; run tests/data/alternative-room '1\n2\n0\n' > $f
check TC-09 "Alternative room or time slot selected (FR-15)" $f "A101 busy at Mon 09:00 -> SENG201-T takes A102 after 1 rejected attempt" \
  '\[OK\]   SENG201-T Mon 09:00-12:00 A102    \(after 1 rejected attempts\)' 'Scheduled: 2 \| Unscheduled: 0'

# TC-10 unscheduled session report (sample data, Screen 5)
f=out/test-output/TC-10.txt; run data '1\n2\n5\n3\n1\n0\n' > $f
check TC-10 "Unscheduled course session report (FR-16, FR-21, FR-28)" $f "Screen 5 lists NO ROOM and CONSTRAINT sessions with year, hours, students, reason" \
  '=== UNSCHEDULED SESSIONS ===' 'SENG305-T  3      3     40        CONSTRAINT   Fixed time Fri 09:00-12:00 violates HC-07' \
  'SENG201-L  2      2     55        NO ROOM      HC-05: no laboratory with capacity >= 55' \
  '-> Session\(s\) 2, 3 can be solved with a classroom request' '-> Session\(s\) 1 must be resolved by the coordinator' \
  'Not scheduled for Year 1: SENG101-L \(2 h\) -> see option 5' '!Exception'

# TC-12 invalid input data (FR-02, FR-07, NFR-01) - faulty records are skipped with a warning, valid ones are used
f=out/test-output/TC-12.txt; run tests/data/invalid-input '1\n2\n0\n' > $f
check TC-12 "Invalid input data (FR-02, FR-07, NFR-01)" $f "faulty records skipped with file/line/value warnings; program continues and schedules" \
  '1 courses loaded' '3 instructors loaded' '1 rooms loaded' '2 requests loaded \(1 mandatory, 1 preferred\)' \
  'courses.csv, line 3: invalid value "three" for theory hours -> record skipped' \
  'courses.csv, line 4: year 5 is not between 1 and 4 -> record skipped' \
  'courses.csv, line 5: instructor "I99" not found -> record skipped' \
  'courses.csv, line 6: expected 8 fields, found 5 -> record skipped' \
  'courses.csv, line 7: theory and laboratory hours must be >= 0 and not both 0 -> record skipped' \
  'courses.csv, line 8: invalid room type "Garden" -> record skipped' \
  'courses.csv, line 9: duplicate course code "SENG101" -> record skipped' \
  'instructors.txt, line 3: invalid period "Sun 09:00-10:00" -> period ignored' \
  'instructors.txt, line 4: duplicate instructor id "I01" -> record skipped' \
  'instructors.txt, line 5: expected 4 fields, found 3 -> record skipped' \
  'instructors.txt, line 6: invalid period "Mon 08:00-10:00" -> period ignored' \
  'rooms.csv, line 3: invalid room type "Hall" -> record skipped' \
  'rooms.csv, line 4: invalid value "abc" for capacity -> record skipped' \
  'rooms.csv, line 5: capacity must be greater than 0 -> record skipped' \
  'rooms.csv, line 6: duplicate room id "A101" -> record skipped' \
  'constraints.txt, line 1: course "SENG999" not found -> request ignored' \
  'constraints.txt, line 2: third field must be mandatory or preferred, found "maybe" -> request ignored' \
  'constraints.txt, line 3: unknown request type "WHATEVER" -> request ignored' \
  'constraints.txt, line 4: room "Z999" not found -> request ignored' \
  'constraints.txt, line 5: period is 2 h but the block has 3 h -> request ignored' \
  'constraints.txt, line 6: invalid period "Sat 09:00-12:00" -> request ignored' \
  'Data loaded with 21 warnings\.' '\[OK\]   SENG101-T Tue 09:00-12:00 A101    \(fixed by request\)' \
  '\[FAIL\] SENG101-L HC-06: no laboratory exists in the rooms file' '!Exception'

# TC-18 missing file (FR-06) and missing folder (team scenario)
f=out/test-output/TC-18.txt; { run tests/data/missing-file '1\n2\n0\n'; run tests/data/does-not-exist '1\n0\n'; } > $f
check TC-18 "Missing input file (FR-06)" $f "'File not found' message, data not loaded, option 2 refused, no crash" \
  'File not found: tests/data/missing-file/rooms.csv' 'Input data not loaded' 'No input data loaded. Please use option 1 first.' \
  'File not found: tests/data/does-not-exist/courses.csv' 'Goodbye.' '!Exception'

# TC-14 multiple simultaneous constraints: the sample data (all nine constraints active at once); also consecutive multi-hour blocks
f=out/test-output/TC-14.txt; run data '1\n2\n3\n1\n3\n2\n3\n4\n0\n' > $f
check TC-14 "Sample dataset: multiple constraints, consecutive blocks" $f "7 scheduled / 3 unscheduled; 3-hour block fills 3 consecutive grid rows; nothing after 17:00" \
  'Scheduled: 7 \| Unscheduled: 3' '\| 09:00-10:00 \| SENG101-T A101 \|' '\| 10:00-11:00 \| SENG101-T A101 \|' '\| 11:00-12:00 \| SENG101-T A101 \|' \
  '\[OK\]   SENG203-L Mon 15:00-17:00 B202' '\[OK\]   SENG401-T Mon 09:00-11:00 A102$' \
  '\[OK\]   SENG401-L Mon 11:00-13:00 B202    \(special request: must use B202\)' 'Warnings: 0' '!SC-01' '!-18:00' '!Exception'

# TC-17 room availability HC-09 (team scenario)
f=out/test-output/TC-17.txt; run tests/data/room-availability '1\n2\n0\n' > $f
check TC-17 "Room unavailable (HC-09)" $f "fixed time in unavailable period fails; free session skips the unavailable hours" \
  '\[FAIL\] SENG101-L Fixed time Fri 13:00-15:00 violates HC-09 Room availability: B201 is unavailable on Fri 13:00-17:00' \
  '\[OK\]   SENG201-L Mon 12:00-14:00 B201    \(after 3 rejected attempts\)'

# TC-08 laboratory scheduling preference SC-01: the theory block is fixed on Friday afternoon, so the laboratory
# block cannot follow it and is placed on Monday with a warning; SENG201 has LAB_BEFORE_THEORY -> no warning
f=out/test-output/TC-08.txt; run tests/data/soft-constraints '1\n2\n5\n0\n' > $f
check TC-08 "Laboratory scheduling preference (SC-01)" $f "lab placed before its fixed theory block -> SC-01 warning; LAB_BEFORE_THEORY course without warning" \
  '\[OK\]   SENG101-L Mon 11:00-13:00 B201' \
  '\[WARN\] SC-01 Theory before laboratory: SENG101-L \(Mon 11:00-13:00\) is before SENG101-T \(Fri 13:00-16:00\)' \
  '!SC-01 Theory before laboratory: SENG201' '^- SC-01 Theory before laboratory: SENG101-L' 'Scheduled: 6 \| Unscheduled: 0 \| Warnings: 3'

# TC-21 instructor preference and gap warnings SC-02, SC-03 (same dataset); TC-14 shows that the sample data has no warnings
check TC-21 "Soft-constraint warnings SC-02, SC-03 (FR-18)" $f "fixed session outside the preferred periods -> SC-02; 2-hour gap of Year 1 on Monday -> SC-03" \
  '\[WARN\] SC-02 Instructor preferences: SENG102-T placed on Wed 13:00-15:00; Dr. Demir prefers Mon 09:00-12:00, Tue 09:00-12:00' \
  '\[WARN\] SC-03 Avoiding gaps: Year 1 has a 2-hour gap on Mon 13:00-15:00' '=== SOFT-CONSTRAINT WARNINGS ===' '^- SC-03 Avoiding gaps: Year 1'

# TC-11 classroom request e-mail (sample data): select SENG201-L, draft shown, saved to output/
rm -f output/classroom_request_SENG201.txt
f=out/test-output/TC-11.txt; run data '1\n2\n7\n2\ny\n0\n' > $f
check TC-11 "Classroom request email generation (FR-24, FR-25, FR-32, FR-33)" $f "NO ROOM sessions listed; draft with course, 55 students, laboratory, suggested time; file saved" \
  '1\. SENG101-L \(Year 1, 70 students, Laboratory, 2 h\)' '2\. SENG201-L \(Year 2, 55 students, Laboratory, 2 h\)' \
  'Suggested time \(year group and instructor both free\): Tue 12:00-14:00' 'Subject: Classroom Request - SENG201' \
  'Course: SENG201 - Object-Oriented Programming \(Laboratory\)' 'Number of Students: 55' 'Required Room Type: Computer Laboratory' \
  'Preferred Time: Tue 12:00-14:00' 'Saved to output/classroom_request_SENG201.txt'
grep -q 'Number of Students: 55' output/classroom_request_SENG201.txt || { echo "TC-11: file output/classroom_request_SENG201.txt not written"; fail=$((fail+1)); }

# TC-13 manual timetable modification (sample data, Screen 6): rejected move (HC-02), accepted move, soft-constraint
# confirmation refused (SC-03), removal, manual placement of the removed session, then the unscheduled list
f=out/test-output/TC-13.txt
run data '1\n2\n6\nSENG203-L\n1\nMon\n11:00\nB202\ny\nTue\n13:00\nB202\n6\nSENG401-L\n1\nMon\n15:00\nB202\nn\n6\nSENG401-T\n2\ny\n5\n6\nSENG401-T\n1\nWed\n09:00\nA102\ny\n3\n4\n0\n' > $f
check TC-13 "Manual timetable modification (FR-17, FR-22, FR-23, FR-35)" $f "HC-02 move rejected; valid move applied; SC-03 asks for confirmation; removal -> unscheduled; manual placement" \
  '\[X\] HC-02 Room conflict: B202 is used by SENG401-L on Mon 11:00-13:00' 'Modification REJECTED\. The current assignment is kept\.' \
  '\[OK\] All hard constraints satisfied\.' 'Assignment updated: SENG203-L -> Tue 13:00-15:00, B202' \
  '\[!\] SC-03 Avoiding gaps: Year 4 has a 4-hour gap on Mon 11:00-15:00' 'Change not applied\. The current assignment is kept\.' \
  'Assignment removed: SENG401-T is now listed as unscheduled \(option 5\)\.' 'SENG401-T  4      2     30        CONSTRAINT   Removed by the coordinator \(option 6\)' \
  '\[!\] SC-01 Theory before laboratory: SENG401-L \(Mon 11:00-13:00\) is before SENG401-T \(Wed 09:00-11:00\)' \
  'Assignment updated: SENG401-T -> Wed 09:00-11:00, A102' '\| 09:00-10:00 \|                |                | SENG401-T A102 \|' '!Exception'

# TC-15 invalid menu input (NFR-02): numbers outside 0-8 and text are rejected, the menu is shown again
f=out/test-output/TC-15.txt; run data '9\nabc\n-1\n3\n0\n' > $f
check TC-15 "Invalid menu option (NFR-02)" $f "'Invalid option' for 9, abc and -1; option 3 before generation refused; program continues to Exit" \
  'Invalid option\. Please enter a number from 0 to 8\.' 'No timetable yet\. Please generate one with option 2 first\.' 'Goodbye\.' '!Exception'

# TC-20 save timetable to file (FR-26, FR-34): option 8 writes six files with the Screen 4/5 contents
rm -f output/timetable_year*.txt output/timetable_all.txt output/unscheduled_sessions.txt
f=out/test-output/TC-20.txt; run data '1\n2\n8\n0\n' > $f
check TC-20 "Save timetable and reports to output/ (FR-26, FR-34)" $f "timetable_year1-4.txt, timetable_all.txt, unscheduled_sessions.txt written" \
  'Saved output/timetable_year1\.txt' 'Saved output/timetable_year4\.txt' 'Saved output/timetable_all\.txt' 'Saved output/unscheduled_sessions\.txt' '6 files written to output/\.'
{ grep -q '| 12:00-13:00 | SENG201-T A101 |' output/timetable_year2.txt && grep -q 'SENG201-L  2      2     55        NO ROOM' output/unscheduled_sessions.txt \
  && grep -q '=== SOFT-CONSTRAINT WARNINGS ===' output/unscheduled_sessions.txt && grep -q 'SENG301-T' output/timetable_all.txt; } \
  || { echo "TC-20: file contents incomplete"; fail=$((fail+1)); }

# TC-19 GUI smoke test (Swing): options 1-8 through MainWindow, values compared with the sample-data result.
# Needs a display; without one the scenario is skipped (not counted).
f=out/test-output/TC-19.txt
if [[ -n "$DISPLAY" || -n "$WAYLAND_DISPLAY" ]] && javac -d out -cp out tests/GuiSmokeTest.java 2> $f; then
  timeout 120 java -cp out GuiSmokeTest >> $f 2>&1
  check TC-19 "GUI smoke test (Swing window, options 1-8)" $f "window loads, generates, shows grid/lists, modifies, writes e-mail and files" \
    'GUI SMOKE TEST PASSED' '!GUI SMOKE TEST FAILED' '!Exception'
else
  printf '%-6s %-48s %-70s %s\n' "TC-19" "GUI smoke test (Swing window, options 1-8)" "(needs a display)" "SKIP"
fi

# Finally regenerate the sample outputs of the instructor data in output/ (the GUI test above modifies the
# timetable before saving): options 1, 2, 8 and 7 (SENG201-L, save) on data/.
run data '1\n2\n8\n7\n2\ny\n0\n' > out/test-output/sample-outputs.txt

echo
echo "Total: $((pass+fail))  Passed: $pass  Failed: $fail  (outputs in out/test-output/, sample files in output/)"
[[ $fail == 0 ]]
