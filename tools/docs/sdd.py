"""SDD v1, v2 and Final (v3) content (SDD Template). v3 (Final) = v2 plus the classes and methods added in
Code v4 to v6 (soft constraints, manual modification, e-mail, file output), the Swing GUI classes, the
implemented status of every requirement and the corrected 6.1 wording. v1 and v2 must stay unchanged."""
from common import *

CLASSES_V2 = [
    ("Main", "Starts the application: creates the ConsoleMenu and runs it.", "–", "main(args)", "ConsoleMenu"),
    ("ConsoleMenu", "Shows the main menu (Screen 1), reads and validates the user's choice and calls the responsible class for each option.", "scanner, dataStore, dataLoader, scheduler, checker, reportWriter, timetable", "run(), showMenu(), readChoice(), handleChoice(choice), loadData(), generateTimetable(), viewTimetableByYear(), modifyOrRemoveAssignment(), generateClassroomRequest(), saveTimetable()", "DataLoader, DataStore, Scheduler, ConstraintChecker, ReportWriter, Timetable"),
    ("DataLoader", "Reads and validates the four input files and fills the DataStore; collects one warning per faulty record.", "warnings", "loadAll(store, folder), loadCourses(store, path), loadInstructors(store, path), loadRooms(store, path), loadRequests(store, path), parseTimeSlot(dayText, timeText)", "DataStore, Course, Instructor, Room, SpecialRequest, TimeSlot"),
    ("DataStore", "Holds all objects created from the input files and finds them by identifier.", "courses, instructors, rooms (maps by id), requests, loaded", "addCourse(course), addInstructor(instructor), addRoom(room), addRequest(request), getCourse(code), getInstructor(id), getRoom(id), isLoaded(), clear()", "Course, Instructor, Room, SpecialRequest"),
    ("Scheduler", "Runs the automatic timetable generation: fixed-time sessions first, then a first-fit search over time slots and rooms for every remaining session (the class that runs the algorithm).", "checker", "generate(store), collectSessions(store), placeFixedTimeSessions(...), findFixedTimeRequest(session, store), sortSessions(sessions), placeRemainingSessions(...), tryToPlace(session, store, timetable), candidateSlots(session, store), candidateRooms(session, store), checkSoftConstraints(...)", "ConstraintChecker, DataStore, Timetable, Session, TimeSlot, Room"),
    ("ConstraintChecker", "Checks the nine hard constraints for one candidate assignment, one method per constraint; returns the violation messages.", "–", "checkAll(session, slot, room, timetable, store), checkInstructorConflict(...), checkRoomConflict(...), checkYearGroupConflict(...), checkWorkingHours(slot), checkRoomCapacity(session, room), checkRoomType(session, room), checkInstructorAvailability(...), checkFixedTime(...), checkRoomAvailability(room, slot)", "Timetable, DataStore, Session, TimeSlot, Room"),
    ("ReportWriter", "Produces all outputs: the weekly grid of a year group, session lists, the unscheduled report, the e-mail draft, and the files in output/.", "OUTPUT_FOLDER", "printTimetable(timetable, year), printAllScheduled(timetable), printUnscheduled(timetable), printWarnings(timetable), buildClassroomRequestEmail(session, suggestedTime), writeTimetable(timetable, year, path), writeUnscheduledReport(timetable, path), saveText(text, path)", "Timetable, Session, Course, TimeSlot"),
    ("Course", "Stores one course of the curriculum (§3.1) and splits it into its theory and laboratory blocks.", "code, title, year, instructorId, theoryHours, labHours, students, requiredRoomType", "createSessions(), getters", "Session, RoomType"),
    ("Instructor", "Stores one instructor (§3.2) and answers whether they are available in, or prefer, a time slot.", "id, name, courseCodes, unavailableSlots, preferredSlots", "isAvailable(slot), prefers(slot), addCourseCode(code), addUnavailableSlot(slot), addPreferredSlot(slot)", "TimeSlot"),
    ("Room", "Stores one classroom or laboratory (§3.4) and answers whether it can host a given session and whether it is available in a slot.", "id, type, capacity, unavailableSlots", "isSuitableFor(session), isAvailable(slot), addUnavailableSlot(slot)", "Session, TimeSlot, RoomType"),
    ("Session", "One theory or laboratory block of a course (e.g. SENG201-L); knows its length, the room type it needs and, once scheduled, its slot and room.", "course, type, length, requiredRoomType, assignedSlot, assignedRoom", "getId(), isScheduled(), assign(slot, room), clearAssignment()", "Course, SessionType, RoomType, TimeSlot, Room"),
    ("SpecialRequest", "One special scheduling request (§3.6) with its type, the course or block it concerns, and whether it is mandatory or preferred.", "type, courseCode, sessionType, mandatory, slot, roomId", "isMandatory(), appliesTo(session)", "RequestType, SessionType, TimeSlot"),
    ("Timetable", "Stores the scheduled sessions, the unscheduled sessions and the warnings; answers 'is this slot free?' for an instructor, a room or a year group and builds the views per year group.", "scheduledSessions, unscheduledSessions, warnings", "addScheduled(session), addUnscheduled(unscheduled), addWarning(warning), getSessionsForYear(year), getSessionsForInstructor(id), getSessionsForRoom(id), getSessionAt(year, day, hour), findScheduled(sessionId), isInstructorFree(id, slot), isRoomFree(id, slot), isYearGroupFree(year, slot), remove(session)", "Session, UnscheduledSession"),
    ("UnscheduledSession", "A session that could not be placed, with its problem type (NO ROOM or CONSTRAINT) and the reason shown in Screen 5.", "session, problemType, reason", "getSession(), getProblemType(), getReason()", "Session, ProblemType"),
    ("TimeSlot", "A block of consecutive hours on one day (day, start hour, length); compares itself with other slots.", "WORK_START, WORK_END, day, startHour, length", "getEndHour(), overlaps(other), isWithinWorkingHours()", "Day"),
    ("Day (enum)", "The five working days with a short name (Mon … Fri) and a parser for the input files.", "MONDAY … FRIDAY, shortName", "fromText(text)", "TimeSlot"),
    ("RoomType (enum)", "CLASSROOM or LABORATORY, with a parser for the input files.", "CLASSROOM, LABORATORY", "fromText(text)", "Room, Course, Session"),
    ("SessionType (enum)", "THEORY (suffix T) or LABORATORY (suffix L).", "THEORY, LABORATORY, suffix", "getSuffix()", "Session, SpecialRequest"),
    ("RequestType (enum)", "The four request kinds of §3.6: FIXED_TIME, SPECIFIC_ROOM, INSTRUCTOR_UNAVAILABLE_DAY, LAB_BEFORE_THEORY.", "four constants", "–", "SpecialRequest"),
    ("ProblemType (enum)", "NO_ROOM or CONSTRAINT, with the label shown in Screen 5.", "NO_ROOM, CONSTRAINT, label", "getLabel()", "UnscheduledSession"),
]

