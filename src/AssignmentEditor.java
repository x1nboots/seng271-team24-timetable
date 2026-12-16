import java.util.List;

/**
 * Manual timetable modification (assignment Section 3.9, Screen 6): moves a scheduled session to
 * another day, time and room, places an unscheduled session by hand, or removes an assignment.
 * A change is checked with the same ConstraintChecker.checkAll as the automatic scheduling; a hard
 * constraint violation rejects it (FR-17, FR-22), a soft constraint violation is reported so that
 * the user can confirm (FR-35). Used by both ConsoleMenu and the GUI.
 */
public class AssignmentEditor {

    private final ConstraintChecker checker;
    private final SoftConstraintChecker softChecker;
    private final DataStore store;
    private final Timetable timetable;

    public AssignmentEditor(ConstraintChecker checker, SoftConstraintChecker softChecker,
                            DataStore store, Timetable timetable) {
        this.checker = checker;
        this.softChecker = softChecker;
        this.store = store;
        this.timetable = timetable;
    }

    /** Finds a scheduled or unscheduled session by id (e.g. SENG203-L), or null. */
    public Session findSession(String sessionId) {
        Session s = timetable.findScheduled(sessionId);
        if (s == null) {
            UnscheduledSession u = timetable.findUnscheduled(sessionId);
            s = u == null ? null : u.getSession();
        }
        return s;
    }

    /**
     * Hard-constraint check of a proposed assignment. The session's own current assignment is
     * taken out of the timetable for the check (otherwise it would conflict with itself) and
     * put back unchanged afterwards. Returns the violation messages; empty = the change is valid.
     */
    public List<String> checkMove(Session session, TimeSlot slot, Room room) {
        TimeSlot oldSlot = session.getAssignedSlot();
        Room oldRoom = session.getAssignedRoom();
        int index = detach(session);
        List<String> violations = checker.checkAll(session, slot, room, timetable, store);
        restore(session, oldSlot, oldRoom, index);
        return violations;
    }

    /**
     * Soft-constraint warnings the proposed assignment would cause (SC-01, SC-02 of the session and
     * SC-03 gaps of its year group on the new day). The change is applied temporarily and undone.
     */
    public List<String> previewWarnings(Session session, TimeSlot slot, Room room) {
        TimeSlot oldSlot = session.getAssignedSlot();
        Room oldRoom = session.getAssignedRoom();
        int index = detach(session);
        session.assign(slot, room);
        timetable.addScheduled(session);
        List<String> warnings = softChecker.checkSession(session, store, timetable);
        warnings.addAll(softChecker.checkGaps(timetable, session.getCourse().getYear(), slot.getDay()));
        timetable.remove(session);
        restore(session, oldSlot, oldRoom, index);
        return warnings;
    }

    /** Applies a checked move (or places an unscheduled session) and recomputes all warnings. */
    public void apply(Session session, TimeSlot slot, Room room) {
        int index = detach(session);
        session.assign(slot, room);
        if (index >= 0) {
            timetable.getScheduledSessions().add(index, session);   // keeps the order of the lists
        } else {
            timetable.addScheduled(session);
            timetable.removeUnscheduled(session);
        }
        timetable.setWarnings(softChecker.checkTimetable(timetable, store));
    }

    /** Removes an assignment; the session appears in the unscheduled list with the given reason (FR-23). */
    public void remove(Session session, String reason) {
        if (session.isScheduled()) {
            timetable.remove(session);
            timetable.addUnscheduled(new UnscheduledSession(session, ProblemType.CONSTRAINT, reason));
            timetable.setWarnings(softChecker.checkTimetable(timetable, store));
        }
    }

    /** Takes a scheduled session out of the list; returns its position, or -1 if it was unscheduled. */
    private int detach(Session session) {
        int index = timetable.getScheduledSessions().indexOf(session);
        if (index >= 0) {
            timetable.getScheduledSessions().remove(index);
        }
        return index;
    }

    /** Puts a detached session back at its old position with its old assignment. */
    private void restore(Session session, TimeSlot oldSlot, Room oldRoom, int index) {
        if (index >= 0) {
            session.assign(oldSlot, oldRoom);
            timetable.getScheduledSessions().add(index, session);
        } else {
            session.clearAssignment();
        }
    }
}
