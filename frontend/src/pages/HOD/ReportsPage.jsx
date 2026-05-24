import React, { useState } from "react";
import { hod } from "../../api/hodApi";
import { Button, Field, Table } from "../../components/Common.jsx";

export default function ReportsPage({ type }) {
  const [form, setForm] = useState(type === "shortage" ? { semester_id: "", course_id: "", threshold: 75 } : { internal_id: "", top_n: 10 });
  const [rows, setRows] = useState([]);

  async function submit(event) {
    event.preventDefault();
    const response = type === "shortage" ? await hod.shortage(form) : await hod.toppers(form);
    setRows(response.data.data);
  }

  return (
    <div>
      <h2>{type === "shortage" ? "Shortage Report" : "Topper Report"}</h2>
      <form className="inline-form" onSubmit={submit}>
        {Object.keys(form).map((key) => (
          <Field key={key} label={key.replaceAll("_", " ")} type="number" value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
        ))}
        <Button>View</Button>
        <a className="button link-button" href={type === "shortage" ? hod.shortagePdfUrl(form) : hod.toppersPdfUrl(form)} target="_blank" rel="noreferrer">PDF</a>
      </form>
      <Table rows={rows} />
    </div>
  );
}