CLASSES_V3 = [row for row in CLASSES_V2 if row[0] not in ("Main", "ConsoleMenu", "ReportWriter", "Scheduler", "Timetable", "Day (enum)")]
CLASSES_V3[0:0] = [
    ("Main", "Starts the console interface: creates the ConsoleMenu and runs it.", "–", "main(args)", "ConsoleMenu"),
    ("ConsoleMenu", "Console interface: shows the main menu (Screen 1), reads and validates the user's choice and calls the responsible class for each option; Screens 6 and 7 read the session, day, time and room and ask the confirmations.", "scanner, dataStore, dataLoader, scheduler, checker, softChecker, reportWriter, dataFolder, timetable", "run(), showMenu(), readChoice(), handleChoice(choice), loadData(), generateTimetable(), viewTimetableByYear(), viewAllScheduled(), viewUnscheduled(), modifyOrRemoveAssignment(), generateClassroomRequest(), saveTimetable(), readSlot(length), readRoom()", "DataLoader, DataStore, Scheduler, ConstraintChecker, SoftConstraintChecker, AssignmentEditor, ReportWriter, Timetable"),
    ("GuiMain", "Starts the graphical interface: creates the MainWindow on the Swing event thread (same optional data folder argument as Main).", "–", "main(args)", "MainWindow"),
    ("MainWindow (JFrame)", "Graphical interface: the nine menu options as buttons, one card per screen, a status bar; owns the same objects as ConsoleMenu and calls the same methods, so no business logic is duplicated.", "dataStore, dataLoader, checker, softChecker, scheduler, reportWriter, dataFolder, timetable, timetablePanel, modifyPanel, requestPanel, confirmer and messenger (the dialogs; replaced by the GUI test), text and table components", "loadData(), generateTimetable(), viewTimetableByYear(), viewAllScheduled(), viewUnscheduled(), modifyOrRemoveAssignment(), generateClassroomRequest(), saveTimetable(), exit(), setDataFolder(folder), chooseDataFolder(), setDialogHandlers(confirmer, messenger), requireData(), requireTimetable(), confirm(question), error(message), info(message), showLog(pane, text, redMarkers), updateStatus()", "DataLoader, DataStore, Scheduler, ReportWriter, Timetable, TimetablePanel, ModifyPanel, ClassroomRequestPanel, ConsoleCapture"),
    ("ModifyPanel (JPanel)", "Screen 6 in the window: combo boxes for session, day, start hour and room, the buttons 'Check and apply' and 'Remove assignment', the result pane (violated hard constraints in red); asks the soft-constraint and removal confirmations through the window's Yes/No dialog; all checks and changes are done by AssignmentEditor.", "sessionBox, dayBox, hourBox, roomBox, resultPane, editor, timetable, dataStore, confirm", "showTimetable(timetable, store, checker, softChecker), moveSelected(acceptWarnings), removeSelected(), applyClicked(), removeClicked(), getResultText(), show(text)", "AssignmentEditor, Timetable, DataStore, Session, TimeSlot, Room"),
    ("ClassroomRequestPanel (JPanel)", "Screen 7 in the window: the NO ROOM sessions in a combo box, the suggested time, the e-mail draft and the button 'Save this email to a file'.", "sessionBox, draftArea, noRoom, timetable, dataStore, scheduler, reportWriter", "showTimetable(timetable, store, scheduler, reportWriter), saveDraft(), refresh()", "Scheduler, ReportWriter, Timetable, UnscheduledSession"),
    ("TimetablePanel (JPanel)", "Screen 4 in the window: year group chooser, the weekly grid (JTable), the session details table and the unscheduled sessions of the year in red.", "yearBox, gridModel, detailsModel, unscheduledArea, timetable, dataStore", "showTimetable(timetable, store, year), getSelectedYear(), getGridModel(), refresh()", "TimetableTableModel, Timetable, DataStore"),
    ("TimetableTableModel (AbstractTableModel)", "Table model of the weekly grid: 8 hour rows × (Time + 5 days); reads every cell from Timetable.getSessionAt and reports a cell with two overlapping sessions as a conflict.", "timetable, year", "setTimetable(timetable, year), getRowCount(), getColumnCount(), getColumnName(column), getValueAt(row, column), getSessionAt(row, column), isConflict(row, column)", "Timetable, Session, TimeSlot, Day"),
    ("ConsoleCapture", "Runs an action with System.out redirected into a buffer and returns the printed text; lets the window show the Screen 2/3/5 texts of ReportWriter and Scheduler unchanged.", "–", "capture(action)", "MainWindow"),
    ("ReportWriter", "Produces all outputs: the Screen 2 load summary, the Screen 3 summary box, the weekly grid of a year group, session lists, the unscheduled report, the warnings, the e-mail draft, and the files in output/. Every text is built once (build…) and either printed (print…) or written (write…, saveAll), so screen and file are identical.", "OUTPUT_FOLDER", "printLoadSummary(store, warnings, folder, ok), printGenerationSummary(timetable), printTimetable / buildTimetable / writeTimetable(timetable, year[, path]), printAllScheduled / buildAllScheduled / writeAllScheduled, printUnscheduled / buildUnscheduled / writeUnscheduledReport, printWarnings / buildWarnings, noRoomSummary(session), buildClassroomRequestEmail(session, suggestedTime), classroomRequestPath(session), saveText(text, path), saveAll(timetable)", "Timetable, Session, Course, TimeSlot, DataStore"),
    ("Scheduler", "Runs the automatic timetable generation: fixed-time sessions first, then a first-fit search over scored time slots and rooms for every remaining session (the class that runs the algorithm); reports soft-constraint warnings and the SC-03 gaps; suggests a time for the classroom request.", "checker, softChecker", "generate(store), collectSessions(store), placeFixedTimeSessions(...), findFixedTimeRequest(session, store), sortSessions(sessions), placeRemainingSessions(...), tryToPlace(session, store, timetable), candidateSlots(session, store, timetable), slotPoints(slot, wish, theory, instructor), preferredTime(session, store), theoryBlockToFollow(session, store, timetable), candidateRooms(session, store), checkSoftConstraints(...), checkGaps(timetable), suggestTime(session, store, timetable)", "ConstraintChecker, SoftConstraintChecker, DataStore, Timetable, Session, TimeSlot, Room"),
    ("SoftConstraintChecker", "Checks the soft constraints SC-01 to SC-03 and returns warning texts: for one session after its placement (SC-01 theory before laboratory, SC-02 instructor preference and preferred time) and for a year group and day (SC-03 gaps of two or more free hours between sessions).", "GAP_HOURS", "checkSession(session, store, timetable), checkTheoryBeforeLab(...), checkInstructorPreference(session, store), checkPreferredTime(session, store), checkGaps(timetable, year, day), checkTimetable(timetable, store), checkAllGaps(timetable), startsAfter(a, b)", "Timetable, DataStore, Session, Instructor, SpecialRequest, TimeSlot"),
    ("AssignmentEditor", "Manual timetable modification (Screen 6) for both interfaces: finds a session, checks a move with the same ConstraintChecker.checkAll as the automatic scheduling (the session is detached while checking so that it does not conflict with itself), previews the soft-constraint warnings, applies the move or removes the assignment and refreshes the warnings.", "checker, softChecker, store, timetable", "findSession(sessionId), checkMove(session, slot, room), previewWarnings(session, slot, room), apply(session, slot, room), remove(session, reason), detach(session), restore(session, oldSlot, oldRoom, index)", "ConstraintChecker, SoftConstraintChecker, Timetable, Session, UnscheduledSession"),
    ("Timetable", "Stores the scheduled sessions, the unscheduled sessions and the warnings; lists the sessions of an instructor, a room or a year group for the constraint checks and builds the views per year group; finds sessions by id for the manual modification and lists the NO ROOM sessions for the classroom request.", "scheduledSessions, unscheduledSessions, warnings", "addScheduled(session), addUnscheduled(unscheduled), addWarning(warning), setWarnings(warnings), getSessionsForYear(year), getSessionsForInstructor(id), getSessionsForRoom(id), getSessionAt(year, day, hour), findScheduled(sessionId), findUnscheduled(sessionId), removeUnscheduled(session), getNoRoomSessions(), getAllSessions(), remove(session)", "Session, UnscheduledSession"),
]
CLASSES_V3.append(("Day (enum)", "The five working days with a short name (Mon … Fri), a full name (Monday …) and a parser for the input files.", "MONDAY … FRIDAY, shortName", "fromText(text), getFullName()", "TimeSlot"))

CLASSES_V1 = [
    ("Main", "Starts the application and runs the console menu.", "–", "main(args)", "ConsoleMenu"),
    ("ConsoleMenu", "Shows the menu, reads the choice and calls the other classes.", "scanner, dataStore, scheduler, timetable", "run(), showMenu(), readChoice(), handleChoice(choice)", "DataStore, Scheduler, Timetable, ReportWriter"),
    ("DataLoader", "Reads the four input files into the DataStore.", "warnings", "loadAll(store, folder), loadCourses(path), loadInstructors(path), loadRooms(path), loadRequests(path)", "DataStore"),
    ("DataStore", "Holds courses, instructors, rooms and requests by identifier.", "courses, instructors, rooms, requests", "getCourse(code), getInstructor(id), getRoom(id)", "Course, Instructor, Room, SpecialRequest"),
    ("Scheduler", "Runs the automatic scheduling algorithm.", "checker", "generate(store), findSlot(session), findRoom(session)", "ConstraintChecker, Timetable"),
    ("ConstraintChecker", "Checks whether a candidate assignment satisfies all hard constraints.", "–", "isValid(session, slot, room, timetable)", "Timetable"),
    ("ReportWriter", "Prints and saves timetables, reports and the e-mail draft.", "–", "printTimetable(timetable, year), writeTimetable(...), writeUnscheduledReport(timetable), writeClassroomRequestEmail(course)", "Timetable"),
    ("Course", "One course with its hours and students; creates its sessions.", "code, title, year, instructorId, theoryHours, labHours, students", "createSessions()", "Session"),
    ("Instructor", "One instructor with unavailable slots.", "id, name, unavailableSlots", "isAvailable(slot)", "TimeSlot"),
    ("Room", "One room with type and capacity.", "id, type, capacity, unavailableSlots", "isSuitableFor(session), isAvailable(slot)", "Session, TimeSlot"),
    ("Session", "One theory (T) or laboratory (L) block of a course.", "course, type, length, assignedSlot, assignedRoom", "getId(), isScheduled(), assign(slot, room)", "Course, TimeSlot, Room"),
    ("SpecialRequest", "One special request from constraints.txt.", "type, courseCode, mandatory, slot, roomId", "–", "TimeSlot"),
    ("Timetable", "Scheduled sessions, unscheduled sessions with reason, warnings; free-slot questions.", "scheduledSessions, unscheduled, warnings", "addScheduled(session), addUnscheduled(session, reason), getSessionsForYear(year), isInstructorFree(...), isRoomFree(...), isYearGroupFree(...)", "Session"),
    ("TimeSlot", "Day, start hour and length of a block.", "day, startHour, length", "getEndHour(), overlaps(other)", "Day"),
    ("Day (enum)", "Monday to Friday.", "MONDAY … FRIDAY", "–", "TimeSlot"),
]

