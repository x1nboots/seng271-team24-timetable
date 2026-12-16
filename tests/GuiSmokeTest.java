import java.awt.GraphicsEnvironment;
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;
import javax.swing.SwingUtilities;

/**
 * TC-19: smoke test of the Swing GUI. Opens the MainWindow on the sample data folder, runs
 * options 1, 2, 3, 4 and 5 through the same methods the buttons call, and compares what the
 * window shows with the known result of the sample data (6 courses loaded with 2 warnings;
 * 7 sessions scheduled, 3 unscheduled; SENG101-T Mon 09:00-12:00 in A101 in the Year 1 grid).
 * Options 6 (move rejected / accepted / removal), 7 (e-mail draft and file) and 8 (files) are run
 * through the same panel methods the buttons call. It also checks the red conflict marking of the
 * grid with a hand-made overlapping timetable.
 *
 * Compile and run from the repository root (a display is needed; without one the test is skipped):
 *   javac -d out src/*.java tests/GuiSmokeTest.java
 *   java -cp out GuiSmokeTest [screenshot folder]
 * With a folder argument a PNG of every screen is saved there (for the test report).
 */
public class GuiSmokeTest {

    private static int failures = 0;

    public static void main(String[] args) throws Exception {
        if (GraphicsEnvironment.isHeadless()) {
            System.out.println("SKIP: the GUI smoke test needs a display");
            return;
        }
        File shots = args.length > 0 ? new File(args[0]) : null;
        if (shots != null) {
            shots.mkdirs();
        }
        SwingUtilities.invokeAndWait(() -> {
            try {
                run(shots);
                dialogTests();
            } catch (Exception e) {
                e.printStackTrace();
                failures++;
            }
        });
        conflictMarkingTest();
        System.out.println(failures == 0 ? "GUI SMOKE TEST PASSED" : "GUI SMOKE TEST FAILED (" + failures + " checks)");
        System.exit(failures == 0 ? 0 : 1);
    }

