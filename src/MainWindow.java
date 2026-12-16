import java.awt.BorderLayout;
import java.awt.CardLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Insets;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.io.File;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Predicate;
import javax.swing.BorderFactory;
import javax.swing.Box;
import javax.swing.BoxLayout;
import javax.swing.JButton;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.JTextArea;
import javax.swing.JTextPane;
import javax.swing.UIDefaults;
import javax.swing.UIManager;
import javax.swing.table.DefaultTableCellRenderer;
import javax.swing.plaf.FontUIResource;
import javax.swing.table.DefaultTableModel;
import javax.swing.text.SimpleAttributeSet;
import javax.swing.text.StyleConstants;
import javax.swing.text.StyledDocument;

/**
 * Main window of the Swing user interface. The buttons on the left are the nine options of the
 * console menu (Screen 1); the result of the chosen option is shown in the centre, the status
 * bar at the bottom tells what has been loaded and generated. The window owns the same objects
 * as ConsoleMenu (DataStore, DataLoader, Scheduler, ReportWriter, Timetable) and calls the same
 * methods, so both user interfaces share all business logic (Screens 2-7 and the file output).
 */
public class MainWindow extends JFrame {

    static final int TEXT_SIZE = 14;        // normal text (labels, buttons, tables, dialogs)
    static final int HEADING_SIZE = 18;     // screen headings and the menu title
    static final int ROW_HEIGHT = 28;       // table rows (the weekly grid uses 32)
    private static final Font MONO = new Font(Font.MONOSPACED, Font.PLAIN, TEXT_SIZE);

    private final DataStore dataStore;
    private final DataLoader dataLoader;
    private final ConstraintChecker checker;
    private final SoftConstraintChecker softChecker;
    private final Scheduler scheduler;
    private final ReportWriter reportWriter;
    private String dataFolder;            // folder with the four input files, normally "data"
    private Timetable timetable;
    private Predicate<String> confirmer;  // answers the Yes/No questions (a dialog; the GUI test replaces it)
    private Consumer<String> messenger;   // receives the error / information texts (null = show a dialog)

    private final CardLayout cards;
    private final JPanel cardPanel;
    private final JTextArea loadArea;           // Screen 2 text
    private final JTextPane generateArea;       // Screen 3 text, [FAIL] lines in red
    private final TimetablePanel timetablePanel; // Screen 4
    private final DefaultTableModel scheduledModel;    // option 4
    private final DefaultTableModel unscheduledModel;  // Screen 5
    private final JTextArea warningsArea;              // Screen 5, soft-constraint warnings
    private final ModifyPanel modifyPanel;             // Screen 6
    private final ClassroomRequestPanel requestPanel;  // Screen 7
    private final JTextArea saveArea;                  // option 8
    private final JLabel folderLabel;
    private final JLabel statusLabel;