DECISIONS = [
    ("How is a course split into sessions (theory and laboratory blocks)?",
     "Course.createSessions() creates one Session for the theory hours (type THEORY, needs a CLASSROOM) and one for the laboratory hours (type LABORATORY, needs the course's requiredRoomType). A course with 0 hours of one kind gets only one Session. A Session is its own class, not an attribute of Course.",
     "The algorithm, the timetable and the reports all work with blocks, not courses (§3.3 treats the hours as separate blocks). A separate class makes 'place SENG201-L' a simple loop over a list of sessions, and the id course-T / course-L matches the screens of the assignment."),
    ("How is a time slot represented (day, start hour, length)?",
     "TimeSlot(day: Day, startHour: int, length: int) is an immutable value object; overlaps(other) compares two slots, getEndHour() = startHour + length. A block occupies one TimeSlot; the 40 single hours of the week are the TimeSlots with length 1.",
     "A block is never split (§3.3), so one object per block is enough. overlaps() is the only operation every constraint needs, and it is one line of integer arithmetic that is easy to test."),
    ("How is the timetable stored (per year group, per room, per instructor)?",
     "One list of scheduled sessions (ArrayList<Session>); each Session carries its own slot and room. The views per year group, instructor and room are computed by filtering this list (getSessionsForYear, getSessionsForInstructor, getSessionsForRoom); getSessionAt(year, day, hour) fills one cell of the Screen 4 grid.",
     "Option 'one list of assignments' of Guide §5.1: adding and removing assignments (manual modification, §3.9) is trivial and the list cannot get out of sync with a second structure. The sample data has at most a few dozen sessions, so scanning the list for every check is far below NFR-03 (5 seconds)."),
    ("How are instructor and room availability stored?",
     "Each Instructor and each Room holds an ArrayList<TimeSlot> of unavailable periods; Instructor also holds preferred periods. isAvailable(slot) returns false if any unavailable period overlaps the slot. A request INSTRUCTOR_UNAVAILABLE_DAY adds a whole-day TimeSlot to the instructor.",
     "Periods in the input files are written as 'Day HH:00-HH:00', which maps one-to-one to a TimeSlot, so no conversion table is needed and HC-07 and HC-09 reuse overlaps()."),
    ("How are special requests represented and marked as mandatory or preferred?",
     "SpecialRequest(type: RequestType, courseCode, sessionType or null, mandatory: boolean, slot, roomId). appliesTo(session) tells whether a request concerns a given block. Mandatory FIXED_TIME requests are handled in the first phase of the algorithm and checked by HC-08; mandatory SPECIFIC_ROOM restricts candidateRooms to one room; preferred requests only change the order of candidates or switch off SC-01.",
     "§3.6 asks for a mandatory/preferred classification and four request kinds; a boolean plus an enum keeps the loader and the checker simple. Keeping requests separate from Course lets a course have several requests."),
    ("How are hard constraints checked (one method per constraint, one checker class, …)?",
     "One class ConstraintChecker with one public method per hard constraint (checkInstructorConflict … checkRoomAvailability), each returning null or the message of SRS Section 4.1, and checkAll(...) that runs all nine and returns the list of violations. Scheduler and ConsoleMenu (manual changes) both call checkAll.",
     "§3.9 requires the same checks for manual changes as for automatic scheduling; one shared class guarantees that. One method per constraint makes SDD Section 6.4 and the test cases TC-02 … TC-07 map one-to-one to methods."),
    ("How are input errors detected and reported?",
     "DataLoader reads each file line by line inside try/catch; a line that cannot be parsed (wrong field count, NumberFormatException, unknown day/room type, unknown reference) adds a warning 'file, line n: problem -> record skipped' to its warnings list and continues. A missing file is caught as an IOException, reported, and loadAll returns false. The menu prints the warnings and the summary line (Screen 2).",
     "NFR-01 forbids unexpected termination; collecting warnings instead of throwing lets the coordinator fix all problems of a file at once."),
    ("Which collections (arrays, ArrayList, HashMap, …) are used, and for what?",
     "LinkedHashMap<String, Course/Instructor/Room> in DataStore (lookup by id in the loader and the checker, file order kept for the reports); ArrayList<Session> for sessions, scheduled sessions and candidate lists; ArrayList<TimeSlot> for availability; ArrayList<String> for warnings and violation messages; the enums Day, RoomType, SessionType, RequestType, ProblemType for fixed vocabularies.",
     "Maps give direct lookup by the identifiers used in the input files; lists keep insertion order, which makes the output deterministic and easy to compare in manual tests. Arrays are avoided because the number of courses and rooms is only known at run time."),
]

DECISIONS_V3 = [d for d in DECISIONS if not d[0].startswith("How are hard constraints checked")] + [
    (DECISIONS[5][0],
     DECISIONS[5][1].replace("Scheduler and ConsoleMenu (manual changes) both call checkAll.", "Scheduler (automatic generation) and AssignmentEditor (manual changes from the console menu and the window) both call checkAll."),
     DECISIONS[5][2].replace("the test cases TC-02 … TC-07 map one-to-one to methods.", "the test cases TC-02 … TC-07, TC-16 and TC-17 map one-to-one to methods.")),
]
DECISIONS_V3 = DECISIONS_V3[:5] + DECISIONS_V3[-1:] + DECISIONS_V3[5:-1] + [
    ("How is the graphical user interface connected to the existing classes?",
     "Two entry points: Main → ConsoleMenu (console) and GuiMain → MainWindow (Swing). MainWindow holds the same DataStore, DataLoader, Scheduler, ReportWriter and Timetable as ConsoleMenu and its button methods (loadData, generateTimetable, …) call the same methods in the same order. The texts of Screens 2, 3 and 5 are produced once, in ReportWriter (printLoadSummary, printGenerationSummary, printWarnings) and Scheduler.generate, and ConsoleCapture redirects System.out into the window. Only the weekly grid and the session lists are rebuilt as tables (TimetableTableModel reads Timetable.getSessionAt; DefaultTableModel rows are filled from the Session objects).",
     "Assignment §5 allows an optional GUI but the mandatory logic must stay in the Java classes; sharing the objects and the print methods guarantees that both interfaces always show the same result and that the 20 console test scenarios still cover the logic. No external library (NFR-04) and no second copy of any rule."),
    ("How are scheduling conflicts shown in the GUI?",
     "Red is used for every conflict the system reports: the [FAIL] lines of the generation log (MainWindow.showLog), every row of the unscheduled table (RedTextRenderer), the 'Not scheduled for Year n' lines under the grid, and a grid cell that two sessions of the year group cover at once (TimetableTableModel.isConflict, painted by TimetablePanel.GridCellRenderer). Occupied cells are shaded light blue.",
     "The coordinator must see at a glance which sessions need action (§3.8, §3.11). The overlap check in the grid never fires for a timetable built by the Scheduler (HC-03 prevents it) and the manual modification is checked with the same rules, so a red cell can only appear if a future change bypasses AssignmentEditor; the view stays honest."),
    ("How are the soft constraints considered (search order, warnings, gaps)?",
     "Twice. (1) Before the search: Scheduler.candidateSlots gives every slot points (+4 preferred FIXED_TIME request, +2 slot after the theory block of the same course for a laboratory block without LAB_BEFORE_THEORY (SC-01), +1 slot inside a preferred period of the instructor (SC-02)) and sorts the slots by points, keeping the Monday-first order for equal points; the first slot that passes checkAll wins, so a preference only changes the order, never the validity. (2) After a placement: SoftConstraintChecker.checkSession returns the SC-01 and SC-02 warning texts of SRS 4.2, printed as [WARN] lines and stored in Timetable.warnings; at the end of the generation (flowchart element 11) and after every manual change, checkGaps looks at each year group and day for two or more free hours between two sessions (SC-03). SC-04 is satisfied by construction (blocks are never split).",
     "§3.5 says preferences should be considered but may be violated; scoring keeps the first-fit algorithm simple and explainable (no second search), and the explicit warnings give the coordinator the information to decide. Gaps can only be judged once a day is complete, hence the check at the end."),
    ("How does the manual modification reuse the automatic checks?",
     "AssignmentEditor (shared by ConsoleMenu and ModifyPanel) detaches the session from the timetable, calls the same ConstraintChecker.checkAll with the new slot and room, and restores the old assignment; any violation rejects the change ([X] lines, 'Modification REJECTED'). If the hard constraints pass, previewWarnings applies the move temporarily and collects the SC-01/SC-02/SC-03 texts, so the interface can ask 'Apply the change anyway?' (FR-35). apply keeps the session's position in the list and removes it from the unscheduled list if it was placed by hand; remove clears the assignment and adds an UnscheduledSession with the reason 'Removed by the coordinator (option 6)'. After each change Timetable.setWarnings(checkTimetable) recomputes all warnings.",
     "§3.9 requires the same hard-constraint checks as the automatic scheduling; detaching the session avoids a false HC-01/HC-02/HC-03 conflict of the session with its own old slot without a second set of rules. One class for both interfaces keeps the console and the window identical in behaviour."),
]

