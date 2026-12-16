import java.util.ArrayList;
import java.util.List;

/**
 * The result of scheduling: the assigned sessions, the sessions that could not be
 * placed, and the warnings produced on the way (soft constraints). The views per
 * year group, instructor or room are derived from the single list of scheduled sessions.
 */
public class Timetable {

    private final List<Session> scheduledSessions;
    private final List<UnscheduledSession> unscheduledSessions;
    private final List<String> warnings;

    public Timetable() {
        this.scheduledSessions = new ArrayList<>();
        this.unscheduledSessions = new ArrayList<>();
        this.warnings = new ArrayList<>();
    }

    public void addScheduled(Session session) {
        scheduledSessions.add(session);
    }

    public void addUnscheduled(UnscheduledSession unscheduled) {
        unscheduledSessions.add(unscheduled);
    }

    public void addWarning(String warning) {
        warnings.add(warning);
    }

    public List<Session> getScheduledSessions() {
        return scheduledSessions;
    }

    public List<UnscheduledSession> getUnscheduledSessions() {
        return unscheduledSessions;
    }

    public List<String> getWarnings() {
        return warnings;
    }

    /** Sessions of one year group (weekly timetable view, Screen 4). */
    public List<Session> getSessionsForYear(int year) {
        List<Session> result = new ArrayList<>();
        for (Session s : scheduledSessions) {
            if (s.getCourse().getYear() == year) {
                result.add(s);
            }
        }
        return result;
    }

    /** Sessions taught by one instructor. */
    public List<Session> getSessionsForInstructor(String instructorId) {
        List<Session> result = new ArrayList<>();
        for (Session s : scheduledSessions) {
            if (s.getCourse().getInstructorId().equals(instructorId)) {
                result.add(s);
            }
        }
        return result;
    }

    /** Sessions held in one room. */
    public List<Session> getSessionsForRoom(String roomId) {
        List<Session> result = new ArrayList<>();
        for (Session s : scheduledSessions) {
            if (s.getAssignedRoom().getId().equals(roomId)) {
                result.add(s);
            }
        }
        return result;
    }

    /** The session of a year group that covers the given day and hour, or null (one grid cell of Screen 4). */
    public Session getSessionAt(int year, Day day, int hour) {
        for (Session s : getSessionsForYear(year)) {
            TimeSlot slot = s.getAssignedSlot();
            if (slot.getDay() == day && hour >= slot.getStartHour() && hour < slot.getEndHour()) {
                return s;
            }
        }
        return null;
    }

    /** Finds a scheduled session by its id (e.g. SENG203-L), or null. */
    public Session findScheduled(String sessionId) {
        for (Session s : scheduledSessions) {
            if (s.getId().equals(sessionId)) {
                return s;
            }
        }
        return null;
    }

    /** Removes a session from the timetable (Section 3.9, "remove an assignment"). */
    public void remove(Session session) {
        scheduledSessions.remove(session);
        session.clearAssignment();
    }

    /** Finds an unscheduled session by its id (e.g. SENG201-L), or null. */
    public UnscheduledSession findUnscheduled(String sessionId) {
        for (UnscheduledSession u : unscheduledSessions) {
            if (u.getSession().getId().equals(sessionId)) {
                return u;
            }
        }
        return null;
    }

    /** Takes a session out of the unscheduled list (when the coordinator places it by hand). */
    public void removeUnscheduled(Session session) {
        unscheduledSessions.removeIf(u -> u.getSession() == session);
    }

    /** The unscheduled sessions with a NO ROOM problem: the candidates for a classroom request (Screen 7). */
    public List<UnscheduledSession> getNoRoomSessions() {
        List<UnscheduledSession> result = new ArrayList<>();
        for (UnscheduledSession u : unscheduledSessions) {
            if (u.getProblemType() == ProblemType.NO_ROOM) {
                result.add(u);
            }
        }
        return result;
    }

    /** Every session the timetable knows, scheduled first, then unscheduled (for selection lists). */
    public List<Session> getAllSessions() {
        List<Session> result = new ArrayList<>(scheduledSessions);
        for (UnscheduledSession u : unscheduledSessions) {
            result.add(u.getSession());
        }
        return result;
    }

    /** Replaces the warning list (after a manual change all soft constraints are checked again). */
    public void setWarnings(List<String> newWarnings) {
        warnings.clear();
        warnings.addAll(newWarnings);
    }
}
