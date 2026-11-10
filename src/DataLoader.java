import java.util.ArrayList;
import java.util.List;

/**
 * Reads and validates the input files (FR-01, FR-02).
 * Code v1 only declares the methods; file parsing is implemented in Code v2.
 */
public class DataLoader {

    private final List<String> warnings;

    public DataLoader() {
        this.warnings = new ArrayList<>();
    }

    public List<String> getWarnings() {
        return warnings;
    }

    /**
     * Loads all four input files from the given folder into the data store.
     * @return true if the data store is ready for scheduling.
     */
    public boolean loadAll(DataStore store, String folder) {
        warnings.clear();
        store.clear();
        boolean ok = loadCourses(store, folder + "/courses.csv");
        ok &= loadInstructors(store, folder + "/instructors.txt");
        ok &= loadRooms(store, folder + "/rooms.csv");
        ok &= loadRequests(store, folder + "/constraints.txt");
        store.setLoaded(ok);
        return ok;
    }

    /** Reads data/courses.csv (CSV). Planned for Code v2. */
    public boolean loadCourses(DataStore store, String path) {
        warnings.add("Reading " + path + " is not implemented in Code v1.");
        return false;
    }

    /** Reads data/instructors.txt (TXT). Planned for Code v2. */
    public boolean loadInstructors(DataStore store, String path) {
        warnings.add("Reading " + path + " is not implemented in Code v1.");
        return false;
    }

    /** Reads data/rooms.csv (CSV). Planned for Code v2. */
    public boolean loadRooms(DataStore store, String path) {
        warnings.add("Reading " + path + " is not implemented in Code v1.");
        return false;
    }

    /** Reads data/constraints.txt (TXT). Planned for Code v2. */
    public boolean loadRequests(DataStore store, String path) {
        warnings.add("Reading " + path + " is not implemented in Code v1.");
        return false;
    }

    /** Converts a day and "HH:00-HH:00" text into a TimeSlot; returns null if invalid. */
    public TimeSlot parseTimeSlot(String dayText, String timeText) {
        Day day = Day.fromText(dayText);
        if (day == null || timeText == null || !timeText.contains("-")) {
            return null;
        }
        try {
            String[] parts = timeText.split("-");
            int start = Integer.parseInt(parts[0].trim().split(":")[0]);
            int end = Integer.parseInt(parts[1].trim().split(":")[0]);
            if (end <= start) {
                return null;
            }
            return new TimeSlot(day, start, end - start);
        } catch (NumberFormatException | ArrayIndexOutOfBoundsException e) {
            return null;
        }
    }
}