ALGO_V2 = [
    ("In what order are sessions processed?", "Phase 1: every session with a mandatory FIXED_TIME request, in the order of constraints.txt. Phase 2: all remaining sessions sorted by block length (longest first), then by number of students (largest first), then by course code; so SENG101-T (3 h, 70 students) is placed before SENG401-L (2 h, 30 students)."),
    ("How are candidate time slots selected?", "Scheduler.candidateSlots lists every start slot of the week in order Monday 09:00, Monday 10:00, … Friday, keeping only starts where the whole block ends by 17:00 (start ≤ 17 − length). If the instructor has preferred periods or the session has a preferred FIXED_TIME request, the slots inside those periods are moved to the front of the list (SC-02); for a laboratory block, slots after the already placed theory block of the same course are moved to the front (SC-01)."),
    ("How are suitable rooms selected?", "Scheduler.candidateRooms takes the rooms whose type equals the session's required room type and whose capacity ≥ the course's students (Room.isSuitableFor), sorted by capacity ascending so that the smallest sufficient room is tried first and big rooms stay free for big courses. A mandatory SPECIFIC_ROOM request reduces the list to that one room. If the list is empty, the session gets a NO ROOM problem immediately, without trying any slot."),
    ("How are scheduling constraints checked?", "For every (slot, room) candidate the Scheduler calls ConstraintChecker.checkAll, which runs the nine methods HC-01 … HC-09 (instructor conflict and year-group conflict via Timetable.isInstructorFree / isYearGroupFree, room conflict via isRoomFree, working hours via TimeSlot.isWithinWorkingHours, capacity and type via Room.isSuitableFor, availability via Instructor.isAvailable / Room.isAvailable, fixed time via the session's request). The candidate is accepted only if the returned list of messages is empty. Soft constraints are checked after a successful assignment and only add warnings."),
    ("How are conflicts handled, and which alternatives are tried in what order?", "A violation rejects the current (slot, room) pair. The algorithm first tries the next room of the same slot ('8. next room'); when all rooms of the slot are rejected it moves to the next candidate slot ('8. next time slot') and starts again with the first room. The number of rejected attempts is counted and shown in the [OK] line of Screen 3. There is no backtracking: sessions that are already placed are never moved."),
    ("When does the algorithm decide that a session cannot be assigned?", "(a) Immediately, as NO ROOM, when candidateRooms is empty (no room of the right type with enough capacity exists). (b) As CONSTRAINT, when a mandatory fixed-time session violates a hard constraint at its requested time, or when every candidate slot × candidate room pair has been rejected. The session is recorded with Timetable.addUnscheduled and the reason of the last or most specific violation."),
]
ALGO_V3 = [
    (ALGO_V2[0][0], "Phase 1: every session with a mandatory FIXED_TIME request, in the order of courses.csv (theory block before laboratory block; the v2 text said 'order of constraints.txt', the code follows the pseudocode of 6.3). Phase 2: all remaining sessions sorted by block length (longest first), then by number of students (largest first), then by course code; so SENG101-T (3 h, 70 students) is placed before SENG401-L (2 h, 30 students)."),
    (ALGO_V2[1][0], "Scheduler.candidateSlots lists every start slot of the week in order Monday 09:00, Monday 10:00, … Friday, keeping only starts where the whole block ends by 17:00 (start ≤ 17 − length), and sorts them by points: +4 for the slot of a preferred FIXED_TIME request, +2 for a slot that starts after the already placed theory block of the same course (laboratory blocks, SC-01; not when the course has a LAB_BEFORE_THEORY request), +1 for a slot inside a preferred period of the instructor (SC-02). The sort is stable, so slots with equal points keep the Monday-first order. Example (sample data): SENG401-L gets Mon 11:00 right after SENG401-T (Mon 09:00-11:00)."),
    ALGO_V2[2],
    (ALGO_V2[3][0], "For every (slot, room) candidate the Scheduler calls ConstraintChecker.checkAll, which runs the nine methods HC-01 … HC-09 (instructor, room and year-group conflicts via Timetable.getSessionsForInstructor / getSessionsForRoom / getSessionsForYear, working hours via TimeSlot.isWithinWorkingHours, capacity and type via the room's data, availability via the unavailable periods of Instructor and Room, fixed time via the session's request). The candidate is accepted only if the returned list of messages is empty. After a successful assignment checkSoftConstraints asks SoftConstraintChecker.checkSession for the SC-01 and SC-02 warnings, prints them as [WARN] lines under the [OK] line and stores them in the Timetable; at the end checkGaps adds the SC-03 warnings. A warning never changes an assignment."),
    ALGO_V2[4],
    (ALGO_V2[5][0], "(a) Immediately, as NO ROOM, when candidateRooms is empty (no room of the right type with enough capacity exists). (b) As CONSTRAINT, when a mandatory fixed-time session violates a hard constraint at its requested time (the reason names the violation of the room that came closest), or when every candidate slot × candidate room pair has been rejected (the reason names the violation that occurred most often). The session is recorded with Timetable.addUnscheduled."),
]
ALGO_V1 = [
    ("In what order are sessions processed?", "Sessions with a fixed-time request first, then the remaining sessions, longest blocks first."),
    ("How are candidate time slots selected?", "The fixed time if requested; otherwise every start hour from Monday 09:00 to Friday, as long as the block ends by 17:00."),
    ("How are suitable rooms selected?", "Rooms of the required type with capacity ≥ students, in file order."),
    ("How are scheduling constraints checked?", "ConstraintChecker.isValid checks all hard constraints for the candidate slot and room before an assignment is made."),
    ("How are conflicts handled, and which alternatives are tried in what order?", "On a violation the next room is tried, then the next slot."),
    ("When does the algorithm decide that a session cannot be assigned?", "When all slots and rooms have been tried without success; the session is recorded as unscheduled with a reason."),
]

HC_WHERE = [
    ("HC-01", "Instructor conflict", "ConstraintChecker.checkInstructorConflict → Timetable.isInstructorFree", "planned for v3"),
    ("HC-02", "Room conflict", "ConstraintChecker.checkRoomConflict → Timetable.isRoomFree", "planned for v3"),
    ("HC-03", "Year-group conflict", "ConstraintChecker.checkYearGroupConflict → Timetable.isYearGroupFree", "planned for v3"),
    ("HC-04", "Working hours", "ConstraintChecker.checkWorkingHours → TimeSlot.isWithinWorkingHours (helper done in v1)", "planned for v3"),
    ("HC-05", "Room capacity", "ConstraintChecker.checkRoomCapacity → Room.isSuitableFor (helper done in v1); Scheduler.candidateRooms", "planned for v3"),
    ("HC-06", "Room type", "ConstraintChecker.checkRoomType → Room.isSuitableFor (helper done in v1); Scheduler.candidateRooms", "planned for v3"),
    ("HC-07", "Instructor availability", "ConstraintChecker.checkInstructorAvailability → Instructor.isAvailable (helper done in v1)", "planned for v5"),
    ("HC-08", "Fixed-time requirements", "ConstraintChecker.checkFixedTime; Scheduler.placeFixedTimeSessions", "planned for v5"),
    ("HC-09", "Room availability", "ConstraintChecker.checkRoomAvailability → Room.isAvailable (helper done in v1)", "planned for v5"),
]

HC_TESTS = {"HC-01": "TC-02, TC-13", "HC-02": "TC-03, TC-09, TC-13", "HC-03": "TC-04, TC-13", "HC-04": "TC-14", "HC-05": "TC-05",
            "HC-06": "TC-16", "HC-07": "TC-06, TC-07", "HC-08": "TC-07", "HC-09": "TC-17"}
HC_WHERE_V3 = [(i, n, w.replace(" (helper done in v1)", "").replace("→ Timetable.isInstructorFree", "(Timetable.getSessionsForInstructor, TimeSlot.overlaps)")
                .replace("→ Timetable.isRoomFree", "(Timetable.getSessionsForRoom, TimeSlot.overlaps)").replace("→ Timetable.isYearGroupFree", "(Timetable.getSessionsForYear, TimeSlot.overlaps)"),
                "implemented in Code v4, reused by the manual modification in Code v5; tested by " + HC_TESTS[i] + " of tests/run_tests.sh")
               for i, n, w, _ in HC_WHERE]

CONFLICTS = [
    ("Instructor or room already busy in the slot", "ConstraintChecker.checkInstructorConflict / checkRoomConflict (Timetable.isInstructorFree, isRoomFree)", "Rejects the (slot, room) pair; tries the next room, then the next slot.", "During generation: the [OK] line shows '(after n rejected attempts)'; in manual modification: '[X] HC-01/HC-02 …' and 'Modification REJECTED'."),
    ("Year-group overlap", "ConstraintChecker.checkYearGroupConflict (Timetable.isYearGroupFree)", "Rejects the slot for every room; tries the next slot.", "Same as above with HC-03; an unscheduled session caused only by overlaps is a CONSTRAINT problem."),
    ("No room with enough capacity or the right type", "Scheduler.candidateRooms (Room.isSuitableFor) before any slot is tried; ConstraintChecker.checkRoomCapacity / checkRoomType for manual changes", "Records the session as unscheduled with problem type NO ROOM without searching slots.", "'[FAIL] SENG101-L HC-05: no laboratory with capacity >= 70' (Screen 3); listed as NO ROOM in Screen 5 with the hint to use option 7."),
    ("Fixed-time request violates a hard constraint", "Scheduler.placeFixedTimeSessions → ConstraintChecker.checkAll at the requested slot", "Does not move the session; records it as CONSTRAINT with the violated constraint.", "'[FAIL] SENG305-T Fixed time Fri 09:00-12:00 violates HC-07: …' (Screen 3); CONSTRAINT in Screen 5 with the hint to change the request or contact the instructor."),
    ("Soft-constraint violation", "Scheduler.checkSoftConstraints after a successful assignment; ConsoleMenu.modifyOrRemoveAssignment for manual changes", "Keeps the assignment and adds a warning (Timetable.addWarning); a manual change asks for confirmation.", "'[WARN] SENG401-T SC-02: Dr. Aksoy prefers mornings; placed at 13:00' (Screen 3) and the warning list of Screen 5; '[!] SC-03 … Apply the change anyway? (y/n)' (Screen 6)."),
]

CONFLICTS_V3 = [
    ("Instructor or room already busy in the slot", "ConstraintChecker.checkInstructorConflict / checkRoomConflict (Timetable.getSessionsForInstructor / getSessionsForRoom, TimeSlot.overlaps)", CONFLICTS[0][2], CONFLICTS[0][3]),
    ("Year-group overlap", "ConstraintChecker.checkYearGroupConflict (Timetable.getSessionsForYear, TimeSlot.overlaps)", CONFLICTS[1][2], CONFLICTS[1][3]),
] + CONFLICTS[2:4] + [
    ("Soft-constraint violation", "Scheduler.checkSoftConstraints → SoftConstraintChecker.checkSession after a successful assignment; Scheduler.checkGaps → checkGaps at the end of the generation; AssignmentEditor.previewWarnings for manual changes",
     "Keeps the assignment and adds a warning (Timetable.addWarning / setWarnings); a manual change asks for confirmation.",
     "'[WARN] SC-02 Instructor preferences: SENG102-T placed on Wed 13:00-15:00; Dr. Demir prefers Mon 09:00-12:00, Tue 09:00-12:00' and '[WARN] SC-03 Avoiding gaps: Year 1 has a 2-hour gap on Mon 13:00-15:00' (Screen 3), the warning list of Screen 5 and the status bar of the window; '[!] SC-03 … Apply the change anyway? (y/n)' (Screen 6)."),
    ("Manual change violates a hard constraint", "AssignmentEditor.checkMove → ConstraintChecker.checkAll with the session detached (ConsoleMenu.modifyOrRemoveAssignment, ModifyPanel.moveSelected)",
     "Rejects the change; the current assignment is kept unchanged.",
     "'[X] HC-02 Room conflict: B202 is used by SENG401-L on Mon 11:00-13:00' (one line per violated constraint, red in the window) and 'Modification REJECTED. The current assignment is kept.'"),
]

