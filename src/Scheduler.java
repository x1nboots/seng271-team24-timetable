import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Runs the automatic timetable generation (assignment Section 3.8, Screen 3) in two steps:
 * step 1 places the sessions with a mandatory fixed-time request at exactly the requested
 * time (or reports them), step 2 places the remaining sessions with a first-fit search over
 * the time slots of the week and the suitable rooms (SDD Section 6). Nothing that has been
 * placed is ever moved again (no backtracking). One result line per session is printed
 * while the algorithm runs (FR-30).
 */
public class Scheduler {

    private final ConstraintChecker checker;

    public Scheduler(ConstraintChecker checker) {
        this.checker = checker;
    }

    /** Builds a timetable for all courses in the data store. */
    public Timetable generate(DataStore store) {
        Timetable timetable = new Timetable();
        List<Session> sessions = collectSessions(store);
        System.out.println("Step 1/2: Processing fixed-time requests...");
        List<Session> remaining = placeFixedTimeSessions(sessions, store, timetable);
        System.out.println("Step 2/2: Scheduling remaining sessions...");
        sortSessions(remaining);
        placeRemainingSessions(remaining, store, timetable);
        return timetable;
    }

    /** Flowchart step 1: creates the T and L blocks of every course. */
    private List<Session> collectSessions(DataStore store) {
        List<Session> sessions = new ArrayList<>();
        for (Course course : store.getCourses().values()) {
            sessions.addAll(course.createSessions());
        }
        return sessions;
    }

    /**
     * Flowchart steps 2-3: places every session that has a mandatory FIXED_TIME request at the
     * requested time (sessions in course order, T before L). The candidate rooms are tried in
     * order; if no room satisfies all hard constraints at that time the session is recorded as
     * a CONSTRAINT problem naming the violation of the room that came closest, and it is never
     * moved (FR-13, FR-29, HC-08).
     * @return the sessions that still have to be placed in step 2.
     */
    private List<Session> placeFixedTimeSessions(List<Session> sessions, DataStore store, Timetable timetable) {
        List<Session> remaining = new ArrayList<>();
        for (Session session : sessions) {
            SpecialRequest fixed = findFixedTimeRequest(session, store);
            if (fixed == null) {
                remaining.add(session);
                continue;
            }
            TimeSlot slot = fixed.getSlot();
            List<Room> rooms = candidateRooms(session, store);
            if (rooms.isEmpty()) {
                fail(session, ProblemType.NO_ROOM, noRoomReason(session, store), timetable);
                continue;
            }
            List<String> bestViolations = null;   // violations of the room that came closest (fewest problems)
            boolean placed = false;
            for (Room room : rooms) {
                List<String> violations = checker.checkAll(session, slot, room, timetable, store);
                if (violations.isEmpty()) {
                    session.assign(slot, room);
                    timetable.addScheduled(session);
                    checkSoftConstraints(session, store, timetable);
                    System.out.println("  [OK]   " + session.getId() + " " + slot + " " + room.getId()
                            + "    (fixed by request)");
                    placed = true;
                    break;
                }
                if (bestViolations == null || violations.size() < bestViolations.size()) {
                    bestViolations = violations;
                }
            }
            if (!placed) {
                fail(session, ProblemType.CONSTRAINT, "Fixed time " + slot + " violates " + bestViolations.get(0), timetable);
            }
        }
        return remaining;
    }

    /** Returns the mandatory FIXED_TIME request of the session, or null. */
    private SpecialRequest findFixedTimeRequest(Session session, DataStore store) {
        for (SpecialRequest r : store.getRequests()) {
            if (r.getType() == RequestType.FIXED_TIME && r.isMandatory() && r.appliesTo(session)) {
                return r;
            }
        }
        return null;
    }