    /** Drives the window like a user who clicks the buttons 1, 2, 3, 4, 5 in order. */
    private static void run(File shots) throws Exception {
        MainWindow window = new MainWindow("data");
        window.setVisible(true);
        screenshot(window, shots, "01-welcome");

        // option 1: load input data
        window.loadData();
        check(window.getDataStore().isLoaded(), "data store loaded");
        check(window.getDataStore().getCourses().size() == 6, "6 courses loaded");
        check(window.getLoadText().contains("Data loaded with 2 warnings."), "Screen 2 summary shown");
        check(window.getLoadText().contains("courses.csv, line 8: invalid value \"three\""), "Screen 2 warning shown");
        screenshot(window, shots, "02-load-data");

        // option 2: generate
        window.generateTimetable();
        check(window.getTimetable() != null, "timetable generated");
        check(window.getTimetable().getScheduledSessions().size() == 7, "7 sessions scheduled");
        check(window.getTimetable().getUnscheduledSessions().size() == 3, "3 sessions unscheduled");
        check(window.getGenerateText().contains("[FAIL] SENG305-T Fixed time Fri 09:00-12:00 violates HC-07"), "Screen 3 FAIL line shown");
        check(window.getGenerateText().contains("Scheduled: 7 | Unscheduled: 3"), "Screen 3 summary shown");
        screenshot(window, shots, "03-generate");

        // option 3: year 1 grid (default year), then year 2
        window.viewTimetableByYear();
        TimetableTableModel grid = window.getTimetablePanel().getGridModel();
        check(grid.getRowCount() == 8 && grid.getColumnCount() == 6, "grid is 8 hours x (Time + 5 days)");
        check("09:00-10:00".equals(grid.getValueAt(0, 0)), "first row is 09:00-10:00");
        check("SENG101-T A101".equals(grid.getValueAt(0, 1)), "Year 1: SENG101-T A101 at Mon 09:00");
        check("SENG101-T A101".equals(grid.getValueAt(2, 1)), "Year 1: SENG101-T A101 at Mon 11:00");
        check("".equals(grid.getValueAt(3, 1)), "Year 1: Mon 12:00 is empty");
        check(!grid.isConflict(0, 1), "no conflict in a scheduler-built timetable");
        check(window.getTimetablePanel().getUnscheduledText().contains("SENG101-L"), "Year 1: SENG101-L listed as not scheduled");
        screenshot(window, shots, "04-timetable-year1");
        window.getTimetablePanel().showTimetable(window.getTimetable(), window.getDataStore(), 2);
        check("SENG201-T A101".equals(grid.getValueAt(3, 1)), "Year 2: SENG201-T A101 at Mon 12:00");
        check("SENG203-L B202".equals(grid.getValueAt(6, 1)), "Year 2: SENG203-L B202 at Mon 15:00");
        check("SENG203-T A102".equals(grid.getValueAt(0, 2)), "Year 2: SENG203-T A102 at Tue 09:00");
        check(window.getTimetablePanel().getUnscheduledText().contains("SENG201-L"), "Year 2: SENG201-L listed as not scheduled");
        screenshot(window, shots, "05-timetable-year2");

        // option 4: all scheduled sessions
        window.viewAllScheduled();
        check(window.getScheduledModel().getRowCount() == 7, "7 rows in the scheduled table");
        check("SENG301-T".equals(window.getScheduledModel().getValueAt(0, 0)), "first scheduled row is SENG301-T (fixed-time phase)");
        screenshot(window, shots, "06-all-scheduled");

        // option 5: unscheduled sessions and warnings
        window.viewUnscheduled();
        check(window.getUnscheduledModel().getRowCount() == 3, "3 rows in the unscheduled table");
        check("CONSTRAINT".equals(window.getUnscheduledModel().getValueAt(0, 5)), "SENG305-T is a CONSTRAINT problem");
        check("NO ROOM".equals(window.getUnscheduledModel().getValueAt(1, 5)), "SENG101-L is a NO ROOM problem");
        screenshot(window, shots, "07-unscheduled");

        // option 6: a rejected move, an accepted move, a removal
        window.modifyOrRemoveAssignment();
        ModifyPanel modify = window.getModifyPanel();
        modify.selectSession("SENG203-L");
        modify.selectTarget(Day.MONDAY, 11, "B202");
        String result = modify.moveSelected(false);
        check(result.contains("[X] HC-02 Room conflict: B202 is used by SENG401-L"), "move to Mon 11:00 B202 rejected with HC-02");
        check(result.contains("Modification REJECTED"), "rejected text shown");
        check("Mon 15:00-17:00".equals(window.getTimetable().findScheduled("SENG203-L").getAssignedSlot().toString()), "SENG203-L kept its slot");
        screenshot(window, shots, "08-modify-rejected");
        modify.selectTarget(Day.TUESDAY, 13, "B202");
        result = modify.moveSelected(false);
        check(result.contains("Assignment updated: SENG203-L -> Tue 13:00-15:00, B202"), "move to Tue 13:00 B202 applied");
        check("Tue 13:00-15:00".equals(window.getTimetable().findScheduled("SENG203-L").getAssignedSlot().toString()), "SENG203-L now on Tue 13:00");
        modify.selectSession("SENG401-L");
        modify.selectTarget(Day.MONDAY, 15, "B202");
        result = modify.moveSelected(false);
        check(result.contains("[!] SC-03 Avoiding gaps: Year 4 has a 4-hour gap on Mon 11:00-15:00"), "soft warning SC-03 reported");
        check(result.contains("confirmation needed"), "soft warning stops before applying");
        check("Mon 11:00-13:00".equals(window.getTimetable().findScheduled("SENG401-L").getAssignedSlot().toString()), "SENG401-L unchanged without confirmation");
        modify.selectSession("SENG401-T");
        result = modify.removeSelected();
        check(result.contains("Assignment removed: SENG401-T"), "SENG401-T removed");
        check(window.getTimetable().findScheduled("SENG401-T") == null && window.getTimetable().findUnscheduled("SENG401-T") != null, "SENG401-T is now unscheduled");
        check(window.getTimetable().getScheduledSessions().size() == 6, "6 scheduled sessions after the removal");
        screenshot(window, shots, "09-modify-removed");

        // option 7: e-mail draft for SENG201-L (second NO ROOM session) and its file
        window.generateClassroomRequest();
        ClassroomRequestPanel request = window.getRequestPanel();
        request.selectSession(1);
        check(request.getDraftText().contains("Course: SENG201 - Object-Oriented Programming (Laboratory)"), "draft names the course");
        check(request.getDraftText().contains("Number of Students: 55"), "draft names the students");
        check(request.getDraftText().contains("Required Room Type: Computer Laboratory"), "draft names the room type");
        check(request.getDraftText().contains("Preferred Time: Mon 15:00-17:00"), "draft suggests Mon 15:00-17:00");
        String path = request.saveDraft();
        check("output/classroom_request_SENG201.txt".equals(path) && new File(path).isFile(), "draft saved to output/classroom_request_SENG201.txt");
        screenshot(window, shots, "10-classroom-request");

        // option 8: files
        window.saveTimetable();
        check(window.getSaveText().contains("6 files written to output/."), "6 files written");
        check(new File("output/timetable_year2.txt").isFile() && new File("output/unscheduled_sessions.txt").isFile(), "timetable and report files exist");
        screenshot(window, shots, "11-save");

        window.dispose();
    }