GUI_MENU = [
    ("1. Load input data", "MainWindow.loadData → DataLoader.loadAll, ReportWriter.printLoadSummary (text captured by ConsoleCapture)", "Screen 2 text in a text area; error dialog if a file is missing; confirmation if a timetable would be discarded"),
    ("2. Generate timetable automatically", "MainWindow.generateTimetable → Scheduler.generate, ReportWriter.printGenerationSummary", "Screen 3 lines in a text pane, [FAIL] lines in red; confirmation before replacing an existing timetable"),
    ("3. View timetable by year group", "MainWindow.viewTimetableByYear → TimetablePanel.showTimetable → TimetableTableModel (Timetable.getSessionAt)", "Year group combo box; JTable grid (8 hours × 5 days), occupied cells shaded, overlapping cells red; details table; unscheduled sessions of the year in red"),
    ("4. View all scheduled sessions", "MainWindow.viewAllScheduled (rows from Timetable.getScheduledSessions)", "Table: session, title, instructor (name and id), day and time, room"),
    ("5. View unscheduled sessions and warnings", "MainWindow.viewUnscheduled (rows from Timetable.getUnscheduledSessions), ReportWriter.printWarnings", "Table in red: #, session, year, hours, students, problem type, reason; hint text; warnings text"),
    ("6. Modify / remove an assignment", "MainWindow.modifyOrRemoveAssignment → ModifyPanel.showTimetable; buttons → ModifyPanel.moveSelected / removeSelected → AssignmentEditor.checkMove, previewWarnings, apply, remove", "Form with session, new day, start hour and room; result pane with the checked constraints ([X] lines red), 'Modification REJECTED' or 'Assignment updated'; a soft-constraint warning opens a Yes/No dialog 'Apply the change anyway?'; 'Remove assignment' asks for confirmation"),
    ("7. Generate classroom request email", "MainWindow.generateClassroomRequest → ClassroomRequestPanel.showTimetable (Timetable.getNoRoomSessions, Scheduler.suggestTime, ReportWriter.buildClassroomRequestEmail); button → saveDraft (ReportWriter.saveText)", "Combo box of the NO ROOM sessions, suggested time, the draft in a text area, 'Save this email to a file' → 'Saved to output/classroom_request_<COURSE>.txt'; information dialog if no session has a NO ROOM problem"),
    ("8. Save timetable to file", "MainWindow.saveTimetable → ReportWriter.saveAll", "Text card with one 'Saved <file>' line per file and '6 files written to output/.'"),
    ("0. Exit (also the window's close button)", "MainWindow.exit", "Confirmation dialog, then the window closes"),
    ("Change data folder...", "MainWindow.chooseDataFolder (JFileChooser, folders only)", "Sets the folder used by option 1, like the program argument of Main / GuiMain"),
]

MENU = [
    ("1. Load input data", "Reads the four files from data/, shows warnings and a summary", "FR-01 – FR-08, FR-10, FR-11, FR-27", "ConsoleMenu.loadData → DataLoader.loadAll"),
    ("2. Generate timetable automatically", "Runs the algorithm on the loaded data and shows the result lines and the summary", "FR-09, FR-12 – FR-18, FR-28 – FR-31", "ConsoleMenu.generateTimetable → Scheduler.generate"),
    ("3. View timetable by year group", "Asks for a year group and prints its weekly grid, session details and unscheduled sessions", "FR-19", "ConsoleMenu.viewTimetableByYear → ReportWriter.printTimetable"),
    ("4. View all scheduled sessions", "Prints every scheduled session of all year groups", "FR-20", "ConsoleMenu.viewAllScheduled → ReportWriter.printAllScheduled"),
    ("5. View unscheduled sessions and warnings", "Prints the unscheduled sessions with problem type and reason, then the soft-constraint warnings", "FR-21, FR-28", "ConsoleMenu.viewUnscheduled → ReportWriter.printUnscheduled, printWarnings"),
    ("6. Modify / remove an assignment", "Asks for a session, new day, time and room (or removal); checks the hard constraints and applies or rejects the change", "FR-17, FR-22, FR-23, FR-35", "ConsoleMenu.modifyOrRemoveAssignment → ConstraintChecker.checkAll, Timetable.remove, Session.assign"),
    ("7. Generate classroom request email", "Lists NO ROOM sessions, builds the e-mail draft for the selected one, shows it and saves it on confirmation", "FR-24, FR-25, FR-32, FR-33", "ConsoleMenu.generateClassroomRequest → ReportWriter.buildClassroomRequestEmail, saveText"),
    ("8. Save timetable to file", "Writes the year-group timetables and the unscheduled report to output/", "FR-26, FR-34", "ConsoleMenu.saveTimetable → ReportWriter.writeTimetable, writeUnscheduledReport"),
    ("0. Exit", "Ends the program", "NFR-02", "ConsoleMenu.handleChoice returns false"),
]

MENU_V3 = MENU[:5] + [
    ("6. Modify / remove an assignment", "Asks for a session (scheduled or unscheduled), then move (new day, start time, room) or remove; checks the hard constraints, shows the violations or the soft-constraint warnings, asks for confirmation and applies or rejects the change", "FR-17, FR-22, FR-23, FR-35", "ConsoleMenu.modifyOrRemoveAssignment → AssignmentEditor.checkMove, previewWarnings, apply, remove"),
    ("7. Generate classroom request email", "Lists the NO ROOM sessions, suggests a time at which the year group and the instructor are free, shows the e-mail draft for the selected session and saves it on confirmation", "FR-24, FR-25, FR-32, FR-33", "ConsoleMenu.generateClassroomRequest → Timetable.getNoRoomSessions, Scheduler.suggestTime, ReportWriter.buildClassroomRequestEmail, saveText"),
    ("8. Save timetable to file", "Writes the four year-group timetables, the list of all scheduled sessions and the unscheduled report with the warnings to output/", "FR-26, FR-34", "ConsoleMenu.saveTimetable → ReportWriter.saveAll"),
    MENU[8],
]

TRACE = [
    ("FR-01, FR-03, FR-04, FR-05", "DataLoader.loadCourses / loadInstructors / loadRooms / loadRequests", "TC-12, TC-01", "planned (Code v2)"),
    ("FR-02, FR-06, FR-07, FR-27", "DataLoader.loadAll, parseTimeSlot; ConsoleMenu.loadData", "TC-12", "planned (Code v2)"),
    ("FR-08, FR-10, FR-11", "Course, Instructor, Room constructors; DataStore.add*", "TC-12", "implemented (classes), tested in v2"),
    ("FR-09", "Course.createSessions", "TC-01", "implemented in v1"),
    ("FR-12, FR-14", "Scheduler.generate, placeRemainingSessions, tryToPlace", "TC-01, TC-14", "planned (Code v3)"),
    ("FR-13, FR-29", "Scheduler.placeFixedTimeSessions, findFixedTimeRequest", "TC-07", "planned (Code v5)"),
    ("FR-15", "Scheduler.tryToPlace (room loop, slot loop)", "TC-09", "planned (Code v3)"),
    ("FR-16, FR-28", "Scheduler.candidateRooms, placeRemainingSessions; UnscheduledSession, ProblemType", "TC-10, TC-05", "planned (Code v3)"),
    ("FR-17", "ConstraintChecker.checkAll", "TC-02 – TC-07, TC-13", "planned (Code v3)"),
    ("FR-18, FR-35", "Scheduler.checkSoftConstraints; Timetable.addWarning", "TC-08, TC-13", "planned (Code v5)"),
    ("FR-19", "ReportWriter.printTimetable, Timetable.getSessionAt", "TC-01", "implemented in v1 (view), tested in v3"),
    ("FR-20, FR-21", "ReportWriter.printAllScheduled, printUnscheduled", "TC-01, TC-10", "implemented in v1 (view), tested in v3"),
    ("FR-22, FR-23, FR-31", "ConsoleMenu.modifyOrRemoveAssignment; Timetable.remove, findScheduled; Session.assign", "TC-13", "planned (Code v5)"),
    ("FR-24, FR-32, FR-33", "ReportWriter.buildClassroomRequestEmail; ConsoleMenu.generateClassroomRequest", "TC-11", "builder implemented in v1, menu planned (Code v6)"),
    ("FR-25, FR-26, FR-34", "ReportWriter.saveText, writeTimetable, writeUnscheduledReport", "TC-11", "planned (Code v6)"),
    ("FR-30", "Scheduler.generate (result lines)", "TC-01", "planned (Code v3)"),
    ("HC-01", "ConstraintChecker.checkInstructorConflict", "TC-02", "planned (Code v3)"),
    ("HC-02", "ConstraintChecker.checkRoomConflict", "TC-03", "planned (Code v3)"),
    ("HC-03", "ConstraintChecker.checkYearGroupConflict", "TC-04", "planned (Code v3)"),
    ("HC-04", "ConstraintChecker.checkWorkingHours; TimeSlot.isWithinWorkingHours", "TC-14", "helper implemented in v1; check planned (Code v3)"),
    ("HC-05", "ConstraintChecker.checkRoomCapacity; Room.isSuitableFor", "TC-05", "helper implemented in v1; check planned (Code v3)"),
    ("HC-06", "ConstraintChecker.checkRoomType; Room.isSuitableFor", "TC-05, TC-14", "helper implemented in v1; check planned (Code v3)"),
    ("HC-07", "ConstraintChecker.checkInstructorAvailability; Instructor.isAvailable", "TC-06", "helper implemented in v1; check planned (Code v5)"),
    ("HC-08", "ConstraintChecker.checkFixedTime; Scheduler.placeFixedTimeSessions", "TC-07", "planned (Code v5)"),
    ("HC-09", "ConstraintChecker.checkRoomAvailability; Room.isAvailable", "TC-14", "helper implemented in v1; check planned (Code v5)"),
    ("NFR-01", "DataLoader (try/catch per line), ConsoleMenu.readChoice", "TC-12, TC-15", "menu part implemented in v1"),
    ("NFR-02", "ConsoleMenu.readChoice, handleChoice", "TC-15", "implemented in v1, tested manually (smoke test ST-02)"),
]

