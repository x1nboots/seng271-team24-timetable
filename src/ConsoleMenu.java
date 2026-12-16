import java.util.List;
import java.util.Scanner;

/**
 * Main menu of the console user interface (Screen 1). Shows the options, reads the user's
 * choice and calls the responsible class for each option (Screens 2-7 and the file output).
 * MainWindow is the Swing counterpart of this class and calls the same methods of the same classes.
 */
public class ConsoleMenu {

    private final Scanner scanner;
    private final DataStore dataStore;
    private final DataLoader dataLoader;
    private final Scheduler scheduler;
    private final ConstraintChecker checker;
    private final SoftConstraintChecker softChecker;
    private final ReportWriter reportWriter;
    private final String dataFolder;     // folder with the four input files, normally "data"
    private Timetable timetable;

    public ConsoleMenu() {
        this("data");
    }

    public ConsoleMenu(String dataFolder) {
        this.dataFolder = dataFolder;
        this.scanner = new Scanner(System.in);
        this.dataStore = new DataStore();
        this.dataLoader = new DataLoader();
        this.checker = new ConstraintChecker();
        this.softChecker = new SoftConstraintChecker();
        this.scheduler = new Scheduler(checker, softChecker);
        this.reportWriter = new ReportWriter();
        this.timetable = null;
    }

    /** Runs the menu loop until the user chooses Exit (or the input ends). */
    public void run() {
        boolean running = true;
        while (running) {
            showMenu();
            int choice = readChoice();
            if (choice == -2) {          // input stream closed (Ctrl+D / piped input)
                System.out.println("\nInput ended. Exiting.");
                running = false;
            } else {
                running = handleChoice(choice);
            }
        }
        scanner.close();
    }

    /** Prints the main menu (Screen 1). */
    public void showMenu() {
        System.out.println();
        System.out.println("==================================================");
        System.out.println("   DEPARTMENT COURSE TIMETABLE MANAGEMENT SYSTEM");
        System.out.println("          Software Engineering Department");
        System.out.println("==================================================");
        System.out.println(" 1. Load input data");
        System.out.println(" 2. Generate timetable automatically");
        System.out.println(" 3. View timetable by year group");
        System.out.println(" 4. View all scheduled sessions");
        System.out.println(" 5. View unscheduled sessions and warnings");
        System.out.println(" 6. Modify / remove an assignment");
        System.out.println(" 7. Generate classroom request email");
        System.out.println(" 8. Save timetable to file");
        System.out.println(" 0. Exit");
        System.out.println("--------------------------------------------------");
        System.out.print("Select an option: ");
    }

