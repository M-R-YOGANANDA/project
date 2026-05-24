import React, { useEffect, useState } from "react";
import { staff } from "../../api/staffApi";
import { Button, Table } from "../../components/Common.jsx";

export default function AttendanceEntry() {
  const [windows, setWindows] = useState([]);
  const [windowId, setWindowId] = useState("");
  const [students, setStudents] = useState([]);

  useEffect(() => {
    staff.openWindows().then((response) => setWindows(response.data.data));
  }, []);

  async function loadStudents(id) {
    setWindowId(id);
    const response = await staff.attendanceStudents(id);
    setStudents(response.data.data);
  }

  async function submit() {
    await staff.submitAttendance(windowId, students.map((student) => ({ student_id: student.id, status: student.status || "A" })));
  }

  return (
    <div>
      <h2>Enter Attendance</h2>
      <select value={windowId} onChange={(e) => loadStudents(e.target.value)}>
        <option value="">Select open window</option>
        {windows.map((window) => <option key={window.id} value={window.id}>{window.course_code} - {window.window_date}</option>)}
      </select>
      {students.length > 0 && (
        <>
          <div className="entry-list">
            {students.map((student, index) => (
              <label key={student.id}>
                <span>{student.usn} {student.full_name}</span>
                <select value={student.status || "A"} onChange={(e) => setStudents(students.map((item, i) => i === index ? { ...item, status: e.target.value } : item))}>
                  {["P", "A", "OD", "ML"].map((status) => <option key={status}>{status}</option>)}
                </select>
              </label>
            ))}
          </div>
          <Button onClick={submit}>Save</Button>
        </>
      )}
      <Table rows={windows} />
    </div>
  );
}