# Final: (where implemented, test cases of tests/run_tests.sh, status) per requirement row of TRACE
FINAL_V3 = {
    "FR-01, FR-03, FR-04, FR-05": (None, "TC-12, TC-01", "implemented (Code v4); tested"),
    "FR-02, FR-06, FR-07, FR-27": (None, "TC-12, TC-18", "implemented (Code v4); tested"),
    "FR-08, FR-10, FR-11": (None, "TC-12, TC-06, TC-17", "implemented (Code v4); tested"),
    "FR-09": (None, "TC-01, TC-14", "implemented (Code v1); tested"),
    "FR-12, FR-14": (None, "TC-01, TC-14", "implemented (Code v4); tested"),
    "FR-13, FR-29": (None, "TC-07, TC-02", "implemented (Code v4); tested"),
    "FR-15": (None, "TC-09", "implemented (Code v4); tested"),
    "FR-16, FR-28": (None, "TC-10, TC-05", "implemented (Code v4); tested"),
    "FR-17": ("ConstraintChecker.checkAll (Scheduler and AssignmentEditor.checkMove)", "TC-02 – TC-07, TC-13, TC-16, TC-17", "implemented (Code v4, manual part Code v5); tested"),
    "FR-18, FR-35": ("SoftConstraintChecker; Scheduler.checkSoftConstraints, checkGaps; AssignmentEditor.previewWarnings; ConsoleMenu / ModifyPanel confirmation", "TC-08, TC-21, TC-13", "implemented (Code v5); tested"),
    "FR-19": ("ReportWriter.printTimetable / buildTimetable, Timetable.getSessionAt; TimetablePanel (GUI)", "TC-04, TC-07, TC-14, TC-19", "implemented (Code v4, GUI Final); tested"),
    "FR-20, FR-21": ("ReportWriter.printAllScheduled, printUnscheduled; MainWindow tables (GUI)", "TC-10, TC-19", "implemented (Code v4, GUI Final); tested"),
    "FR-22, FR-23, FR-31": ("AssignmentEditor.apply, remove (ConsoleMenu.modifyOrRemoveAssignment, ModifyPanel); Timetable.remove, findScheduled, findUnscheduled; Session.assign; ConsoleMenu.generateTimetable (regenerate)", "TC-13, TC-19", "implemented (FR-31 Code v4; FR-22, FR-23 Code v5); tested"),
    "FR-24, FR-32, FR-33": ("ReportWriter.buildClassroomRequestEmail, noRoomSummary; Timetable.getNoRoomSessions; Scheduler.suggestTime; ConsoleMenu.generateClassroomRequest, ClassroomRequestPanel", "TC-11, TC-19", "implemented (Code v6); tested"),
    "FR-25, FR-26, FR-34": ("ReportWriter.saveText, classroomRequestPath, saveAll (writeTimetable, writeAllScheduled, writeUnscheduledReport)", "TC-11, TC-20, TC-19", "implemented (Code v6); tested"),
    "FR-30": (None, "TC-01, TC-08", "implemented (Code v4, [WARN] lines Code v5); tested"),
    "NFR-01": (None, "TC-12, TC-18", "implemented (Code v4); tested"),
    "NFR-02": (None, "TC-15", "implemented (Code v1); tested (TC-15 of tests/run_tests.sh)"),
}
TRACE_V3 = [(r[0], FINAL_V3[r[0]][0] or r[1], FINAL_V3[r[0]][1], FINAL_V3[r[0]][2]) if r[0] in FINAL_V3
            else (r[0], r[1], HC_TESTS[r[0]], "implemented (Code v4); tested") for r in TRACE] + [
    ("SC-01, SC-02, SC-03", "Scheduler.candidateSlots (points), theoryBlockToFollow; SoftConstraintChecker.checkTheoryBeforeLab, checkInstructorPreference, checkPreferredTime, checkGaps", "TC-01, TC-08, TC-21, TC-13", "implemented (Code v5); tested"),
    ("FR-36", "GuiMain.main; MainWindow (buttons call loadData … saveTimetable, same methods as ConsoleMenu); ConsoleCapture.capture", "TC-19", "implemented (Final); tested (tests/GuiSmokeTest.java, 69 checks incl. the nine dialog flows)"),
    ("FR-37", "TimetablePanel, TimetableTableModel.getValueAt / isConflict; MainWindow.showLog ([FAIL] in red); MainWindow.RedTextRenderer; ModifyPanel.show ([X] in red)", "TC-19", "implemented (Final); tested (grid values, conflict marking, rejected modification)"),
    ("FR-38", "MainWindow.confirm, error, info; requireData, requireTimetable; ModifyPanel.applyClicked, removeClicked (confirmations)", "manual", "implemented (Final); the dialogs themselves are checked by hand (reload, regenerate, exit, options 2–8 without data, soft-constraint and removal confirmations)"),
]

CHANGES_V3 = [
    ("SoftConstraintChecker", "Added (Code v5)", "SC-01 to SC-03 need their own checks with warning texts (SRS 4.2, FR-18); keeping them out of ConstraintChecker keeps 'hard' and 'soft' visibly separate. Design decision 11."),
    ("AssignmentEditor", "Added (Code v5)", "Manual modification (Screen 6) is used by the console menu and by the window; one class holds the detach / check / restore logic and the removal (FR-22, FR-23, FR-35). Design decision 12."),
    ("GuiMain, MainWindow, TimetablePanel, TimetableTableModel, ConsoleCapture, ModifyPanel, ClassroomRequestPanel", "Added (7 classes; 29 classes in total)", "Optional graphical interface (assignment §4, §5; SRS FR-36 to FR-38). The classes contain no scheduling logic; see design decision 9."),
    ("Scheduler", "softChecker attribute; candidateSlots(session, store, timetable) sorts by points (SC-01, SC-02; slotPoints, preferredTime); theoryBlockToFollow, checkGaps, suggestTime added; checkSoftConstraints filled in; constructor Scheduler(checker, softChecker)", "Soft constraints and warnings (Code v5); suggested time for the classroom request (Code v6, FR-33)."),
    ("ReportWriter", "printLoadSummary, printGenerationSummary (Final, moved out of ConsoleMenu); build… methods for every text; writeAllScheduled, noRoomSummary, classroomRequestPath, saveAll added; saveText, writeTimetable, writeUnscheduledReport implemented (Code v6)", "Screen and file must show the same text (one builder per output); both interfaces print the same Screen 2/3 texts."),
    ("Timetable", "findUnscheduled, removeUnscheduled, getNoRoomSessions, getAllSessions, setWarnings added; isInstructorFree, isRoomFree, isYearGroupFree removed (never called: ConstraintChecker lists the sessions of the instructor, room or year group itself so that the message can name the conflicting session)", "Needed by AssignmentEditor (placing an unscheduled session by hand, refreshing the warnings) and by Screen 7 (list of NO ROOM sessions)."),
    ("ConsoleMenu", "softChecker and dataFolder attributes; options 6, 7, 8 implemented (readSlot, readRoom, readLine helpers); loadData and generateTimetable delegate the output to ReportWriter", "Screens 6 and 7 and the file output (Code v5/v6); shared output with the window."),
    ("Day.getFullName", "Added", "Column titles of the console grid and of the JTable come from one place."),
    ("Class diagram", "Second row: SoftConstraintChecker and AssignmentEditor with their relationships (Scheduler, ConsoleMenu, AssignmentEditor → SoftConstraintChecker; AssignmentEditor → ConstraintChecker, Timetable); first row: the GUI classes (GuiMain «creates» MainWindow; MainWindow → DataLoader, DataStore, Scheduler, ReportWriter, Timetable, TimetablePanel, ModifyPanel, ClassroomRequestPanel, «uses» ConsoleCapture; ModifyPanel → AssignmentEditor; ClassroomRequestPanel «uses» Scheduler, ReportWriter; TimetablePanel → TimetableTableModel «reads» Timetable)", "Matches src/ (tools/diagrams/check_consistency.py: 29/29 classes consistent)."),
    ("Flowchart", "Element 4: slot order by points (SC-02 +1, SC-01 +2); element 9: [WARN] lines by SoftConstraintChecker.checkSession; element 11: SC-03 gap check before the summary", "The soft constraints of Code v5 changed where preferences and warnings enter the algorithm; the structure (elements 1–11, loops) is unchanged."),
    ("Section 6.1, first answer", "Changed: fixed-time sessions are processed in the order of courses.csv, not constraints.txt", "The v2 text contradicted the pseudocode and the code (noted in the Checkpoint 2 Report)."),
    ("Sections 5, 6.1, 6.3, 6.4, 7, 8, 9", "Changed: design decisions 9–12 added; slot scoring and soft-constraint steps described; pseudocode extended; status of every requirement set to implemented / tested with the test cases of the Final test script (docs/testing/Test-Results.pdf); console menu table rows 6–8 and GUI table completed", "The Final SDD must describe the delivered application (Code v6)."),
]

