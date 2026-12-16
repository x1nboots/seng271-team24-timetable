import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.awt.Font;
import java.util.List;
import java.util.function.Predicate;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextPane;

/**
 * Screen 6 in the GUI (menu option 6): a small form (session, new day, start time, room) with the
 * buttons "Check and apply" and "Remove assignment". The checks and changes are done by the same
 * AssignmentEditor as in the console menu: a hard-constraint violation is shown in red and rejects
 * the change, a soft-constraint warning asks for confirmation, a removal asks for confirmation.
 */
public class ModifyPanel extends JPanel {

    private final JComboBox<String> sessionBox;
    private final JComboBox<Day> dayBox;
    private final JComboBox<String> hourBox;
    private final JComboBox<String> roomBox;
    private final JLabel currentLabel;
    private final JTextPane resultPane;
    private final Runnable onChanged;     // tells the main window to refresh the status bar
    private final Predicate<String> confirm;   // asks the Yes/No question (MainWindow.confirm)
    private AssignmentEditor editor;
    private Timetable timetable;
    private DataStore dataStore;
    private boolean confirmationNeeded;   // the last moveSelected(false) stopped because of soft-constraint warnings

    public ModifyPanel(Runnable onChanged, Predicate<String> confirm) {
        super(new BorderLayout(10, 10));
        this.onChanged = onChanged;
        this.confirm = confirm;

        sessionBox = new JComboBox<>();
        sessionBox.addActionListener(e -> showCurrentAssignment());
        dayBox = new JComboBox<>(Day.values());
        hourBox = new JComboBox<>();
        for (int h = TimeSlot.WORK_START; h < TimeSlot.WORK_END; h++) {
            hourBox.addItem(String.format("%02d:00", h));
        }
        roomBox = new JComboBox<>();
        currentLabel = new JLabel(" ");

        JPanel form = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 6));
        form.add(new JLabel("Session:"));
        form.add(sessionBox);
        form.add(new JLabel("   New day:"));
        form.add(dayBox);
        form.add(new JLabel("Start:"));
        form.add(hourBox);
        form.add(new JLabel("Room:"));
        form.add(roomBox);

        JPanel buttons = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 6));     // second row: buttons and current assignment
        JButton applyButton = MainWindow.button("Check and apply");
        applyButton.addActionListener(e -> applyClicked());
        buttons.add(applyButton);
        JButton removeButton = MainWindow.button("Remove assignment");
        removeButton.addActionListener(e -> removeClicked());
        buttons.add(removeButton);
        buttons.add(currentLabel);

        JPanel top = new JPanel(new BorderLayout());
        top.add(form, BorderLayout.NORTH);
        top.add(buttons, BorderLayout.SOUTH);
        add(top, BorderLayout.NORTH);

        resultPane = new JTextPane();
        resultPane.setEditable(false);
        resultPane.setFont(new Font(Font.MONOSPACED, Font.PLAIN, MainWindow.TEXT_SIZE));
        add(new JScrollPane(resultPane), BorderLayout.CENTER);
    }

    /** Prepares the form for the given timetable (called every time option 6 is chosen). */
    public void showTimetable(Timetable timetable, DataStore store, ConstraintChecker checker,
                              SoftConstraintChecker softChecker) {
        this.timetable = timetable;
        this.dataStore = store;
        this.editor = new AssignmentEditor(checker, softChecker, store, timetable);
        String selected = (String) sessionBox.getSelectedItem();
        sessionBox.removeAllItems();
        for (Session s : timetable.getAllSessions()) {
            sessionBox.addItem(s.getId());
        }
        if (selected != null) {
            sessionBox.setSelectedItem(selected);
        }
        roomBox.removeAllItems();
        for (Room r : store.getRooms().values()) {
            roomBox.addItem(r.getId());
        }
        showCurrentAssignment();
        resultPane.setText("");
    }

    public void selectSession(String sessionId) {
        sessionBox.setSelectedItem(sessionId);
    }

    public void selectTarget(Day day, int startHour, String roomId) {
        dayBox.setSelectedItem(day);
        hourBox.setSelectedItem(String.format("%02d:00", startHour));
        roomBox.setSelectedItem(roomId);
    }

    /**
     * Checks and applies the move of the form (Screen 6 steps). Returns the text that is shown.
     * With acceptWarnings = false a soft-constraint violation stops before applying, so that the
     * caller can ask the user; the button handler then calls the method again with true.
     */
    public String moveSelected(boolean acceptWarnings) {
        confirmationNeeded = false;
        Session session = selectedSession();
        Room room = dataStore.getRoom((String) roomBox.getSelectedItem());
        if (session == null || room == null) {
            return show("Select a session and a room first.");
        }
        int start = Integer.parseInt(((String) hourBox.getSelectedItem()).substring(0, 2));
        TimeSlot slot = new TimeSlot((Day) dayBox.getSelectedItem(), start, session.getLength());
        StringBuilder sb = new StringBuilder("Checking hard constraints for " + session.getId() + " -> " + slot + ", " + room.getId() + "\n");
        List<String> violations = editor.checkMove(session, slot, room);
        if (!violations.isEmpty()) {
            for (String v : violations) {
                sb.append("  [X] ").append(v).append('\n');
            }
            sb.append("Modification REJECTED. The current assignment is kept.\n");
            return show(sb.toString());
        }
        sb.append("  [OK] All hard constraints satisfied.\n");
        List<String> warnings = editor.previewWarnings(session, slot, room);
        for (String w : warnings) {
            sb.append("  [!] ").append(w).append('\n');
        }
        if (!warnings.isEmpty() && !acceptWarnings) {
            confirmationNeeded = true;
            sb.append("Soft-constraint warning(s): confirmation needed before the change is applied.\n");
            return show(sb.toString());
        }
        editor.apply(session, slot, room);
        sb.append("\nAssignment updated: ").append(session.getId()).append(" -> ").append(slot).append(", ").append(room.getId()).append('\n');
        showCurrentAssignment();
        onChanged.run();
        return show(sb.toString());
    }

    /** Removes the assignment of the selected session (FR-23); it then appears in the unscheduled list. */
    public String removeSelected() {
        Session session = selectedSession();
        if (session == null) {
            return show("Select a session first.");
        }
        if (!session.isScheduled()) {
            return show(session.getId() + " has no assignment to remove.");
        }
        editor.remove(session, "Removed by the coordinator (option 6)");
        showCurrentAssignment();
        onChanged.run();
        return show("Assignment removed: " + session.getId() + " is now listed as unscheduled (option 5).\n");
    }

    /** Button "Check and apply": a soft-constraint warning asks the user before the change is applied. */
    public void applyClicked() {
        String result = moveSelected(false);
        if (!confirmationNeeded) {
            return;                       // rejected or applied: the result is already shown
        }
        if (confirm.test("The change violates a soft constraint:\n\n" + result + "\nApply the change anyway?")) {
            moveSelected(true);
        } else {
            show(result + "Change not applied. The current assignment is kept.\n");
        }
    }

    /** Button "Remove assignment": asks for confirmation when the session is scheduled. */
    public void removeClicked() {
        Session session = selectedSession();
        if (session != null && session.isScheduled() && !confirm.test("Remove the assignment of " + session.getId() + "?")) {
            return;
        }
        removeSelected();
    }

    public String getResultText() {
        return resultPane.getText();
    }

    private Session selectedSession() {
        String id = (String) sessionBox.getSelectedItem();
        return id == null || editor == null ? null : editor.findSession(id);
    }

    private void showCurrentAssignment() {
        Session session = selectedSession();
        if (session == null) {
            currentLabel.setText(" ");
        } else if (session.isScheduled()) {
            currentLabel.setText("Current assignment of " + session.getId() + ": " + session.getAssignedSlot()
                    + ", " + session.getAssignedRoom().getId() + " (" + session.getLength() + " h)");
        } else {
            currentLabel.setText("Current assignment of " + session.getId() + ": none ("
                    + timetable.findUnscheduled(session.getId()).getReason() + ")");
        }
    }

    /** Puts the text into the result pane; the "[X]" violation lines and "Modification REJECTED" are red. */
    private String show(String text) {
        MainWindow.showLog(resultPane, text, "[X]", "Modification REJECTED");
        return text;
    }
}
