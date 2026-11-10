import java.util.ArrayList;
import java.util.List;

/** One instructor (Section 3.2): assigned courses, unavailable slots and preferred teaching times. */
public class Instructor {

    private final String id;
    private final String name;
    private final List<String> courseCodes;          // assigned courses
    private final List<TimeSlot> unavailableSlots;   // HC-07
    private final List<TimeSlot> preferredSlots;     // SC-02 (may be empty)

    public Instructor(String id, String name) {
        this.id = id;
        this.name = name;
        this.courseCodes = new ArrayList<>();
        this.unavailableSlots = new ArrayList<>();
        this.preferredSlots = new ArrayList<>();
    }

    public String getId() {
        return id;
    }

    public String getName() {
        return name;
    }

    public List<String> getCourseCodes() {
        return courseCodes;
    }

    public List<TimeSlot> getUnavailableSlots() {
        return unavailableSlots;
    }

    public List<TimeSlot> getPreferredSlots() {
        return preferredSlots;
    }

    public void addCourseCode(String courseCode) {
        if (!courseCodes.contains(courseCode)) {
            courseCodes.add(courseCode);
        }
    }

    public void addUnavailableSlot(TimeSlot slot) {
        unavailableSlots.add(slot);
    }

    public void addPreferredSlot(TimeSlot slot) {
        preferredSlots.add(slot);
    }

    /** HC-07: true if no unavailable period overlaps the given slot. */
    public boolean isAvailable(TimeSlot slot) {
        for (TimeSlot busy : unavailableSlots) {
            if (busy.overlaps(slot)) {
                return false;
            }
        }
        return true;
    }

    /** SC-02: true if there are no preferences, or the slot overlaps a preferred period. */
    public boolean prefers(TimeSlot slot) {
        if (preferredSlots.isEmpty()) {
            return true;
        }
        for (TimeSlot p : preferredSlots) {
            if (p.overlaps(slot)) {
                return true;
            }
        }
        return false;
    }

    @Override
    public String toString() {
        return id + " " + name;
    }
}