CHANGES_V2 = [
    ("Enumerations RoomType, SessionType, RequestType, ProblemType", "Added", "v1 used String for room type, block type and request type; typos in the input could not be caught and comparisons were error-prone. Enums with fromText() parsers make validation (FR-02) explicit."),
    ("UnscheduledSession", "Added (replaces Map<Session, String> in Timetable)", "§3.10 requires distinguishing NO ROOM from other problems (FR-28); a small class with problemType and reason carries both and prints Screen 5 directly."),
    ("ConstraintChecker", "isValid(...) → checkAll(...) returning List<String> plus one method per constraint HC-01 … HC-09", "The user must see which constraint failed (Screens 3, 6); one method per constraint gives Section 6.4 and the test cases a direct mapping."),
    ("Scheduler", "findSlot/findRoom → collectSessions, placeFixedTimeSessions, findFixedTimeRequest, sortSessions, placeRemainingSessions, tryToPlace, candidateSlots, candidateRooms, checkSoftConstraints", "§3.8 steps 2–3 and Screen 3 require an explicit first phase for fixed-time requests; the slot/room search and the soft-constraint step are now separate methods that match flowchart elements 4–9."),
    ("Course.requiredRoomType", "Added (v1 had no room type on Course)", "§3.1 lists 'required room type' as course information; needed for HC-06 of the laboratory block."),
    ("Instructor.courseCodes, preferredSlots, prefers(slot)", "Added", "§3.2 lists assigned courses and preferred teaching times; SC-02 needs prefers()."),
    ("SpecialRequest.sessionType, appliesTo(session)", "Added", "A request such as 'SENG301 Wed 13:00–16:00' concerns one block (the 3-hour theory block), so the request must name the block."),
    ("Timetable.getSessionAt, findScheduled, getSessionsForInstructor/Room, remove", "Added", "Needed for the Screen 4 grid, for manual modification (§3.9) and for HC-01/HC-02 checks."),
    ("ReportWriter", "printAllScheduled, printWarnings, buildClassroomRequestEmail, saveText added; writeClassroomRequestEmail removed", "§3.10 item 6: the draft must be viewed before it is saved, so building the text and saving it are separate steps; menu option 4 needs the full list."),
    ("ConsoleMenu", "4 → 8 menu options with one private method each; checker attribute added", "Aligned with Screen 1 of the assignment; manual modification needs the ConstraintChecker directly."),
    ("Flowchart", "Fixed-time phase added as its own loop (elements 2, 6, 7, 9, 10 for fixed sessions); 'Order remaining sessions' step; soft-constraint check in element 9; NO ROOM shortcut in element 5; Class.method names on every step", "Matches §3.8 steps 2–3 and the two-step output of Screen 3; the v1 flowchart treated fixed-time sessions only as 'first in the order'."),
]