    /**
     * Reads one line and converts it to a menu number.
     * @return the number typed, -1 if the line is not a whole number, -2 if there is no more input.
     */
    public int readChoice() {
        if (!scanner.hasNextLine()) {
            return -2;
        }
        String line = scanner.nextLine().trim();
        try {
            return Integer.parseInt(line);
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    /**
     * Executes one menu option.
     * @return false when the application should stop, true otherwise.
     */
    public boolean handleChoice(int choice) {
        switch (choice) {
            case 1 -> loadData();
            case 2 -> generateTimetable();
            case 3 -> viewTimetableByYear();
            case 4 -> viewAllScheduled();
            case 5 -> viewUnscheduled();
            case 6 -> modifyOrRemoveAssignment();
            case 7 -> generateClassroomRequest();
            case 8 -> saveTimetable();
            case 0 -> {
                System.out.println("Goodbye.");
                return false;
            }
            default -> System.out.println("Invalid option. Please enter a number from 0 to 8.");
        }
        return true;
    }

    /** Option 1 (Screen 2): FR-01 to FR-08, FR-27. Reads the four files and shows warnings and a summary. */
    private void loadData() {
        System.out.println("\n=== LOAD INPUT DATA ===");
        boolean ok = dataLoader.loadAll(dataStore, dataFolder);
        reportWriter.printLoadSummary(dataStore, dataLoader.getWarnings(), dataFolder, ok);
        timetable = null;               // the store was reloaded (or emptied by a failed load): an old timetable is no longer valid
    }

    /** Option 2 (Screen 3): FR-12 to FR-18, FR-28 to FR-31. Replaces any previous timetable. */
    private void generateTimetable() {
        System.out.println("\n=== AUTOMATIC TIMETABLE GENERATION ===");
        if (!requireData()) {
            return;
        }
        timetable = scheduler.generate(dataStore);
        reportWriter.printGenerationSummary(timetable);
    }

    /** Option 3 (Screen 4): FR-23. */
    private void viewTimetableByYear() {
        System.out.println();
        if (!requireTimetable()) {
            return;
        }
        System.out.print("Year group (1-4): ");
        int year = readChoice();
        if (year < 1 || year > 4) {
            System.out.println("Invalid year group. Please enter 1, 2, 3 or 4.");
            return;
        }
        reportWriter.printTimetable(timetable, year);
    }

    /** Option 4: FR-24. */
    private void viewAllScheduled() {
        System.out.println();
        if (requireTimetable()) {
            reportWriter.printAllScheduled(timetable);
        }
    }

    /** Option 5 (Screen 5): FR-20, FR-21, FR-25. */
    private void viewUnscheduled() {
        System.out.println();
        if (requireTimetable()) {
            reportWriter.printUnscheduled(timetable);
            reportWriter.printWarnings(timetable);
        }
    }

    /**
     * Option 6 (Screen 6): FR-17, FR-22, FR-23, FR-35. Asks for a session, then either moves it (or
     * places an unscheduled session) after the hard-constraint check, or removes its assignment.
     */
    private void modifyOrRemoveAssignment() {
        System.out.println("\n=== MODIFY AN ASSIGNMENT ===");
        if (!requireTimetable()) {
            return;
        }
        AssignmentEditor editor = new AssignmentEditor(checker, softChecker, dataStore, timetable);
        String id = readLine("Session to modify (e.g. SENG203-L, 0 to cancel): ");
        if (id.equals("0") || id.isEmpty()) {
            return;
        }
        Session session = editor.findSession(id.toUpperCase());
        if (session == null) {
            System.out.println("Unknown session \"" + id + "\". Use option 4 or 5 to see the session ids.");
            return;
        }
        if (session.isScheduled()) {
            System.out.println("Current assignment: " + session.getAssignedSlot() + ", " + session.getAssignedRoom().getId());
        } else {
            System.out.println("Current assignment: none (" + timetable.findUnscheduled(session.getId()).getReason() + ")");
        }
        String action = readLine("Action: 1 = move to another day, time and room, 2 = remove the assignment, 0 = cancel: ");
        if (action.equals("2")) {
            if (!session.isScheduled()) {
                System.out.println(session.getId() + " has no assignment to remove.");
            } else if (readLine("Remove the assignment of " + session.getId() + "? (y/n): ").equalsIgnoreCase("y")) {
                editor.remove(session, "Removed by the coordinator (option 6)");
                System.out.println("Assignment removed: " + session.getId() + " is now listed as unscheduled (option 5).");
            } else {
                System.out.println("Nothing changed.");
            }
            return;
        }
        if (!action.equals("1")) {
            return;
        }
        boolean again = true;
        while (again) {
            TimeSlot slot = readSlot(session.getLength());
            if (slot == null) {
                return;
            }
            Room room = readRoom();
            if (room == null) {
                return;
            }
            System.out.println("\nChecking hard constraints...");
            List<String> violations = editor.checkMove(session, slot, room);
            if (!violations.isEmpty()) {
                for (String v : violations) {
                    System.out.println("  [X] " + v);
                }
                System.out.println("Modification REJECTED. The current assignment is kept.");
                again = readLine("\nTry another option? (y/n): ").equalsIgnoreCase("y");
                continue;
            }
            System.out.println("  [OK] All hard constraints satisfied.");
            List<String> warnings = editor.previewWarnings(session, slot, room);
            for (String w : warnings) {
                System.out.println("  [!] " + w);
            }
            if (!warnings.isEmpty() && !readLine("Apply the change anyway? (y/n): ").equalsIgnoreCase("y")) {
                System.out.println("Change not applied. The current assignment is kept.");
                return;
            }
            editor.apply(session, slot, room);
            System.out.println("\nAssignment updated: " + session.getId() + " -> " + slot + ", " + room.getId());
            again = false;
        }
    }

    /** Option 7 (Screen 7): FR-24, FR-25, FR-32, FR-33. E-mail draft for a NO ROOM session, saved on request. */
    private void generateClassroomRequest() {
        System.out.println("\n=== CLASSROOM REQUEST ===");
        if (!requireTimetable()) {
            return;
        }
        List<UnscheduledSession> noRoom = timetable.getNoRoomSessions();
        if (noRoom.isEmpty()) {
            System.out.println("No session has a NO ROOM problem; no classroom request is needed.");
            return;
        }
        System.out.println("Sessions without a suitable room:");
        for (int i = 0; i < noRoom.size(); i++) {
            System.out.println("  " + (i + 1) + ". " + reportWriter.noRoomSummary(noRoom.get(i).getSession()));
        }
        System.out.print("Select a session (1-" + noRoom.size() + ", 0 to cancel): ");
        int choice = readChoice();
        if (choice < 1 || choice > noRoom.size()) {
            if (choice != 0) {
                System.out.println("Invalid selection.");
            }
            return;
        }
        Session session = noRoom.get(choice - 1).getSession();
        TimeSlot suggested = scheduler.suggestTime(session, dataStore, timetable);
        System.out.println("Suggested time (year group and instructor both free): "
                + (suggested == null ? "none found" : suggested));
        String email = reportWriter.buildClassroomRequestEmail(session, suggested);
        System.out.println();
        System.out.println("------------------- EMAIL DRAFT -------------------");
        System.out.print(email);
        System.out.println("---------------------------------------------------");
        if (readLine("Save this email to a file? (y/n): ").equalsIgnoreCase("y")) {
            String path = reportWriter.classroomRequestPath(session);
            if (reportWriter.saveText(email, path)) {
                System.out.println("Saved to " + path);
            }
        }
    }

    /** Option 8: FR-26, FR-34. Writes the year-group timetables, the session list and the unscheduled report. */
    private void saveTimetable() {
        System.out.println("\n=== SAVE TIMETABLE ===");
        if (!requireTimetable()) {
            return;
        }
        List<String> written = reportWriter.saveAll(timetable);
        for (String path : written) {
            System.out.println("Saved " + path);
        }
        System.out.println(written.size() + " files written to " + ReportWriter.OUTPUT_FOLDER + "/.");
    }

    /** Reads a day and a start hour for a block of the given length; null if the user cancels or the input is invalid. */
    private TimeSlot readSlot(int length) {
        String dayText = readLine("New day (Mon-Fri, 0 to cancel): ");
        if (dayText.equals("0")) {
            return null;
        }
        Day day = Day.fromText(dayText);
        if (day == null) {
            System.out.println("Invalid day \"" + dayText + "\". Please enter Mon, Tue, Wed, Thu or Fri.");
            return null;
        }
        String hourText = readLine("New start time (HH:00): ");
        if (!hourText.matches("\\d{1,2}:00")) {
            System.out.println("Invalid start time \"" + hourText + "\". Please enter a full hour such as 13:00.");
            return null;
        }
        int start = Integer.parseInt(hourText.substring(0, hourText.indexOf(':')));
        return new TimeSlot(day, start, length);      // HC-04 rejects a slot outside 09:00-17:00 in the check
    }

    /** Reads a room id; null if unknown. */
    private Room readRoom() {
        String id = readLine("New room: ");
        Room room = dataStore.getRoom(id.toUpperCase());
        if (room == null) {
            System.out.println("Unknown room \"" + id + "\". Rooms: " + String.join(", ", dataStore.getRooms().keySet()));
        }
        return room;
    }

    /** Prints a prompt and reads one trimmed line ("" when the input has ended). */
    private String readLine(String prompt) {
        System.out.print(prompt);
        if (!scanner.hasNextLine()) {
            System.out.println();
            return "";
        }
        return scanner.nextLine().trim();
    }

    /** True if input data has been loaded; otherwise explains what to do first. */
    private boolean requireData() {
        if (!dataStore.isLoaded()) {
            System.out.println("No input data loaded. Please use option 1 first.");
            return false;
        }
        return true;
    }

    /** True if a timetable exists; otherwise explains what to do first. */
    private boolean requireTimetable() {
        if (timetable == null) {
            System.out.println("No timetable yet. Please generate one with option 2 first.");
            return false;
        }
        return true;
    }
}
