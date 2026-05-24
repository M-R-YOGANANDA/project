import React, { useEffect, useState } from "react";
import { staff } from "../../api/staffApi";
import { Button } from "../../components/Common.jsx";

export default function IAMarksEntry() {
  const [internals, setInternals] = useState([]);
  const [internalId, setInternalId] = useState("");
  const [students, setStudents] = useState([]);

  useEffect(() => {
    staff.openInternals().then((response) => setInternals(response.data.data));
  }, []);

  async function loadStudents(id) {
    setInternalId(id);
    const response = await staff.internalStudents(id);
    setStudents(response.data.data);
  }

  async function submit() {
    await staff.submitMarks(internalId, students.map((student) => ({ student_id: student.id, marks_obtained: student.marks_obtained || 0 })));
  }

  return (
    <div>
      <h2>Enter IA Marks</h2>
      <select value={internalId} onChange={(e) => loadStudents(e.target.value)}>
        <option value="">Select open internal</option>
        {internals.map((internal) => <option key={internal.id} value={internal.id}>{internal.name} ({internal.max_marks})</option>)}
      </select>
      <div className="entry-list">
        {students.map((student, index) => (
          <label key={student.id}>
            <span>{student.usn} {student.full_name}</span>
            <input type="number" value={student.marks_obtained ?? ""} onChange={(e) => setStudents(students.map((item, i) => i === index ? { ...item, marks_obtained: e.target.value } : item))} />
          </label>
        ))}
      </div>
      {students.length > 0 && <Button onClick={submit}>Save</Button>}
    </div>
  );
}