def sdd(v):
    V = {1: "v1", 2: "v2", 3: "Final"}[v]
    F = f"v{v}"                       # version tag used in the diagram file names
    date = DATE_V3 if v == 3 else DATE
    hist = [("v1", DATE, AUTHORS, "Initial class diagram and scheduling flowchart")]
    if v >= 2:
        hist.append(("v2", DATE, AUTHORS, "Revised to match Code v1 (20 classes): enumerations, UnscheduledSession, one checker method per hard constraint, explicit fixed-time phase; Sections 5–10 completed."))
    if v == 3:
        hist.append(("Final", DATE_V3, AUTHORS, "Updated to the delivered application (Code v6): SoftConstraintChecker and AssignmentEditor (Code v5), file output and classroom request (Code v6), Swing GUI (7 classes; 29 classes in total), class diagram v3 and flowchart v3; design decisions 9–12; 6.1 processing order corrected; status of every requirement and the test cases of docs/testing/Test-Results.pdf in Section 9."))
    intro = {1: "contains the initial class diagram and flowchart that Code v1 will follow",
             2: "describes the design that Code v1 (the Java project skeleton) implements",
             3: "describes the design of the application as delivered in Code v6 (Final release): automatic scheduling with the hard constraints HC-01 to HC-09 and the soft constraints SC-01 to SC-03, manual modification, classroom request e-mail, file output, and the console and Swing interfaces that share all of these classes"}[v]
    B = [f"<h1>Software Design Document (SDD) — {V}</h1>",
         cover("Software Design Document", V, extra_rows=[("Related SRS version", V)], date=date),
         revision_history(hist),
         "<h2>1. Introduction</h2>",
         p(f"This document describes how the Department Course Timetable Management System is organized into Java classes and how its automatic scheduling algorithm works. It is based on SRS {V} and {intro}."),
         "<h2>2. System Overview</h2>"]
    ui_part = (("User interface (console menu and Swing window)", "Main, ConsoleMenu (console); GuiMain, MainWindow, TimetablePanel, TimetableTableModel, ModifyPanel, ClassroomRequestPanel, ConsoleCapture (GUI)",
                "Shows the menu or the window, reads choices and input values, calls the other parts, prints messages or shows them in text areas, tables and dialogs. Both interfaces call the same classes below.")
               if v >= 3 else ("User interface (menu and screens)", "Main, ConsoleMenu", "Shows the menu, reads choices and input values, calls the other parts, prints messages."))
    parts = [ui_part,
             ("Input (reading and validating files)", "DataLoader, DataStore", "Reads the four files, validates every record, creates the objects and keeps them by identifier."),
             ("Domain model (courses, instructors, rooms, sessions, time slots)", "Course, Instructor, Room, Session, SpecialRequest, TimeSlot, Day" + (", RoomType, SessionType, RequestType" if v >= 2 else ""), "Stores the data and answers simple questions (does this slot overlap? is this room suitable? is the instructor available?)."),
             ("Scheduling (algorithm and constraint checks)", "Scheduler, ConstraintChecker, " + ("SoftConstraintChecker, AssignmentEditor, " if v >= 3 else "") + "Timetable" + (", UnscheduledSession, ProblemType" if v >= 2 else ""), "Places sessions into slots and rooms, checks HC-01 … HC-09, records assignments, failures and warnings" + ("; warns about SC-01 … SC-03; applies manual changes with the same checks." if v >= 3 else ".")),
             ("Output (timetables, reports, email draft)", "ReportWriter", "Prints the grids, lists and reports; builds the e-mail draft; writes the files in output/.")]
    B.append(table(["Part", "Classes", "Responsibility"], parts, widths=["28%", "32%", "40%"]))
    B.append("<h2>3. UML Class Diagram</h2>")
    B.append(p(Raw("The diagram below is shown reduced; the full-size version is on the landscape page in Appendix A at the end of this document. Tool used: generated with the team's Python script tools/diagrams/make_diagrams.py (Pillow) · Source files: docs/design/class-diagram-" + F + ".drawio (editable in draw.io) and docs/design/class-diagram-" + F + ".png.")))
    B.append(img(f"docs/design/class-diagram-{F}.png", 16.5))
    checks = ["Every main class is shown, named exactly as in the Java code" + {1: "", 2: " (verified by tools/diagrams/check_consistency.py: 20/20 classes consistent)", 3: " (verified by tools/diagrams/check_consistency.py 3: 29/29 classes consistent; the Swing superclasses JFrame, JPanel and AbstractTableModel are noted above the class name)"}[v],
              "Important attributes have a type and visibility, e.g. - capacity: int",
              "Main methods have parameters and a return type, e.g. + isAvailable(slot: TimeSlot): boolean",
              "Relationships between classes are drawn, with multiplicities at the target end",
              "The class that runs the scheduling algorithm is identifiable: Scheduler (generate) with ConstraintChecker",
              "The diagram is readable when printed on one A4 page (Appendix A, landscape)"]
    B.append(bullets([Raw("☑ " + esc(c)) for c in checks]))
    B.append("<h2>4. Class Descriptions</h2>")
    B.append(table(["Class", "Responsibility (one sentence)", "Key attributes", "Key methods", "Related classes"], {1: CLASSES_V1, 2: CLASSES_V2, 3: CLASSES_V3}[v], widths=["12%", "30%", "18%", "26%", "14%"]))
    B.append("<h2>5. Design Decisions</h2>")
    if v == 1:
        B.append(p("Not required in v1; the eight questions are answered in SDD v2 after the design review of Week 6."))
    else:
        B.append(table(["Question", "Our decision", "Why"], DECISIONS_V3 if v >= 3 else DECISIONS, widths=["20%", "45%", "35%"]))
    B.append("<h2>6. Automatic Scheduling Algorithm</h2><h3>6.1 Strategy</h3>")
    B.append(table(["Question", "Answer"], {1: ALGO_V1, 2: ALGO_V2, 3: ALGO_V3}[v], widths=["28%", "72%"]))
    B.append("<h3>6.2 Flowchart</h3>")
    B.append(p(Raw("Reduced view below; full-size version in Appendix B. Standard symbols: oval = start/end, parallelogram = input/output, rectangle = process, diamond = decision (every diamond has a yes and a no exit). Source files: docs/design/scheduling-flowchart-" + F + ".drawio and .png." + (" Compared with v2, elements 4, 9 and 11 name the soft-constraint steps of Code v5 (slot points, [WARN] lines, SC-03 gap check); the structure is unchanged, and the GUI runs the same algorithm." if v >= 3 else ""))))
    B.append(img(f"docs/design/scheduling-flowchart-{F}.png", 14.0))
    elems = ["1. Loading input data — parallelogram '1. Load input data' and the decision 'All files loaded?'",
             "2. Identifying fixed-time sessions — '2. Identify fixed-time sessions'" + (" and the loop 'Fixed-time session not yet processed?'" if v >= 2 else ""),
             "3. Selecting an unscheduled session — '3. Select the next unscheduled session' and 'Session selected?'",
             "4. Searching for an available time slot — '4. Search for the next candidate time slot' and 'Slot found?'",
             "5. Searching for a suitable room — '5. Search for the next suitable room' and 'Room found?'",
             "6. Checking scheduling constraints — '6. Check the hard constraints HC-01 … HC-09'",
             "7. Detecting conflicts — decision '7. Conflict detected?'",
             "8. Trying alternatives — '8. Try alternative: next room' (loop to 5) and '8. Try alternative: next time slot' (loop to 4)",
             "9. Recording successful assignments — '9. Record the assignment'" + (" (also in the fixed-time loop)" if v >= 2 else ""),
             "10. Reporting unscheduled sessions — '10. Record the session as unscheduled …'" + (" and '10. Report CONSTRAINT problem' for fixed-time sessions" if v >= 2 else ""),
             "11. Completing the timetable generation process — '11. Complete timetable generation'" + (" (SC-03 gap check, summary)" if v >= 3 else "") + " → End"]
    B.append(bullets([Raw("☑ " + esc(e)) for e in elems]))
    B.append("<h3>6.3 Pseudocode (optional)</h3>")
    if v == 1:
        B.append(p("Not included in v1."))
    else:
        B.append("<pre>" + esc("""generate(store):
    timetable = new Timetable()
    sessions  = all T and L blocks of all courses            // Course.createSessions
    remaining = []
    for session in sessions:                                  // phase 1: fixed-time sessions
        request = mandatory FIXED_TIME request of session
        if request == null: remaining.add(session); continue
        rooms = candidateRooms(session)  (or only the requested room)
        placed = false
        for room in rooms:
            if checker.checkAll(session, request.slot, room, timetable, store) is empty:
                session.assign(request.slot, room); timetable.addScheduled(session); placed = true; break
        if not placed: timetable.addUnscheduled(session, CONSTRAINT, "fixed time violates HC-xx")
    sort remaining by length desc, students desc, code         // sortSessions
    for session in remaining:                                 // phase 2
        rooms = candidateRooms(session)
        if rooms is empty: timetable.addUnscheduled(session, NO_ROOM, "no <type> with capacity >= n"); continue
        placed = false; attempts = 0
        for slot in candidateSlots(session):
            for room in rooms:
                violations = checker.checkAll(session, slot, room, timetable, store)
                if violations is empty:
                    session.assign(slot, room); timetable.addScheduled(session)
                    checkSoftConstraints(session, store, timetable); placed = true; break
                attempts++
            if placed: break
        if not placed: timetable.addUnscheduled(session, CONSTRAINT, last violation)
    return timetable""" + ("""

candidateSlots(session):                                      // Code v5: preferences change the order only
    slots = all starts Mon 09:00 .. Fri with start + length <= 17, Monday first
    points[slot] = 4 if slot == preferred FIXED_TIME request of session
                 + 2 if session is a laboratory block without LAB_BEFORE_THEORY
                        and slot starts after the placed theory block (SC-01)
                 + 1 if the instructor prefers slot (SC-02)
    return slots sorted by points descending (stable sort)

checkSoftConstraints(session):   warnings = softChecker.checkSession(session)   // SC-01, SC-02 texts
                                 print "[WARN] " + w; timetable.addWarning(w)
at the end of generate():        for every year and day: softChecker.checkGaps(timetable, year, day)   // SC-03""" if v >= 3 else "")) + "</pre>")
    B.append("<h3>6.4 Where Each Hard Constraint Is Checked</h3>")
    if v == 1:
        B.append(p("Not required in v1. In v1 all hard constraints are checked inside ConstraintChecker.isValid; the split into one method per constraint is made in v2."))
    else:
        B.append(table(["ID", "Constraint", "Checked in (Class.method)", "Code version"], HC_WHERE_V3 if v >= 3 else HC_WHERE, widths=["8%", "20%", "47%", "25%"] if v >= 3 else ["8%", "20%", "52%", "20%"]))
    B.append("<h3>6.5 Known Limitations</h3>")
    if v == 1:
        B.append(p("To be described in v2."))
    else:
        B.append(bullets([
            "First-fit without backtracking: a session placed early can occupy the only room or slot that a later session needs. Example with the sample data: SENG101-T (70 students) takes A101 on Monday 09:00; if a later 3-hour session of another year group with more than 40 students had an instructor who is only available on Monday morning, it would stay unassigned although swapping the two sessions would work.",
            "Fixed-time sessions are placed first and never moved; a mandatory request that conflicts with another fixed-time session is reported, even if moving one of them would give a valid timetable.",
            ("The slot order (Monday first) fills Monday and Tuesday mornings before the rest of the week; SC-01 and SC-02 only reorder candidates and SC-03 gaps are reported, not repaired, so a valid timetable with fewer warnings may exist. The coordinator can remove a gap with option 6; the program does not propose the move." if v >= 3 else
             "The slot order (Monday first) fills Monday and Tuesday mornings before the rest of the week; SC-03 (gaps) and SC-02 (preferences) only reorder candidates, so a valid timetable with fewer warnings may exist."),
            "A mandatory SPECIFIC_ROOM request is tried only in that room; the algorithm does not propose another room when the requested one is never free.",
            "Blocks are never split, so a 3-hour block for a year group whose only free hours are 09:00–10:00 and 11:00–13:00 stays unassigned even though three single hours are free."]
            + (["The suggested time of the classroom request (Scheduler.suggestTime) is the first slot at which the year group and the instructor are free; it does not look at rooms, because by definition no suitable room exists for a NO ROOM session.",
                "Manual modification checks the hard constraints and reports the soft-constraint warnings of the new position, but it does not list the free slots or rooms; the coordinator reads them from the Screen 4 grid."] if v >= 3 else [])))
    B.append("<h2>7. Conflict Detection and Handling</h2>")
    if v == 1:
        B.append(p("To be completed in v2."))
    else:
        B.append(table(["Problem", "Detected in (Class.method)", "What the algorithm does", "What the user sees"], CONFLICTS_V3 if v >= 3 else CONFLICTS, widths=["18%", "27%", "25%", "30%"]))
    B.append("<h2>8. User Interface Design</h2>")
    if v == 1:
        B.append(p("To be completed in v2. The planned menu follows Screen 1 of the assignment."))
    else:
        B.append(table(["Menu option", "What it does", "Requirement IDs", "Class.method called"], MENU_V3 if v >= 3 else MENU, widths=["20%", "36%", "18%", "26%"]))
        if v >= 3:
            B.append("<h3>8.1 Graphical interface (Final)</h3>")
            B.append(p("java -cp out GuiMain opens one window: the menu options as buttons on the left (same numbers and names as Screen 1), one card per screen in the centre, a status bar at the bottom ('Data: 6 courses, … | timetable: 7 scheduled, 3 unscheduled, 0 warnings'). Each button calls a MainWindow method that mirrors the ConsoleMenu method of the same name; the checks 'No input data loaded. Please use option 1 first.' and 'No timetable yet. Please generate one with option 2 first.' appear as error dialogs. Red marks every conflict: [FAIL] lines, unscheduled sessions, the [X] lines of a rejected modification, and a grid cell with two sessions of the same year group. Screens 6 and 7 are forms (ModifyPanel, ClassroomRequestPanel) that call the same AssignmentEditor, Scheduler and ReportWriter methods as the console; confirmations are Yes/No dialogs."))
            B.append(table(["Button", "MainWindow method → classes called", "What the window shows"], GUI_MENU, widths=["20%", "40%", "40%"]))
    B.append("<h2>9. Requirements Traceability</h2>")
    if v == 1:
        B.append(p("Starts in v2."))
    else:
        if v >= 3:
            B.append(p("Status at Code v6 (Final): 'implemented' names the code version that completed the requirement; 'tested' refers to the scenarios of tests/run_tests.sh (TC-01 … TC-14 numbered as in the Test Results template, TC-15 … TC-21 added by the team; TC-19 is the GUI smoke test tests/GuiSmokeTest.java), all PASS, documented in docs/testing/Test-Results.pdf. No requirement is still planned."))
            B.append(table(["Requirement", "Implemented in (Class.method)", "Test case(s)", "Status (planned / implemented / tested)"], TRACE_V3, widths=["15%", "40%", "12%", "33%"]))
        else:
            B.append(p("Status at Code v1 (skeleton): 'implemented' means the method exists and works; 'planned' names the code version that will implement it. Test cases TC-01 … TC-14 are the scenarios of the Test Results template; TC-15 (invalid menu option, NFR-02) is added by the team."))
            B.append(table(["Requirement", "Implemented in (Class.method)", "Test case(s)", "Status (planned / implemented / tested)"], TRACE, widths=["17%", "43%", "15%", "25%"]))
    B.append("<h2>10. Changes from the Previous Version</h2>")
    if v == 1:
        B.append(p("Not applicable: this is the first version."))
    else:
        B.append(table(["Element", "Change", "Reason"], CHANGES_V3 if v >= 3 else CHANGES_V2, widths=["24%", "32%", "44%"]))
    extra = [("Claude Code (Anthropic, model Claude Fable 5.1), used by member 1 in VS Code (Final, 16.12.2026)",
              "Implementing, on top of the Code v4 classes, SoftConstraintChecker, AssignmentEditor, the Scheduler / ReportWriter / Timetable / ConsoleMenu changes of Code v5 and v6 and the seven Swing classes; writing tests/GuiSmokeTest.java and the new scenarios of tests/run_tests.sh; the class diagram v3 and flowchart v3 models; the text of Sections 2, 4, 5, 6, 7, 8, 9 and 10 of this Final version.",
              "Checks run in the session: tests/run_tests.sh (21 scenarios, all PASS, see docs/testing/Test-Results.pdf); every window screen captured as an image and inspected; tools/diagrams/check_consistency.py 3 reports CONSISTENT (29 classes); the v1/v2 documents were regenerated from the changed generator and found byte-identical. Still pending before submission: review of every new class and of this document by both members (member 2 details not yet added).")] if v == 3 else []
    B.append(ai_declaration("Drafting the class descriptions, design decisions, algorithm answers, pseudocode and tables from the Java code and the assignment; generating the class diagram and flowchart images and draw.io files with tools/diagrams/make_diagrams.py; exporting to PDF.", extra))
    B.append("<h2>Appendix A — Class diagram (full page)</h2>" + p("The following page shows the class diagram in landscape format."))
    B.append("<h2>Appendix B — Scheduling flowchart (full page)</h2>" + p("The page after the class diagram shows the flowchart in landscape format."))
    return page(f"SDD {V} - Team 24", "\n".join(B))
