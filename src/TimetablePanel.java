import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.JTextArea;
import javax.swing.table.DefaultTableCellRenderer;
import javax.swing.table.DefaultTableModel;

/**
 * Screen 4 in the GUI (menu option 3): the weekly timetable of one year group as a JTable grid,
 * the session details below it and the unscheduled sessions of that year in red. All values come
 * from the Timetable and the DataStore; occupied cells are shaded, a cell with two overlapping
 * sessions (HC-03 conflict) would be painted red.
 */
public class TimetablePanel extends JPanel {

    private static final Color OCCUPIED = new Color(222, 235, 250);   // light blue
    private static final Color CONFLICT = new Color(255, 170, 170);   // red

    private final JComboBox<Integer> yearBox;
    private final TimetableTableModel gridModel;
    private final DefaultTableModel detailsModel;
    private final JTextArea unscheduledArea;
    private Timetable timetable;
    private DataStore dataStore;

    public TimetablePanel() {
        super(new BorderLayout(10, 10));
        this.timetable = null;
        this.dataStore = null;

        // top: year group chooser
        yearBox = new JComboBox<>(new Integer[] {1, 2, 3, 4});
        yearBox.addActionListener(e -> refresh());
        JPanel top = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 6));
        top.add(new JLabel("Year group:"));
        top.add(yearBox);
        top.add(new JLabel("   T = Theory, L = Laboratory. Shaded = occupied, red = two sessions in one hour (conflict)."));
        add(top, BorderLayout.NORTH);

        // middle: the weekly grid (JTable) and the session details (JTable)
        gridModel = new TimetableTableModel();
        JTable grid = MainWindow.table(gridModel);
        grid.setRowHeight(32);
        grid.setRowSelectionAllowed(false);
        grid.getColumnModel().getColumn(0).setPreferredWidth(100);
        grid.setDefaultRenderer(Object.class, new GridCellRenderer());
        JScrollPane gridScroll = new JScrollPane(grid);
        gridScroll.setPreferredSize(new Dimension(100, grid.getRowHeight() * gridModel.getRowCount() + 34));

        detailsModel = MainWindow.readOnlyModel("Session", "Course title", "Instructor", "Day and time", "Room");
        JTable details = MainWindow.table(detailsModel);
        MainWindow.setColumnWidths(details, 100, 340, 170, 150, 70);

        JPanel middle = new JPanel(new BorderLayout(0, 10));
        middle.add(gridScroll, BorderLayout.NORTH);
        middle.add(new JScrollPane(details), BorderLayout.CENTER);
        add(middle, BorderLayout.CENTER);

        // bottom: unscheduled sessions of this year group, in red
        unscheduledArea = new JTextArea(3, 40);
        unscheduledArea.setEditable(false);
        unscheduledArea.setForeground(Color.RED);
        unscheduledArea.setFont(new Font(Font.MONOSPACED, Font.PLAIN, MainWindow.TEXT_SIZE));
        add(new JScrollPane(unscheduledArea), BorderLayout.SOUTH);
    }

    /** Shows one year group of the timetable; the combo box is set to that year. */
    public void showTimetable(Timetable timetable, DataStore store, int year) {
        this.timetable = timetable;
        this.dataStore = store;
        yearBox.setSelectedItem(year);     // triggers refresh() through the action listener
        refresh();
    }

    public int getSelectedYear() {
        return (Integer) yearBox.getSelectedItem();
    }

    public TimetableTableModel getGridModel() {
        return gridModel;
    }

    public String getUnscheduledText() {
        return unscheduledArea.getText();
    }

    /** Fills the grid, the details table and the unscheduled list for the selected year group. */
    private void refresh() {
        int year = getSelectedYear();
        gridModel.setTimetable(timetable, year);
        detailsModel.setRowCount(0);
        unscheduledArea.setText("");
        if (timetable == null) {
            return;
        }
        for (Session s : timetable.getSessionsForYear(year)) {
            Course c = s.getCourse();
            detailsModel.addRow(new Object[] {s.getId(), c.getTitle(), MainWindow.instructorText(dataStore, c.getInstructorId()),
                    s.getAssignedSlot().toString(),
                    s.getAssignedRoom().getId()});
        }
        StringBuilder sb = new StringBuilder();
        for (UnscheduledSession u : timetable.getUnscheduledSessions()) {
            if (u.getSession().getCourse().getYear() == year) {
                sb.append("Not scheduled for Year ").append(year).append(": ").append(u.getSession().getId())
                  .append(" (").append(u.getSession().getLength()).append(" h) -> ")
                  .append(u.getProblemType().getLabel()).append(": ").append(u.getReason()).append('\n');
            }
        }
        unscheduledArea.setText(sb.toString());
    }

    /** Paints empty cells white, occupied cells light blue and conflicting cells red. */
    private class GridCellRenderer extends DefaultTableCellRenderer {
        @Override
        public Component getTableCellRendererComponent(JTable table, Object value, boolean isSelected,
                                                       boolean hasFocus, int row, int column) {
            Component cell = super.getTableCellRendererComponent(table, value, false, false, row, column);
            if (gridModel.isConflict(row, column)) {
                cell.setBackground(CONFLICT);
            } else if (gridModel.getSessionAt(row, column) != null) {
                cell.setBackground(OCCUPIED);
            } else {
                cell.setBackground(Color.WHITE);
            }
            return cell;
        }
    }
}
