import java.util.ArrayList;
import java.util.List;

/**
 * Checks the soft constraints SC-01 to SC-03 (SRS Section 4.2). A violated soft constraint never
 * prevents an assignment; it only produces a warning text that starts with the constraint id.
 * SC-04 (consecutive hours) always holds because a block is one TimeSlot of consecutive hours.
 * Used by the Scheduler after every assignment and by the AssignmentEditor for manual changes.
 */
public class SoftConstraintChecker {

    /** Smallest gap (free hours between two sessions of a year group on one day) that is reported. */
    public static final int GAP_HOURS = 2;

    /** SC-01 and SC-02 for one scheduled session (empty list = no warning). */
    public List<String> checkSession(Session session, DataStore store, Timetable timetable) {
        List<String> warnings = new ArrayList<>();
        addIfPresent(warnings, checkTheoryBeforeLab(session, store, timetable));
        addIfPresent(warnings, checkInstructorPreference(session, store));
        addIfPresent(warnings, checkPreferredTime(session, store));
        return warnings;
    }

    /**
     * SC-01: the laboratory block should start after the theory block of the same course ends
     * (later in the week, or later on the same day). Checked as soon as both blocks are placed;
     * a LAB_BEFORE_THEORY request switches the check off for that course.
     */
    public String checkTheoryBeforeLab(Session session, DataStore store, Timetable timetable) {
        Course course = session.getCourse();
        for (SpecialRequest r : store.getRequests()) {
            if (r.getType() == RequestType.LAB_BEFORE_THEORY && r.getCourseCode().equals(course.getCode())) {
                return null;
            }
        }
        Session theory = timetable.findScheduled(course.getCode() + "-" + SessionType.THEORY.getSuffix());
        Session lab = timetable.findScheduled(course.getCode() + "-" + SessionType.LABORATORY.getSuffix());
        if (theory == null || lab == null || (session != theory && session != lab)) {
            return null;
        }
        if (!startsAfter(lab.getAssignedSlot(), theory.getAssignedSlot())) {
            return "SC-01 Theory before laboratory: " + lab.getId() + " (" + lab.getAssignedSlot()
                    + ") is before " + theory.getId() + " (" + theory.getAssignedSlot() + ")";
        }
        return null;
    }

    /** SC-02: if the instructor has preferred periods, the slot should overlap one of them. */
    public String checkInstructorPreference(Session session, DataStore store) {
        Instructor instructor = store.getInstructor(session.getCourse().getInstructorId());
        if (instructor == null || instructor.prefers(session.getAssignedSlot())) {
            return null;
        }
        List<String> periods = new ArrayList<>();
        for (TimeSlot p : instructor.getPreferredSlots()) {
            periods.add(p.toString());
        }
        return "SC-02 Instructor preferences: " + session.getId() + " placed on " + session.getAssignedSlot()
                + "; " + instructor.getName() + " prefers " + String.join(", ", periods);
    }

    /** SC-02 (special requests): a preferred FIXED_TIME request that could not be met. */
    public String checkPreferredTime(Session session, DataStore store) {
        for (SpecialRequest r : store.getRequests()) {
            if (r.getType() == RequestType.FIXED_TIME && !r.isMandatory() && r.appliesTo(session)) {
                TimeSlot wanted = r.getSlot();
                TimeSlot slot = session.getAssignedSlot();
                if (wanted.getDay() != slot.getDay() || wanted.getStartHour() != slot.getStartHour()) {
                    return "SC-02 Preferred time: " + session.getId() + " placed on " + slot
                            + "; the preferred request asked for " + wanted;
                }
            }
        }
        return null;
    }

    /**
     * SC-03: free hours between two sessions of one year group on one day. Every gap of at least
     * GAP_HOURS hours gives one warning; the day is looked at as a whole, so the list is
     * recomputed whenever the timetable changes.
     */
    public List<String> checkGaps(Timetable timetable, int year, Day day) {
        boolean[] busy = new boolean[TimeSlot.WORK_END];
        for (Session s : timetable.getSessionsForYear(year)) {
            TimeSlot slot = s.getAssignedSlot();
            if (slot.getDay() == day) {
                for (int h = Math.max(slot.getStartHour(), 0); h < Math.min(slot.getEndHour(), TimeSlot.WORK_END); h++) {
                    busy[h] = true;
                }
            }
        }
        List<String> warnings = new ArrayList<>();
        int lastBusy = -1;
        for (int h = TimeSlot.WORK_START; h < TimeSlot.WORK_END; h++) {
            if (busy[h]) {
                if (lastBusy >= 0 && h - lastBusy - 1 >= GAP_HOURS) {
                    warnings.add("SC-03 Avoiding gaps: Year " + year + " has a " + (h - lastBusy - 1) + "-hour gap on "
                            + day.getShortName() + String.format(" %02d:00-%02d:00", lastBusy + 1, h));
                }
                lastBusy = h;
            }
        }
        return warnings;
    }

    /** All soft-constraint warnings of a whole timetable (SC-01, SC-02 per session, then SC-03 per year and day). */
    public List<String> checkTimetable(Timetable timetable, DataStore store) {
        List<String> warnings = new ArrayList<>();
        for (Session s : timetable.getScheduledSessions()) {
            for (String w : checkSession(s, store, timetable)) {
                if (!warnings.contains(w)) {        // SC-01 is found from both blocks of the course
                    warnings.add(w);
                }
            }
        }
        warnings.addAll(checkAllGaps(timetable));
        return warnings;
    }

    /** SC-03 for every year group and day. */
    public List<String> checkAllGaps(Timetable timetable) {
        List<String> warnings = new ArrayList<>();
        for (int year = 1; year <= 4; year++) {
            for (Day day : Day.values()) {
                warnings.addAll(checkGaps(timetable, year, day));
            }
        }
        return warnings;
    }

    /** True if slot a starts after slot b has ended (later day, or same day and later hour). */
    public static boolean startsAfter(TimeSlot a, TimeSlot b) {
        if (a.getDay() != b.getDay()) {
            return a.getDay().ordinal() > b.getDay().ordinal();
        }
        return a.getStartHour() >= b.getEndHour();
    }

    private void addIfPresent(List<String> warnings, String warning) {
        if (warning != null) {
            warnings.add(warning);
        }
    }
}