    /**
     * Decides the processing order of the remaining sessions: longest blocks first, then the
     * largest courses, then by course code (theory before laboratory). Long and large sessions
     * are the hardest to place, so they get the first choice of slots and rooms.
     */
    private void sortSessions(List<Session> sessions) {
        sessions.sort((a, b) -> {
            if (a.getLength() != b.getLength()) {
                return b.getLength() - a.getLength();                                   // longer first
            }
            if (a.getCourse().getStudents() != b.getCourse().getStudents()) {
                return b.getCourse().getStudents() - a.getCourse().getStudents();       // larger first
            }
            int byCode = a.getCourse().getCode().compareTo(b.getCourse().getCode());
            return byCode != 0 ? byCode : a.getType().compareTo(b.getType());           // T before L
        });
    }

    /**
     * Flowchart steps 4-10: tries to place every remaining session. A session for which no
     * room of the required type with enough capacity exists at all is recorded as NO ROOM
     * at once (FR-28); every other session goes through the slot/room search of tryToPlace.
     */
    private void placeRemainingSessions(List<Session> sessions, DataStore store, Timetable timetable) {
        for (Session session : sessions) {
            if (candidateRooms(session, store).isEmpty()) {
                fail(session, ProblemType.NO_ROOM, noRoomReason(session, store), timetable);
            } else {
                tryToPlace(session, store, timetable);
            }
        }
    }

    /**
     * Flowchart steps 5-9 for one session: tries the candidate slots in order and, for each slot,
     * the candidate rooms in order; the first combination without a hard-constraint violation wins
     * (FR-14, FR-15). When every combination is rejected the session is recorded as a CONSTRAINT
     * problem with the violation that occurred most often (FR-16).
     * @return true if the session was assigned.
     */
    private boolean tryToPlace(Session session, DataStore store, Timetable timetable) {
        List<Room> rooms = candidateRooms(session, store);
        Map<String, Integer> violationCount = new LinkedHashMap<>();   // "HC-03 Year-group conflict" -> how often
        Map<String, String> violationExample = new LinkedHashMap<>();  // same key -> first full message
        int attempts = 0;
        for (TimeSlot slot : candidateSlots(session, store)) {
            for (Room room : rooms) {
                List<String> violations = checker.checkAll(session, slot, room, timetable, store);
                if (violations.isEmpty()) {
                    session.assign(slot, room);
                    timetable.addScheduled(session);
                    checkSoftConstraints(session, store, timetable);
                    String note = attempts == 0 ? "" : "    (after " + attempts + " rejected attempts)";
                    if (findSpecificRoomRequest(session, store) != null) {
                        note += "    (special request: must use " + room.getId() + ")";
                    }
                    System.out.println("  [OK]   " + session.getId() + " " + slot + " " + room.getId() + note);
                    return true;
                }
                attempts++;
                for (String v : violations) {
                    String key = v.substring(0, v.indexOf(':'));     // e.g. "HC-03 Year-group conflict"
                    violationCount.put(key, violationCount.getOrDefault(key, 0) + 1);
                    violationExample.putIfAbsent(key, v);
                }
            }
        }
        String topKey = null;
        for (String key : violationCount.keySet()) {
            if (topKey == null || violationCount.get(key) > violationCount.get(topKey)) {
                topKey = key;
            }
        }
        String reason = "No valid time slot and room: all " + attempts + " slot/room combinations rejected";
        if (topKey != null) {
            reason += ", most often by " + topKey + " (" + violationCount.get(topKey) + "x), e.g. "
                    + violationExample.get(topKey).substring(topKey.length() + 2);
        }
        fail(session, ProblemType.CONSTRAINT, reason, timetable);
        return false;
    }

