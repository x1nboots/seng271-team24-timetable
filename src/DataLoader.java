import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Reads and validates the four input files (FR-01 to FR-07) and fills the DataStore.
 * Every faulty record produces one warning "file, line n: problem -> record skipped"
 * and loading continues with the next line (FR-02, NFR-01). A missing file is
 * reported and makes loadAll return false (FR-06).
 *
 * File formats (SRS Section 5): CSV files have a header line and use ","; TXT files
 * use "|". Lines starting with # and empty lines are ignored in every file.
 * A period is written "Day HH:00-HH:00"; several periods are separated by ";"; "-" = none.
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
     * Instructors and rooms are read first, so that courses and requests can be
     * checked against them (FR-07).
     * @return true if all four files could be read (the data store is ready for scheduling).
     */
    public boolean loadAll(DataStore store, String folder) {
        warnings.clear();
        store.clear();
        boolean ok = loadInstructors(store, folder + "/instructors.txt");
        ok &= loadRooms(store, folder + "/rooms.csv");
        ok &= loadCourses(store, folder + "/courses.csv");
        ok &= loadRequests(store, folder + "/constraints.txt");
        store.setLoaded(ok);
        return ok;
    }

    /** Reads data/courses.csv (CSV): code,title,year,instructorId,theoryHours,labHours,students,roomType. */
    public boolean loadCourses(DataStore store, String path) {
        List<String> lines = readLines(path);
        if (lines == null) {
            return false;
        }
        boolean headerSeen = false;
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            int lineNo = i + 1;
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            if (!headerSeen) {              // the first data line of a CSV file is the header
                headerSeen = true;
                continue;
            }
            String[] f = splitCsv(line);
            if (f.length != 8) {
                skip(path, lineNo, "expected 8 fields, found " + f.length);
                continue;
            }
            String code = f[0];
            if (code.isEmpty()) {
                skip(path, lineNo, "empty course code");
                continue;
            }
            if (store.getCourse(code) != null) {
                skip(path, lineNo, "duplicate course code \"" + code + "\"");
                continue;
            }
            Integer year = parseInt(f[2], "year", path, lineNo);
            Integer theory = parseInt(f[4], "theory hours", path, lineNo);
            Integer lab = parseInt(f[5], "laboratory hours", path, lineNo);
            Integer students = parseInt(f[6], "students", path, lineNo);
            if (year == null || theory == null || lab == null || students == null) {
                continue;                   // parseInt has already added the warning
            }
            if (year < 1 || year > 4) {
                skip(path, lineNo, "year " + year + " is not between 1 and 4");
                continue;
            }
            if (theory < 0 || lab < 0 || theory + lab == 0) {
                skip(path, lineNo, "theory and laboratory hours must be >= 0 and not both 0");
                continue;
            }
            if (students <= 0) {
                skip(path, lineNo, "students must be greater than 0");
                continue;
            }
            Instructor instructor = store.getInstructor(f[3]);
            if (instructor == null) {
                skip(path, lineNo, "instructor \"" + f[3] + "\" not found");
                continue;
            }
            RoomType roomType = RoomType.fromText(f[7]);
            if (roomType == null) {
                skip(path, lineNo, "invalid room type \"" + f[7] + "\"");
                continue;
            }
            Course course = new Course(code, f[1], year, instructor.getId(), theory, lab, students, roomType);
            store.addCourse(course);
            instructor.addCourseCode(code);  // instructor-course link (FR-10)
        }
        return true;
    }

    /** Reads data/instructors.txt (TXT): id | name | unavailable periods | preferred periods. */
    public boolean loadInstructors(DataStore store, String path) {
        List<String> lines = readLines(path);
        if (lines == null) {
            return false;
        }
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            int lineNo = i + 1;
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            String[] f = splitTxt(line);
            if (f.length != 4) {
                skip(path, lineNo, "expected 4 fields, found " + f.length);
                continue;
            }
            if (f[0].isEmpty() || f[1].isEmpty()) {
                skip(path, lineNo, "empty instructor id or name");
                continue;
            }
            if (store.getInstructor(f[0]) != null) {
                skip(path, lineNo, "duplicate instructor id \"" + f[0] + "\"");
                continue;
            }
            Instructor instructor = new Instructor(f[0], f[1]);
            for (TimeSlot slot : parsePeriods(f[2], path, lineNo)) {
                instructor.addUnavailableSlot(slot);
            }
            for (TimeSlot slot : parsePeriods(f[3], path, lineNo)) {
                instructor.addPreferredSlot(slot);
            }
            store.addInstructor(instructor);
        }
        return true;
    }

    /** Reads data/rooms.csv (CSV): id,type,capacity,unavailable. */
    public boolean loadRooms(DataStore store, String path) {
        List<String> lines = readLines(path);
        if (lines == null) {
            return false;
        }
        boolean headerSeen = false;
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            int lineNo = i + 1;
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            if (!headerSeen) {
                headerSeen = true;
                continue;
            }
            String[] f = splitCsv(line);
            if (f.length < 3 || f.length > 4) {
                skip(path, lineNo, "expected 4 fields, found " + f.length);
                continue;
            }
            if (f[0].isEmpty()) {
                skip(path, lineNo, "empty room id");
                continue;
            }
            if (store.getRoom(f[0]) != null) {
                skip(path, lineNo, "duplicate room id \"" + f[0] + "\"");
                continue;
            }
            RoomType type = RoomType.fromText(f[1]);
            if (type == null) {
                skip(path, lineNo, "invalid room type \"" + f[1] + "\"");
                continue;
            }
            Integer capacity = parseInt(f[2], "capacity", path, lineNo);
            if (capacity == null) {
                continue;
            }
            if (capacity <= 0) {
                skip(path, lineNo, "capacity must be greater than 0");
                continue;
            }
            Room room = new Room(f[0], type, capacity);
            if (f.length == 4) {
                for (TimeSlot slot : parsePeriods(f[3], path, lineNo)) {
                    room.addUnavailableSlot(slot);
                }
            }
            store.addRoom(room);
        }
        return true;
    }

    /**
     * Reads data/constraints.txt (TXT): session | request type | mandatory or preferred | detail.
     * A request for an unknown course or room is ignored with a warning (FR-07). An
     * INSTRUCTOR_UNAVAILABLE_DAY request also adds the whole day to the instructor's
     * unavailable periods, so that it is checked as HC-07.
     */
    public boolean loadRequests(DataStore store, String path) {
        List<String> lines = readLines(path);
        if (lines == null) {
            return false;
        }
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            int lineNo = i + 1;
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            String[] f = splitTxt(line);
            if (f.length != 4) {
                skip(path, lineNo, "expected 4 fields, found " + f.length, "request ignored");
                continue;
            }
            // field 1: course code with optional block suffix -T / -L
            String courseCode = f[0];
            SessionType sessionType = null;
            if (courseCode.endsWith("-T")) {
                sessionType = SessionType.THEORY;
                courseCode = courseCode.substring(0, courseCode.length() - 2);
            } else if (courseCode.endsWith("-L")) {
                sessionType = SessionType.LABORATORY;
                courseCode = courseCode.substring(0, courseCode.length() - 2);
            }
            Course course = store.getCourse(courseCode);
            if (course == null) {
                skip(path, lineNo, "course \"" + courseCode + "\" not found", "request ignored");
                continue;
            }
            // field 2: request type
            RequestType type;
            try {
                type = RequestType.valueOf(f[1].toUpperCase());
            } catch (IllegalArgumentException e) {
                skip(path, lineNo, "unknown request type \"" + f[1] + "\"", "request ignored");
                continue;
            }
            // field 3: mandatory or preferred
            boolean mandatory;
            if (f[2].equalsIgnoreCase("mandatory")) {
                mandatory = true;
            } else if (f[2].equalsIgnoreCase("preferred")) {
                mandatory = false;
            } else {
                skip(path, lineNo, "third field must be mandatory or preferred, found \"" + f[2] + "\"", "request ignored");
                continue;
            }
            // field 4: detail, depends on the request type
            TimeSlot slot = null;
            String roomId = null;
            if (type == RequestType.FIXED_TIME) {
                if (sessionType == null) {   // "SENG301" without suffix: the request concerns the theory block if there is one
                    sessionType = course.getTheoryHours() > 0 ? SessionType.THEORY : SessionType.LABORATORY;
                }
                slot = parsePeriod(f[3]);
                if (slot == null || !slot.isWithinWorkingHours()) {
                    skip(path, lineNo, "invalid period \"" + f[3] + "\"", "request ignored");
                    continue;
                }
                int blockLength = sessionType == SessionType.THEORY ? course.getTheoryHours() : course.getLabHours();
                if (blockLength == 0) {
                    skip(path, lineNo, courseCode + " has no " + sessionType.name().toLowerCase() + " block", "request ignored");
                    continue;
                }
                if (slot.getLength() != blockLength) {
                    skip(path, lineNo, "period is " + slot.getLength() + " h but the block has " + blockLength + " h", "request ignored");
                    continue;
                }
            } else if (type == RequestType.SPECIFIC_ROOM) {
                if (store.getRoom(f[3]) == null) {
                    skip(path, lineNo, "room \"" + f[3] + "\" not found", "request ignored");
                    continue;
                }
                roomId = f[3];
            } else if (type == RequestType.INSTRUCTOR_UNAVAILABLE_DAY) {
                Day day = Day.fromText(f[3]);
                if (day == null) {
                    skip(path, lineNo, "invalid day \"" + f[3] + "\"", "request ignored");
                    continue;
                }
                slot = new TimeSlot(day, TimeSlot.WORK_START, TimeSlot.WORK_END - TimeSlot.WORK_START);
                Instructor instructor = store.getInstructor(course.getInstructorId());
                if (instructor != null) {
                    instructor.addUnavailableSlot(slot);
                }
            }
            // LAB_BEFORE_THEORY needs no detail
            store.addRequest(new SpecialRequest(type, courseCode, sessionType, mandatory, slot, roomId));
        }
        return true;
    }

    /** Converts a day and "HH:00-HH:00" text into a TimeSlot; returns null if invalid. */
    public TimeSlot parseTimeSlot(String dayText, String timeText) {
        Day day = Day.fromText(dayText);
        if (day == null || timeText == null || !timeText.contains("-")) {
            return null;
        }
        try {
            String[] parts = timeText.split("-");
            int start = parseHour(parts[0]);
            int end = parseHour(parts[1]);
            if (end <= start) {
                return null;
            }
            return new TimeSlot(day, start, end - start);
        } catch (NumberFormatException | ArrayIndexOutOfBoundsException e) {
            return null;
        }
    }

    // ---------------------------------------------------------------- helpers

    /** Reads all lines of a file; on a missing or unreadable file adds a warning and returns null. */
    private List<String> readLines(String path) {
        try {
            return Files.readAllLines(Path.of(path));
        } catch (NoSuchFileException e) {
            warnings.add("File not found: " + path);
            return null;
        } catch (IOException e) {
            warnings.add("File could not be read: " + path + " (" + e.getMessage() + ")");
            return null;
        }
    }

    /** Splits a CSV line at "," and trims every field (an empty last field is kept). */
    private String[] splitCsv(String line) {
        return trimAll(line.split(",", -1));
    }

    /** Splits a TXT line at "|" and trims every field. */
    private String[] splitTxt(String line) {
        return trimAll(line.split("\\|", -1));
    }

    private String[] trimAll(String[] fields) {
        for (int i = 0; i < fields.length; i++) {
            fields[i] = fields[i].trim();
        }
        return fields;
    }

    /** "HH:00" -> HH; a minute part other than 00 is invalid. */
    private int parseHour(String text) {
        String[] hm = text.trim().split(":");
        if (hm.length == 2 && !hm[1].equals("00")) {
            throw new NumberFormatException("minutes must be 00");
        }
        return Integer.parseInt(hm[0].trim());
    }

    /** One period "Day HH:00-HH:00" (e.g. "Wed 13:00-16:00") -> TimeSlot, or null if invalid. */
    private TimeSlot parsePeriod(String text) {
        String[] parts = text.trim().split("\\s+", 2);
        if (parts.length != 2) {
            return null;
        }
        return parseTimeSlot(parts[0], parts[1]);
    }

    /**
     * A list of periods separated by ";" ("-" or empty = none). An invalid period
     * produces a warning and is left out; the record itself is still loaded.
     */
    private List<TimeSlot> parsePeriods(String text, String path, int lineNo) {
        List<TimeSlot> slots = new ArrayList<>();
        if (text.isEmpty() || text.equals("-")) {
            return slots;
        }
        for (String part : text.split(";")) {
            String period = part.trim();
            if (period.isEmpty()) {
                continue;
            }
            TimeSlot slot = parsePeriod(period);
            if (slot == null || !slot.isWithinWorkingHours()) {
                warnings.add(fileName(path) + ", line " + lineNo + ": invalid period \"" + period
                        + "\" -> period ignored");
            } else {
                slots.add(slot);
            }
        }
        return slots;
    }

    /** Parses a whole number; on failure adds the FR-02 warning and returns null. */
    private Integer parseInt(String text, String fieldName, String path, int lineNo) {
        try {
            return Integer.parseInt(text.trim());
        } catch (NumberFormatException e) {
            skip(path, lineNo, "invalid value \"" + text + "\" for " + fieldName);
            return null;
        }
    }

    private void skip(String path, int lineNo, String problem) {
        skip(path, lineNo, problem, "record skipped");
    }

    private void skip(String path, int lineNo, String problem, String action) {
        warnings.add(fileName(path) + ", line " + lineNo + ": " + problem + " -> " + action);
    }

    /** "data/courses.csv" -> "courses.csv" (the warnings name the file as in Screen 2). */
    private String fileName(String path) {
        int cut = Math.max(path.lastIndexOf('/'), path.lastIndexOf('\\'));
        return cut >= 0 ? path.substring(cut + 1) : path;
    }
}
