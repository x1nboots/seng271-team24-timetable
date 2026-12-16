import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.awt.Font;
import java.util.List;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;

/**
 * Screen 7 in the GUI (menu option 7): the sessions with a NO ROOM problem in a combo box, the
 * suggested time, the e-mail draft built by ReportWriter.buildClassroomRequestEmail and a button
 * that saves the draft to output/classroom_request_<COURSE>.txt (FR-24, FR-25, FR-32, FR-33).
 */
public class ClassroomRequestPanel extends JPanel {

    private final JComboBox<String> sessionBox;
    private final JLabel suggestedLabel;
    private final JTextArea draftArea;
    private final JLabel savedLabel;
    private List<UnscheduledSession> noRoom;
    private Timetable timetable;
    private DataStore dataStore;
    private Scheduler scheduler;
    private ReportWriter reportWriter;

    public ClassroomRequestPanel() {
        super(new BorderLayout(10, 10));
        sessionBox = new JComboBox<>();
        sessionBox.addActionListener(e -> refresh());
        JButton saveButton = MainWindow.button("Save this email to a file");
        saveButton.addActionListener(e -> saveDraft());
        JPanel top = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 6));
        top.add(new JLabel("Session without a suitable room:"));
        top.add(sessionBox);
        top.add(saveButton);
        suggestedLabel = new JLabel(" ");
        JPanel north = new JPanel(new BorderLayout());
        north.add(top, BorderLayout.NORTH);
        north.add(suggestedLabel, BorderLayout.SOUTH);
        add(north, BorderLayout.NORTH);

        draftArea = new JTextArea();
        draftArea.setEditable(false);
        draftArea.setFont(new Font(Font.MONOSPACED, Font.PLAIN, MainWindow.TEXT_SIZE));
        add(new JScrollPane(draftArea), BorderLayout.CENTER);
        savedLabel = new JLabel(" ");
        add(savedLabel, BorderLayout.SOUTH);
    }

    /** Fills the list of NO ROOM sessions; returns false (and shows a note) if there is none. */
    public boolean showTimetable(Timetable timetable, DataStore store, Scheduler scheduler, ReportWriter reportWriter) {
        this.timetable = timetable;
        this.dataStore = store;
        this.scheduler = scheduler;
        this.reportWriter = reportWriter;
        this.noRoom = timetable.getNoRoomSessions();
        sessionBox.removeAllItems();
        for (UnscheduledSession u : noRoom) {
            sessionBox.addItem(reportWriter.noRoomSummary(u.getSession()));
        }
        savedLabel.setText(" ");
        if (noRoom.isEmpty()) {
            suggestedLabel.setText("No session has a NO ROOM problem; no classroom request is needed.");
            draftArea.setText("");
            return false;
        }
        refresh();
        return true;
    }

    public void selectSession(int index) {
        sessionBox.setSelectedIndex(index);
    }

    public String getDraftText() {
        return draftArea.getText();
    }

    /** Saves the shown draft; returns the file path, or null if nothing is selected or writing failed. */
    public String saveDraft() {
        Session session = selectedSession();
        if (session == null || draftArea.getText().isEmpty()) {
            return null;
        }
        String path = reportWriter.classroomRequestPath(session);
        boolean ok = reportWriter.saveText(draftArea.getText(), path);
        savedLabel.setText(ok ? "Saved to " + path : "Could not save " + path);
        return ok ? path : null;
    }

    private Session selectedSession() {
        int i = sessionBox.getSelectedIndex();
        return noRoom == null || i < 0 || i >= noRoom.size() ? null : noRoom.get(i).getSession();
    }

    /** Builds the suggested time and the draft for the selected session. */
    private void refresh() {
        Session session = selectedSession();
        if (session == null) {
            return;
        }
        TimeSlot suggested = scheduler.suggestTime(session, dataStore, timetable);
        suggestedLabel.setText("Suggested time (year group and instructor both free): "
                + (suggested == null ? "none found" : suggested.toString()));
        draftArea.setText(reportWriter.buildClassroomRequestEmail(session, suggested));
        draftArea.setCaretPosition(0);
        savedLabel.setText(" ");
    }
}