    /**
     * Flowchart step 5: every possible start of the block, Monday 09:00 first, then later hours
     * and later days; only starts where the whole block ends by 17:00 are listed (HC-04). If the
     * instructor has preferred periods, or the session has a preferred FIXED_TIME request, the
     * slots that satisfy those preferences are moved to the front of the list (SC-02).
     */
    private List<TimeSlot> candidateSlots(Session session, DataStore store) {
        List<TimeSlot> preferred = new ArrayList<>();
        List<TimeSlot> others = new ArrayList<>();
        Instructor instructor = store.getInstructor(session.getCourse().getInstructorId());
        TimeSlot wish = null;                      // preferred (not mandatory) fixed time, if any
        for (SpecialRequest r : store.getRequests()) {
            if (r.getType() == RequestType.FIXED_TIME && !r.isMandatory() && r.appliesTo(session)) {
                wish = r.getSlot();
            }
        }
        for (Day day : Day.values()) {
            for (int start = TimeSlot.WORK_START; start + session.getLength() <= TimeSlot.WORK_END; start++) {
                TimeSlot slot = new TimeSlot(day, start, session.getLength());
                boolean likesIt = instructor == null || instructor.prefers(slot);
                if (wish != null && (wish.getDay() != day || wish.getStartHour() != start)) {
                    likesIt = false;
                }
                if (likesIt) {
                    preferred.add(slot);
                } else {
                    others.add(slot);
                }
            }
        }
        preferred.addAll(others);
        return preferred;
    }

    /**
     * Flowchart step 6: the rooms of the required type with enough capacity (HC-05, HC-06),
     * smallest suitable room first so that big rooms stay free for big courses. A mandatory
     * SPECIFIC_ROOM request reduces the list to that one room. An empty list means NO ROOM.
     */
    private List<Room> candidateRooms(Session session, DataStore store) {
        List<Room> rooms = new ArrayList<>();
        SpecialRequest specific = findSpecificRoomRequest(session, store);
        if (specific != null) {
            Room room = store.getRoom(specific.getRoomId());
            if (room != null) {
                rooms.add(room);           // even if unsuitable: the checker then reports HC-05/HC-06
            }
            return rooms;
        }
        for (Room room : store.getRooms().values()) {
            if (room.isSuitableFor(session)) {
                rooms.add(room);
            }
        }
        rooms.sort((a, b) -> a.getCapacity() != b.getCapacity()
                ? a.getCapacity() - b.getCapacity() : a.getId().compareTo(b.getId()));
        return rooms;
    }

    /** SC-01 to SC-04: adds a warning to the timetable for every soft constraint the assignment violates. Planned for Code v5. */
    private void checkSoftConstraints(Session session, DataStore store, Timetable timetable) {
        // planned for Code v5 (Code v4 only orders the candidate slots by the instructor's preferences)
    }

    // ---------------------------------------------------------------- helpers

    /** Returns the mandatory SPECIFIC_ROOM request of the session, or null. */
    private SpecialRequest findSpecificRoomRequest(Session session, DataStore store) {
        for (SpecialRequest r : store.getRequests()) {
            if (r.getType() == RequestType.SPECIFIC_ROOM && r.isMandatory() && r.appliesTo(session)) {
                return r;
            }
        }
        return null;
    }

    /** Reason text for a NO ROOM problem: no room of the type at all (HC-06) or none big enough (HC-05). */
    private String noRoomReason(Session session, DataStore store) {
        String type = session.getRequiredRoomType().name().toLowerCase();
        boolean typeExists = false;
        for (Room room : store.getRooms().values()) {
            if (room.getType() == session.getRequiredRoomType()) {
                typeExists = true;
            }
        }
        if (!typeExists) {
            return "HC-06: no " + type + " exists in the rooms file";
        }
        return "HC-05: no " + type + " with capacity >= " + session.getCourse().getStudents();
    }

    /** Records an unscheduled session and prints its [FAIL] line. */
    private void fail(Session session, ProblemType type, String reason, Timetable timetable) {
        timetable.addUnscheduled(new UnscheduledSession(session, type, reason));
        System.out.println("  [FAIL] " + session.getId() + " " + reason);
    }
}