    /**
     * The nine dialog flows of the window (the former manual GUI checks). The Yes/No questions and
     * the messages are routed to this test through MainWindow.setDialogHandlers, so no dialog blocks;
     * the texts are the same ones the dialogs show.
     */
    private static void dialogTests() {
        java.util.List<String> questions = new java.util.ArrayList<>();
        java.util.List<String> messages = new java.util.ArrayList<>();
        boolean[] answerYes = {false};
        MainWindow window = new MainWindow("data");
        window.setDialogHandlers(question -> { questions.add(question); return answerYes[0]; }, messages::add);
        window.setVisible(true);

        // 1. options 2-8 before loading
        window.generateTimetable();
        window.viewTimetableByYear();
        window.viewAllScheduled();
        window.viewUnscheduled();
        window.modifyOrRemoveAssignment();
        window.generateClassroomRequest();
        window.saveTimetable();
        check(messages.size() == 7 && messages.get(0).equals("No input data loaded. Please use option 1 first.")
                && messages.subList(1, 7).stream().allMatch("No timetable yet. Please generate one with option 2 first."::equals),
                "dialog 1: before loading, option 2 asks for option 1 and options 3-8 for option 2 (7 messages)");
        check(window.getTimetable() == null && !window.getDataStore().isLoaded(), "dialog 1: nothing loaded or generated");

        // 2. options 3-8 after loading, before generating
        messages.clear();
        window.loadData();
        window.viewTimetableByYear();
        window.viewAllScheduled();
        window.viewUnscheduled();
        window.modifyOrRemoveAssignment();
        window.generateClassroomRequest();
        window.saveTimetable();
        check(messages.size() == 6 && messages.stream().allMatch("No timetable yet. Please generate one with option 2 first."::equals),
                "dialog 2: options 3-8 before generating ask for option 2 (6 messages)");

        // 3. generate twice
        window.generateTimetable();
        Timetable first = window.getTimetable();
        answerYes[0] = false;
        window.generateTimetable();
        check(questions.size() == 1 && questions.get(0).startsWith("A timetable already exists"), "dialog 3: second generation asks for confirmation");
        check(window.getTimetable() == first, "dialog 3: 'No' keeps the existing timetable");
        answerYes[0] = true;
        window.generateTimetable();
        check(window.getTimetable() != first && window.getTimetable().getScheduledSessions().size() == 7, "dialog 3: 'Yes' generates a new timetable (7 scheduled)");

        // 4. reload after generation
        questions.clear();
        answerYes[0] = false;
        window.loadData();
        check(questions.size() == 1 && questions.get(0).startsWith("Loading the input files again discards"), "dialog 4: reload asks for confirmation");
        check(window.getTimetable() != null, "dialog 4: 'No' keeps the timetable");
        answerYes[0] = true;
        window.loadData();
        check(window.getTimetable() == null && window.getStatusText().endsWith("no timetable yet"), "dialog 4: 'Yes' reloads and discards the timetable");

        // 5. soft-constraint question of Screen 6
        window.generateTimetable();
        window.modifyOrRemoveAssignment();
        ModifyPanel modify = window.getModifyPanel();
        modify.selectSession("SENG203-L");
        modify.selectTarget(Day.TUESDAY, 13, "B202");
        questions.clear();
        modify.applyClicked();                   // no warning: applied without a question, frees B202 on Monday afternoon
        check(questions.isEmpty() && "Tue 13:00-15:00".equals(slotOf(window, "SENG203-L")), "dialog 5: a move without warnings is applied without a question");
        modify.selectSession("SENG401-L");
        modify.selectTarget(Day.MONDAY, 15, "B202");
        answerYes[0] = false;
        modify.applyClicked();
        check(questions.size() == 1 && questions.get(0).endsWith("Apply the change anyway?"), "dialog 5: soft-constraint warning asks Yes/No");
        check(questions.get(0).contains("[!] SC-03 Avoiding gaps"), "dialog 5: the question shows the warning text");
        check("Mon 11:00-13:00".equals(slotOf(window, "SENG401-L")) && modify.getResultText().contains("Change not applied"), "dialog 5: 'No' keeps the assignment");
        answerYes[0] = true;
        modify.applyClicked();
        check("Mon 15:00-17:00".equals(slotOf(window, "SENG401-L")), "dialog 5: 'Yes' applies the change");
        check(window.getStatusText().endsWith("2 warnings"), "dialog 5: status bar shows 2 warnings");

        // 6. removal confirmation
        modify.selectSession("SENG401-T");
        questions.clear();
        answerYes[0] = false;
        modify.removeClicked();
        check(questions.size() == 1 && questions.get(0).equals("Remove the assignment of SENG401-T?"), "dialog 6: removal asks for confirmation");
        check(window.getTimetable().findScheduled("SENG401-T") != null, "dialog 6: 'No' keeps the assignment");
        answerYes[0] = true;
        modify.removeClicked();
        check(window.getTimetable().findScheduled("SENG401-T") == null && window.getTimetable().findUnscheduled("SENG401-T") != null, "dialog 6: 'Yes' removes it");

        // 7. option 7 when no session has a NO ROOM problem
        window.setDataFolder("tests/data/success");
        window.loadData();                       // answerYes is true: the current timetable is discarded
        window.generateTimetable();
        messages.clear();
        window.generateClassroomRequest();
        check(messages.size() == 1 && messages.get(0).startsWith("No session has a NO ROOM problem"), "dialog 7: option 7 without a NO ROOM session shows the note");

        // 8. missing input file
        window.setDataFolder("tests/data/missing-file");
        messages.clear();
        window.loadData();
        check(messages.size() == 1 && messages.get(0).startsWith("Input data not loaded: a file is missing"), "dialog 8: missing file reported");
        check(window.getTimetable() == null && window.getStatusText().startsWith("No input data loaded"), "dialog 8: nothing loaded, timetable discarded");
        messages.clear();
        window.generateTimetable();
        check(messages.size() == 1 && messages.get(0).startsWith("No input data loaded"), "dialog 8: option 2 refused after the failed load");

        // 9. exit asks for confirmation ('Yes' ends the program, so only 'No' is automated)
        questions.clear();
        answerYes[0] = false;
        window.exit();
        check(questions.size() == 1 && questions.get(0).equals("Exit the application?") && window.isDisplayable(), "dialog 9: exit asks for confirmation; 'No' keeps the window");
        window.dispose();
    }

