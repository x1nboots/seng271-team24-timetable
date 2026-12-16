import javax.swing.table.AbstractTableModel;

/**
 * Table model of the weekly grid of one year group (Screen 4 shown as a JTable): one row per
 * one-hour slot from 09:00 to 17:00, a "Time" column and one column per working day. The cells
 * are read directly from the Timetable (getSessionAt), so the model never keeps its own copy of
 * the assignments and always shows the current timetable.
 */
public class TimetableTableModel extends AbstractTableModel {

    private Timetable timetable;   // null until a timetable has been generated
    private int year;

    public TimetableTableModel() {
        this.timetable = null;
        this.year = 1;
    }

    /** Shows the given year group of the given timetable (null clears the grid). */
    public void setTimetable(Timetable timetable, int year) {
        this.timetable = timetable;
        this.year = year;
        fireTableDataChanged();
    }

    public int getYear() {
        return year;
    }

    @Override
    public int getRowCount() {
        return TimeSlot.WORK_END - TimeSlot.WORK_START;      // 8 one-hour slots
    }

    @Override
    public int getColumnCount() {
        return Day.values().length + 1;                      // Time + Monday ... Friday
    }

    @Override
    public String getColumnName(int column) {
        return column == 0 ? "Time" : Day.values()[column - 1].getFullName();
    }

    @Override
    public boolean isCellEditable(int row, int column) {
        return false;
    }

    /** Text of a cell: the hour range in column 0, otherwise "session id + room" or empty. */
    @Override
    public Object getValueAt(int row, int column) {
        int hour = TimeSlot.WORK_START + row;
        if (column == 0) {
            return String.format("%02d:00-%02d:00", hour, hour + 1);
        }
        Session s = getSessionAt(row, column);
        return s == null ? "" : s.getId() + " " + s.getAssignedRoom().getId();
    }

    /** The session shown in a cell, or null if the cell is empty or belongs to the Time column. */
    public Session getSessionAt(int row, int column) {
        if (timetable == null || column == 0) {
            return null;
        }
        return timetable.getSessionAt(year, Day.values()[column - 1], TimeSlot.WORK_START + row);
    }

    /**
     * True if two or more sessions of the year group cover this cell, i.e. a year-group conflict
     * (HC-03). The automatic scheduler never produces such a timetable, but the grid checks it
     * anyway so that a conflict would be visible (painted red) and never hidden.
     */
    public boolean isConflict(int row, int column) {
        if (timetable == null || column == 0) {
            return false;
        }
        TimeSlot cell = new TimeSlot(Day.values()[column - 1], TimeSlot.WORK_START + row, 1);
        int count = 0;
        for (Session s : timetable.getSessionsForYear(year)) {
            if (s.getAssignedSlot().overlaps(cell)) {
                count++;
            }
        }
        return count > 1;
    }
}