    public MainWindow(String dataFolder) {
        super("Department Course Timetable Management System - Team 24");
        this.dataFolder = dataFolder;
        this.dataStore = new DataStore();
        this.dataLoader = new DataLoader();
        this.checker = new ConstraintChecker();
        this.softChecker = new SoftConstraintChecker();
        this.scheduler = new Scheduler(checker, softChecker);
        this.reportWriter = new ReportWriter();
        this.timetable = null;
        this.confirmer = question -> JOptionPane.showConfirmDialog(this, question, "Please confirm",
                JOptionPane.YES_NO_OPTION, JOptionPane.QUESTION_MESSAGE) == JOptionPane.YES_OPTION;
        this.messenger = null;
        setDefaultFontSize(TEXT_SIZE);          // before any component is created

        // ---- left: the menu (Screen 1) and the data folder ----
        JPanel menu = new JPanel();
        menu.setLayout(new BoxLayout(menu, BoxLayout.Y_AXIS));
        menu.setBorder(BorderFactory.createEmptyBorder(12, 12, 12, 12));
        JLabel title = heading("MAIN MENU");
        title.setAlignmentX(Component.LEFT_ALIGNMENT);
        menu.add(title);
        menu.add(Box.createVerticalStrut(10));
        addMenuButton(menu, "1. Load input data", this::loadData);
        addMenuButton(menu, "2. Generate timetable automatically", this::generateTimetable);
        addMenuButton(menu, "3. View timetable by year group", this::viewTimetableByYear);
        addMenuButton(menu, "4. View all scheduled sessions", this::viewAllScheduled);
        addMenuButton(menu, "5. View unscheduled sessions and warnings", this::viewUnscheduled);
        addMenuButton(menu, "6. Modify / remove an assignment", this::modifyOrRemoveAssignment);
        addMenuButton(menu, "7. Generate classroom request email", this::generateClassroomRequest);
        addMenuButton(menu, "8. Save timetable to file", this::saveTimetable);
        menu.add(Box.createVerticalStrut(16));
        addMenuButton(menu, "0. Exit", this::exit);
        menu.add(Box.createVerticalStrut(24));
        folderLabel = new JLabel();
        folderLabel.setAlignmentX(Component.LEFT_ALIGNMENT);
        updateFolderLabel();
        menu.add(folderLabel);
        menu.add(Box.createVerticalStrut(6));
        addMenuButton(menu, "Change data folder...", this::chooseDataFolder);
        menu.add(Box.createVerticalGlue());
        add(menu, BorderLayout.WEST);

        // ---- centre: one card per screen ----
        cards = new CardLayout();
        cardPanel = new JPanel(cards);
        cardPanel.setBorder(BorderFactory.createEmptyBorder(12, 0, 12, 12));

        JTextArea welcome = textArea();
        welcome.setText("Welcome.\n\nUse the options in the order of the menu:\n"
                + "  1  loads the four input files from the data folder,\n"
                + "  2  generates the weekly timetable,\n"
                + "  3, 4, 5  show the results,\n"
                + "  6  moves, places or removes one assignment (same constraint checks),\n"
                + "  7  writes the classroom request e-mail for a session without a room,\n"
                + "  8  saves the timetables and reports to the output folder.");
        cardPanel.add(new JScrollPane(welcome), "welcome");

        loadArea = textArea();
        cardPanel.add(titled("Load input data (Screen 2)", new JScrollPane(loadArea)), "load");

        generateArea = new JTextPane();
        generateArea.setEditable(false);
        generateArea.setFont(MONO);
        cardPanel.add(titled("Automatic timetable generation (Screen 3) - [FAIL] lines in red",
                new JScrollPane(generateArea)), "generate");

        timetablePanel = new TimetablePanel();
        cardPanel.add(titled("Weekly timetable by year group (Screen 4)", timetablePanel), "timetable");

        scheduledModel = readOnlyModel("Session", "Course title", "Instructor", "Day and time", "Room");
        JTable scheduledTable = table(scheduledModel);
        setColumnWidths(scheduledTable, 100, 340, 170, 150, 70);
        cardPanel.add(titled("All scheduled sessions", new JScrollPane(scheduledTable)), "scheduled");

        unscheduledModel = readOnlyModel("#", "Session", "Year", "Hours", "Students", "Problem type", "Reason");
        JTable unscheduledTable = table(unscheduledModel);
        unscheduledTable.setDefaultRenderer(Object.class, new RedTextRenderer());
        setColumnWidths(unscheduledTable, 36, 90, 50, 60, 80, 120, 520);
        warningsArea = textArea();
        JPanel unscheduledPanel = new JPanel(new BorderLayout(0, 10));
        unscheduledPanel.add(new JScrollPane(unscheduledTable), BorderLayout.CENTER);
        JPanel bottom = new JPanel(new BorderLayout(0, 6));
        bottom.add(wrappedLabel("NO ROOM sessions can be solved with a classroom request (option 7). "
                + "CONSTRAINT sessions must be resolved by the coordinator (change the request, the instructor's "
                + "availability or the data)."), BorderLayout.NORTH);
        JScrollPane warningsScroll = new JScrollPane(warningsArea);
        warningsScroll.setPreferredSize(new Dimension(100, 130));
        bottom.add(warningsScroll, BorderLayout.CENTER);
        unscheduledPanel.add(bottom, BorderLayout.SOUTH);
        cardPanel.add(titled("Unscheduled sessions and warnings (Screen 5) - unscheduled sessions in red",
                unscheduledPanel), "unscheduled");

        modifyPanel = new ModifyPanel(this::updateStatus, this::confirm);
        cardPanel.add(titled("Modify / remove an assignment (Screen 6) - violated hard constraints in red", modifyPanel), "modify");
        requestPanel = new ClassroomRequestPanel();
        cardPanel.add(titled("Classroom request e-mail (Screen 7)", requestPanel), "request");
        saveArea = textArea();
        cardPanel.add(titled("Save timetable to file", new JScrollPane(saveArea)), "save");
        add(cardPanel, BorderLayout.CENTER);

        // ---- bottom: status bar ----
        statusLabel = new JLabel();
        statusLabel.setBorder(BorderFactory.createEmptyBorder(6, 12, 6, 12));
        add(statusLabel, BorderLayout.SOUTH);
        updateStatus();

        setDefaultCloseOperation(JFrame.DO_NOTHING_ON_CLOSE);   // the X button asks like option 0
        addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosing(WindowEvent e) {
                exit();
            }
        });
        setSize(1280, 800);
        setMinimumSize(new Dimension(1000, 650));   // the layouts stretch with the window; smaller would clip Screen 4
        setResizable(true);                          // resizing and maximizing are allowed
        setLocationRelativeTo(null);                 // centred on the screen
    }

    // ---------------------------------------------------------------- menu options

    /** Option 1 (Screen 2): same steps as ConsoleMenu.loadData, text shown in the window. */
    public void loadData() {
        if (timetable != null && !confirm("Loading the input files again discards the current timetable.\nContinue?")) {
            return;
        }
        boolean ok = dataLoader.loadAll(dataStore, dataFolder);
        String text = ConsoleCapture.capture(
                () -> reportWriter.printLoadSummary(dataStore, dataLoader.getWarnings(), dataFolder, ok));
        loadArea.setText("=== LOAD INPUT DATA ===\n" + text);
        loadArea.setCaretPosition(0);
        cards.show(cardPanel, "load");
        timetable = null;               // the store was reloaded (or emptied by a failed load): an old timetable is no longer valid
        if (!ok) {
            StringBuilder missing = new StringBuilder();
            for (String warning : dataLoader.getWarnings()) {
                if (warning.startsWith("File")) {
                    missing.append('\n').append(warning);
                }
            }
            error("Input data not loaded: a file is missing." + missing
                    + "\n\nFix the files in " + dataFolder + "/ and use option 1 again.");
        }
        updateStatus();
    }

    /** Option 2 (Screen 3): runs Scheduler.generate and shows its [OK]/[FAIL] lines and the summary. */
    public void generateTimetable() {
        if (!requireData()) {
            return;
        }
        if (timetable != null && !confirm("A timetable already exists. Replace it with a newly generated one?")) {
            return;
        }
        String text = ConsoleCapture.capture(() -> {
            timetable = scheduler.generate(dataStore);
            reportWriter.printGenerationSummary(timetable);
        });
        showLog(generateArea, "=== AUTOMATIC TIMETABLE GENERATION ===\n" + text, "[FAIL]");
        cards.show(cardPanel, "generate");
        updateStatus();
    }

    /** Option 3 (Screen 4): the grid of the year group selected in the panel. */
    public void viewTimetableByYear() {
        if (!requireTimetable()) {
            return;
        }
        timetablePanel.showTimetable(timetable, dataStore, timetablePanel.getSelectedYear());
        cards.show(cardPanel, "timetable");
    }

    /** Option 4: every scheduled session with code, title, instructor, day/time and room. */
    public void viewAllScheduled() {
        if (!requireTimetable()) {
            return;
        }
        scheduledModel.setRowCount(0);
        for (Session s : timetable.getScheduledSessions()) {
            Course c = s.getCourse();
            scheduledModel.addRow(new Object[] {s.getId(), c.getTitle(), instructorText(dataStore, c.getInstructorId()),
                    s.getAssignedSlot().toString(), s.getAssignedRoom().getId()});
        }
        cards.show(cardPanel, "scheduled");
    }

    /** Option 5 (Screen 5): unscheduled sessions (red) and the soft-constraint warnings. */
    public void viewUnscheduled() {
        if (!requireTimetable()) {
            return;
        }
        unscheduledModel.setRowCount(0);
        int n = 1;
        for (UnscheduledSession u : timetable.getUnscheduledSessions()) {
            Session s = u.getSession();
            unscheduledModel.addRow(new Object[] {n++, s.getId(), s.getCourse().getYear(), s.getLength(),
                    s.getCourse().getStudents(), u.getProblemType().getLabel(), u.getReason()});
        }
        warningsArea.setText(ConsoleCapture.capture(() -> reportWriter.printWarnings(timetable)));
        cards.show(cardPanel, "unscheduled");
    }

    /** Option 6 (Screen 6): the modification form; the checks run in AssignmentEditor. */
    public void modifyOrRemoveAssignment() {
        if (!requireTimetable()) {
            return;
        }
        modifyPanel.showTimetable(timetable, dataStore, checker, softChecker);
        cards.show(cardPanel, "modify");
    }

    /** Option 7 (Screen 7): e-mail draft for a NO ROOM session. */
    public void generateClassroomRequest() {
        if (!requireTimetable()) {
            return;
        }
        if (!requestPanel.showTimetable(timetable, dataStore, scheduler, reportWriter)) {
            info("No session has a NO ROOM problem; no classroom request is needed.");
        }
        cards.show(cardPanel, "request");
    }

    /** Option 8: writes the year-group timetables, the session list and the unscheduled report to output/. */
    public void saveTimetable() {
        if (!requireTimetable()) {
            return;
        }
        List<String> written = new ArrayList<>();
        String problems = ConsoleCapture.capture(() -> written.addAll(reportWriter.saveAll(timetable)));   // "Could not write ..." lines, if any
        StringBuilder sb = new StringBuilder("=== SAVE TIMETABLE ===\n");
        for (String path : written) {
            sb.append("Saved ").append(path).append('\n');
        }
        sb.append(problems);
        sb.append(written.size()).append(" files written to ").append(ReportWriter.OUTPUT_FOLDER).append("/.\n");
        saveArea.setText(sb.toString());
        cards.show(cardPanel, "save");
    }

    /** Option 0: asks for confirmation, then closes the application. */
    public void exit() {
        if (confirm("Exit the application?")) {
            dispose();
            System.exit(0);
        }
    }

    /** Lets the user pick another folder with the four input files (like the program argument of Main). */
    private void chooseDataFolder() {
        JFileChooser chooser = new JFileChooser(new File(dataFolder).getAbsoluteFile().getParentFile());
        chooser.setDialogTitle("Select the folder with courses.csv, instructors.txt, rooms.csv, constraints.txt");
        chooser.setFileSelectionMode(JFileChooser.DIRECTORIES_ONLY);
        if (chooser.showOpenDialog(this) == JFileChooser.APPROVE_OPTION) {
            setDataFolder(chooser.getSelectedFile().getPath());
            info("Data folder set to " + dataFolder + ".\nUse option 1 to load the files from it.");
        }
    }

    /** Uses another folder for option 1 (the folder chooser and the GUI test call this). */
    public void setDataFolder(String folder) {
        dataFolder = folder;
        updateFolderLabel();
    }

    /**
     * Replaces the dialogs: the GUI test answers the Yes/No questions and collects the messages
     * here, so that no dialog blocks the test. The window itself always uses JOptionPane.
     */
    public void setDialogHandlers(Predicate<String> confirmer, Consumer<String> messenger) {
        this.confirmer = confirmer;
        this.messenger = messenger;
    }

    // ---------------------------------------------------------------- checks and messages

    /** True if input data has been loaded; otherwise explains what to do first (same text as the console). */
    private boolean requireData() {
        if (!dataStore.isLoaded()) {
            error("No input data loaded. Please use option 1 first.");
            return false;
        }
        return true;
    }

    /** True if a timetable exists; otherwise explains what to do first (same text as the console). */
    private boolean requireTimetable() {
        if (timetable == null) {
            error("No timetable yet. Please generate one with option 2 first.");
            return false;
        }
        return true;
    }

    private boolean confirm(String question) {
        return confirmer.test(question);
    }

    private void error(String message) {
        if (messenger != null) {
            messenger.accept(message);
            return;
        }
        JOptionPane.showMessageDialog(this, message, "Error", JOptionPane.ERROR_MESSAGE);
    }

    private void info(String message) {
        if (messenger != null) {
            messenger.accept(message);
            return;
        }
        JOptionPane.showMessageDialog(this, message, "Information", JOptionPane.INFORMATION_MESSAGE);
    }

    /** Status bar: what is loaded and whether a timetable exists. */
    private void updateStatus() {
        String data = dataStore.isLoaded()
                ? "Data: " + dataStore.getCourses().size() + " courses, " + dataStore.getInstructors().size()
                  + " instructors, " + dataStore.getRooms().size() + " rooms, " + dataStore.getRequests().size() + " requests"
                : "No input data loaded";
        String tt = timetable == null ? "no timetable yet"
                : "timetable: " + timetable.getScheduledSessions().size() + " scheduled, "
                  + timetable.getUnscheduledSessions().size() + " unscheduled, " + timetable.getWarnings().size() + " warnings";
        statusLabel.setText(data + "  |  " + tt);
    }

    private void updateFolderLabel() {
        folderLabel.setText("<html>Data folder:<br><b>" + dataFolder + "</b></html>");
    }

    /** Instructor name and id for the tables, e.g. "Dr. Kaya (I01)"; the id alone if unknown (shared with TimetablePanel). */
    public static String instructorText(DataStore store, String instructorId) {
        Instructor instructor = store == null ? null : store.getInstructor(instructorId);
        return instructor == null ? instructorId : instructor.getName() + " (" + instructor.getId() + ")";
    }

    /**
     * Puts console text into the pane; every line that contains one of the markers (e.g. "[FAIL]")
     * is shown in red and bold. Shared with ModifyPanel.
     */
    public static void showLog(JTextPane pane, String text, String... redMarkers) {
        pane.setText("");
        StyledDocument doc = pane.getStyledDocument();
        SimpleAttributeSet normal = new SimpleAttributeSet();
        SimpleAttributeSet red = new SimpleAttributeSet();
        StyleConstants.setForeground(red, Color.RED);
        StyleConstants.setBold(red, true);
        try {
            for (String line : text.split("\n", -1)) {
                boolean isRed = false;
                for (String marker : redMarkers) {
                    isRed = isRed || line.contains(marker);
                }
                doc.insertString(doc.getLength(), line + "\n", isRed ? red : normal);
            }
        } catch (javax.swing.text.BadLocationException e) {
            pane.setText(text);          // cannot happen when appending at the end; plain text as fallback
        }
        pane.setCaretPosition(0);
    }

    // ---------------------------------------------------------------- small builders

    private void addMenuButton(JPanel menu, String text, Runnable action) {
        JButton button = button(text);
        button.setAlignmentX(Component.LEFT_ALIGNMENT);
        button.setMaximumSize(new Dimension(340, 42));
        button.setHorizontalAlignment(JButton.LEFT);
        button.addActionListener(e -> action.run());
        menu.add(button);
        menu.add(Box.createVerticalStrut(6));
    }

    /** A button with a little more padding than the Swing default (shared with the panels). */
    static JButton button(String text) {
        JButton button = new JButton(text);
        button.setMargin(new Insets(8, 14, 8, 14));
        return button;
    }

    /** A bold heading label (HEADING_SIZE) for the screens and the menu title. */
    static JLabel heading(String text) {
        JLabel label = new JLabel(text);
        label.setFont(label.getFont().deriveFont(Font.BOLD, (float) HEADING_SIZE));
        return label;
    }

    /**
     * A read-only table with taller rows (shared with TimetablePanel). A cell whose text does not
     * fit into its column shows the full text as a tooltip.
     */
    static JTable table(javax.swing.table.TableModel model) {
        JTable table = new JTable(model) {
            @Override
            public String getToolTipText(java.awt.event.MouseEvent event) {
                int row = rowAtPoint(event.getPoint());
                int column = columnAtPoint(event.getPoint());
                if (row < 0 || column < 0 || getValueAt(row, column) == null) {
                    return null;
                }
                Component cell = prepareRenderer(getCellRenderer(row, column), row, column);
                boolean truncated = cell.getPreferredSize().width > getCellRect(row, column, false).width;
                return truncated ? getValueAt(row, column).toString() : null;
            }
        };
        table.setFocusable(false);
        table.setRowHeight(ROW_HEIGHT);
        table.getTableHeader().setReorderingAllowed(false);
        return table;
    }

    /** Sets every default Swing font (buttons, labels, tables, combo boxes, dialogs) to the given size, style unchanged. */
    private static void setDefaultFontSize(int size) {
        UIDefaults defaults = UIManager.getLookAndFeelDefaults();
        for (Object key : new ArrayList<>(defaults.keySet())) {
            if (defaults.get(key) instanceof FontUIResource font) {
                defaults.put(key, new FontUIResource(font.getName(), font.getStyle(), size));
            }
        }
    }

    private JTextArea textArea() {
        JTextArea area = new JTextArea();
        area.setEditable(false);
        area.setFont(MONO);
        return area;
    }

    /** A read-only text that wraps at the window width (a JLabel would be cut off). */
    private JTextArea wrappedLabel(String text) {
        JTextArea area = new JTextArea(text);
        area.setEditable(false);
        area.setFocusable(false);
        area.setLineWrap(true);
        area.setWrapStyleWord(true);
        area.setOpaque(false);
        area.setFont(new JLabel().getFont());
        return area;
    }

    private JPanel titled(String heading, Component content) {
        JPanel panel = new JPanel(new BorderLayout(0, 8));
        panel.add(heading(heading), BorderLayout.NORTH);
        panel.add(content, BorderLayout.CENTER);
        return panel;
    }

    /** Preferred column widths of a table, in the order of its columns. */
    static void setColumnWidths(JTable table, int... widths) {
        for (int i = 0; i < widths.length && i < table.getColumnCount(); i++) {
            table.getColumnModel().getColumn(i).setPreferredWidth(widths[i]);
        }
    }

    /** A table model whose cells cannot be edited (shared with TimetablePanel). */
    public static DefaultTableModel readOnlyModel(String... columns) {
        return new DefaultTableModel(columns, 0) {
            @Override
            public boolean isCellEditable(int row, int column) {
                return false;
            }
        };
    }

    /** Renders every cell of the unscheduled table in red: these sessions have a scheduling conflict. */
    private static class RedTextRenderer extends DefaultTableCellRenderer {
        @Override
        public Component getTableCellRendererComponent(JTable table, Object value, boolean isSelected,
                                                       boolean hasFocus, int row, int column) {
            Component cell = super.getTableCellRendererComponent(table, value, isSelected, hasFocus, row, column);
            cell.setForeground(Color.RED);
            return cell;
        }
    }

    // ---------------------------------------------------------------- getters (used by tests)

    public DataStore getDataStore() {
        return dataStore;
    }

    public Timetable getTimetable() {
        return timetable;
    }

    public TimetablePanel getTimetablePanel() {
        return timetablePanel;
    }

    public DefaultTableModel getScheduledModel() {
        return scheduledModel;
    }

    public DefaultTableModel getUnscheduledModel() {
        return unscheduledModel;
    }

    public ModifyPanel getModifyPanel() {
        return modifyPanel;
    }

    public ClassroomRequestPanel getRequestPanel() {
        return requestPanel;
    }

    public String getSaveText() {
        return saveArea.getText();
    }

    public String getLoadText() {
        return loadArea.getText();
    }

    public String getGenerateText() {
        return generateArea.getText();
    }

    public String getStatusText() {
        return statusLabel.getText();
    }
}