    private static String slotOf(MainWindow window, String sessionId) {
        Session session = window.getTimetable().findScheduled(sessionId);
        return session == null ? null : session.getAssignedSlot().toString();
    }

    /** Two Year-1 sessions placed in the same hour must be reported as a conflict by the grid model. */
    private static void conflictMarkingTest() {
        Room a101 = new Room("A101", RoomType.CLASSROOM, 80);
        Course c1 = new Course("TEST101", "Test course 1", 1, "I01", 2, 0, 20, RoomType.CLASSROOM);
        Course c2 = new Course("TEST102", "Test course 2", 1, "I01", 2, 0, 20, RoomType.CLASSROOM);
        Session s1 = c1.createSessions().get(0);
        Session s2 = c2.createSessions().get(0);
        Timetable t = new Timetable();
        s1.assign(new TimeSlot(Day.MONDAY, 9, 2), a101);
        s2.assign(new TimeSlot(Day.MONDAY, 10, 2), a101);     // overlaps s1 at 10:00-11:00
        t.addScheduled(s1);
        t.addScheduled(s2);
        TimetableTableModel model = new TimetableTableModel();
        model.setTimetable(t, 1);
        check(!model.isConflict(0, 1), "Mon 09:00 has one session: no conflict");
        check(model.isConflict(1, 1), "Mon 10:00 has two sessions: conflict marked");
        check(!model.isConflict(0, 2), "Tue 09:00 is empty: no conflict");
    }

    private static void check(boolean condition, String what) {
        System.out.println((condition ? "  [OK]   " : "  [FAIL] ") + what);
        if (!condition) {
            failures++;
        }
    }

    /** Paints the window into a PNG file (off-screen rendering, no screen capture needed). */
    private static void screenshot(MainWindow window, File folder, String name) throws Exception {
        if (folder == null) {
            return;
        }
        BufferedImage image = new BufferedImage(window.getWidth(), window.getHeight(), BufferedImage.TYPE_INT_RGB);
        window.printAll(image.getGraphics());
        ImageIO.write(image, "png", new File(folder, name + ".png"));
    }
}
