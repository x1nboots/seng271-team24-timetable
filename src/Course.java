import java.util.ArrayList;
import java.util.List;

/** One course of the curriculum (Section 3.1), read from data/courses.csv. */
public class Course {

    private final String code;
    private final String title;
    private final int year;                  // year group 1-4
    private final String instructorId;
    private final int theoryHours;           // weekly theoretical hours (one block)
    private final int labHours;              // weekly laboratory hours (one block)
    private final int students;              // estimated number of students
    private final RoomType requiredRoomType; // room type of the laboratory block (theory always uses a classroom)

    public Course(String code, String title, int year, String instructorId,
                  int theoryHours, int labHours, int students, RoomType requiredRoomType) {
        this.code = code;
        this.title = title;
        this.year = year;
        this.instructorId = instructorId;
        this.theoryHours = theoryHours;
        this.labHours = labHours;
        this.students = students;
        this.requiredRoomType = requiredRoomType;
    }

    public String getCode() {
        return code;
    }

    public String getTitle() {
        return title;
    }

    public int getYear() {
        return year;
    }

    public String getInstructorId() {
        return instructorId;
    }

    public int getTheoryHours() {
        return theoryHours;
    }

    public int getLabHours() {
        return labHours;
    }

    public int getStudents() {
        return students;
    }

    public RoomType getRequiredRoomType() {
        return requiredRoomType;
    }

    /**
     * Splits the course into its teaching blocks (Section 3.3): one theory block if
     * theoryHours > 0 and one laboratory block if labHours > 0. A block is always
     * scheduled in consecutive one-hour slots.
     */
    public List<Session> createSessions() {
        List<Session> sessions = new ArrayList<>();
        if (theoryHours > 0) {
            sessions.add(new Session(this, SessionType.THEORY, theoryHours, RoomType.CLASSROOM));
        }
        if (labHours > 0) {
            sessions.add(new Session(this, SessionType.LABORATORY, labHours, requiredRoomType));
        }
        return sessions;
    }

    @Override
    public String toString() {
        return code + " " + title + " (year " + year + ")";
    }
}
