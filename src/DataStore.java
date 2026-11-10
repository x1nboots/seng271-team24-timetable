import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Holds all objects created from the input files, looked up by id. */
public class DataStore {

    private final Map<String, Course> courses;          // key: course code
    private final Map<String, Instructor> instructors;  // key: instructor id
    private final Map<String, Room> rooms;              // key: room id
    private final List<SpecialRequest> requests;
    private boolean loaded;

    public DataStore() {
        this.courses = new LinkedHashMap<>();
        this.instructors = new LinkedHashMap<>();
        this.rooms = new LinkedHashMap<>();
        this.requests = new ArrayList<>();
        this.loaded = false;
    }

    public void addCourse(Course course) {
        courses.put(course.getCode(), course);
    }

    public void addInstructor(Instructor instructor) {
        instructors.put(instructor.getId(), instructor);
    }

    public void addRoom(Room room) {
        rooms.put(room.getId(), room);
    }

    public void addRequest(SpecialRequest request) {
        requests.add(request);
    }

    public Course getCourse(String code) {
        return courses.get(code);
    }

    public Instructor getInstructor(String id) {
        return instructors.get(id);
    }

    public Room getRoom(String id) {
        return rooms.get(id);
    }

    public Map<String, Course> getCourses() {
        return courses;
    }

    public Map<String, Instructor> getInstructors() {
        return instructors;
    }

    public Map<String, Room> getRooms() {
        return rooms;
    }

    public List<SpecialRequest> getRequests() {
        return requests;
    }

    public boolean isLoaded() {
        return loaded;
    }

    public void setLoaded(boolean loaded) {
        this.loaded = loaded;
    }

    /** Removes everything, so the files can be loaded again. */
    public void clear() {
        courses.clear();
        instructors.clear();
        rooms.clear();
        requests.clear();
        loaded = false;
    }
}
