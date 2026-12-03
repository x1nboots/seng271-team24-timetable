import java.util.Scanner;

/**
 * Main menu of the application (Screen 1). Shows the options, reads the user's
 * choice and calls the responsible class. Options 1-5 are implemented (Code v4);
 * options 6-8 explain which code version will implement them.
 */
public class ConsoleMenu {

    private final Scanner scanner;
    private final DataStore dataStore;
    private final DataLoader dataLoader;
    private final Scheduler scheduler;
    private final ConstraintChecker checker;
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
        this.scheduler = new Scheduler(checker);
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
        int mandatory = 0;
        int preferred = 0;
        for (SpecialRequest r : dataStore.getRequests()) {
            if (r.isMandatory()) {
                mandatory++;
            } else {
                preferred++;
            }
        }
        System.out.println("Reading " + dataFolder + "/courses.csv ........ " + dataStore.getCourses().size() + " courses loaded");
        System.out.println("Reading " + dataFolder + "/instructors.txt .... " + dataStore.getInstructors().size() + " instructors loaded");
        System.out.println("Reading " + dataFolder + "/rooms.csv .......... " + dataStore.getRooms().size() + " rooms loaded");
        System.out.println("Reading " + dataFolder + "/constraints.txt .... " + dataStore.getRequests().size()
                + " requests loaded (" + mandatory + " mandatory, " + preferred + " preferred)");
        if (!dataLoader.getWarnings().isEmpty()) {
            System.out.println("\nWARNINGS:");
            for (String warning : dataLoader.getWarnings()) {
                System.out.println("  " + warning);
            }
        }
        System.out.println();
        if (ok) {
            System.out.println("Data loaded with " + dataLoader.getWarnings().size() + " warnings.");
            timetable = null;           // a timetable built from the old data is no longer valid
        } else {
            System.out.println("Input data not loaded: a file is missing (see above). Fix the files in "
                    + dataFolder + "/ and use option 1 again.");
        }
    }

    /** Option 2 (Screen 3): FR-12 to FR-18, FR-28 to FR-31. Replaces any previous timetable. */
    private void generateTimetable() {
        System.out.println("\n=== AUTOMATIC TIMETABLE GENERATION ===");
        if (!requireData()) {
            return;
        }
        timetable = scheduler.generate(dataStore);
        int scheduled = timetable.getScheduledSessions().size();
        int unscheduled = timetable.getUnscheduledSessions().size();
        System.out.println();
        System.out.println("--------------------------------------------------");
        System.out.println("SUMMARY Total sessions: " + (scheduled + unscheduled) + " | Scheduled: " + scheduled
                + " | Unscheduled: " + unscheduled + " | Warnings: " + timetable.getWarnings().size());
        System.out.println("--------------------------------------------------");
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

    /** Option 6 (Screen 6): FR-26, FR-27. Planned for Code v5. */
    private void modifyOrRemoveAssignment() {
        System.out.println("\n=== MODIFY AN ASSIGNMENT ===");
        if (requireTimetable()) {
            System.out.println("Not available in Code v4 (planned for Code v5).");
        }
    }

    /** Option 7 (Screen 7): FR-29 to FR-32. Planned for Code v6. */
    private void generateClassroomRequest() {
        System.out.println("\n=== CLASSROOM REQUEST ===");
        if (requireTimetable()) {
            System.out.println("Not available in Code v4 (planned for Code v6).");
        }
    }

    /** Option 8: FR-33, FR-34. Planned for Code v6. */
    private void saveTimetable() {
        System.out.println("\n=== SAVE TIMETABLE ===");
        if (requireTimetable()) {
            System.out.println("Not available in Code v4 (planned for Code v6).");
        }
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
