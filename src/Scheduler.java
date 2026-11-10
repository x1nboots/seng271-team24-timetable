import java.util.ArrayList;
import java.util.List;

/**
 * Runs the automatic timetable generation (Section 3.8, Screen 3) in two steps:
 * step 1 places the fixed-time sessions and checks their validity, step 2 places the
 * remaining sessions with a first-fit search over time slots and rooms.
 * Code v1 only contains the skeleton of this algorithm (SDD v2 section 6);
 * the search itself is planned for Code v3.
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
        List<Session> remaining = placeFixedTimeSessions(sessions, store, timetable);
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
     * Flowchart steps 2-3: identifies sessions with a mandatory fixed-time request and
     * places them at the requested time if all hard constraints hold; otherwise records
     * a CONSTRAINT problem. Returns the sessions that still have to be placed.
     * Planned for Code v3 (Code v1: every session is returned as remaining).
     */
    private List<Session> placeFixedTimeSessions(List<Session> sessions, DataStore store, Timetable timetable) {
        List<Session> remaining = new ArrayList<>();
        for (Session session : sessions) {
            SpecialRequest fixed = findFixedTimeRequest(session, store);
            if (fixed == null) {
                remaining.add(session);
            } else {
                remaining.add(session); // Code v1: placement planned for Code v3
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

    /** Decides the processing order of the remaining sessions: longest blocks and largest courses first. Planned for Code v3. */
    private void sortSessions(List<Session> sessions) {
        // planned for Code v3
    }

    /** Flowchart steps 4-10: tries to place every remaining session; records successes and failures. */
    private void placeRemainingSessions(List<Session> sessions, DataStore store, Timetable timetable) {
        for (Session session : sessions) {
            boolean placed = tryToPlace(session, store, timetable);
            if (!placed) {
                timetable.addUnscheduled(new UnscheduledSession(session, ProblemType.CONSTRAINT,
                        "No valid time slot and room found (search planned for Code v3)"));
            }
        }
    }

    /**
     * Flowchart steps 5-9 for one session: tries the candidate slots in order and, for each slot,
     * the candidate rooms in order; the first combination without a hard-constraint violation wins.
     * @return true if the session was assigned.
     */
    private boolean tryToPlace(Session session, DataStore store, Timetable timetable) {
        for (TimeSlot slot : candidateSlots(session, store)) {
            for (Room room : candidateRooms(session, store)) {
                List<String> violations = checker.checkAll(session, slot, room, timetable, store);
                if (violations.isEmpty()) {
                    session.assign(slot, room);
                    timetable.addScheduled(session);
                    checkSoftConstraints(session, store, timetable);
                    return true;
                }
            }
        }
        return false;
    }

    /** Flowchart step 5: candidate slots, Monday 09:00 first, then later hours and days. Planned for Code v3. */
    private List<TimeSlot> candidateSlots(Session session, DataStore store) {
        return new ArrayList<>(); // planned for Code v3
    }

    /** Flowchart step 6: rooms of the right type and capacity, smallest suitable room first. Planned for Code v3. */
    private List<Room> candidateRooms(Session session, DataStore store) {
        return new ArrayList<>(); // planned for Code v3
    }

    /** SC-01 to SC-04: adds a warning to the timetable for every soft constraint the assignment violates. Planned for Code v5. */
    private void checkSoftConstraints(Session session, DataStore store, Timetable timetable) {
        // planned for Code v5
    }
}
