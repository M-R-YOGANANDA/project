import React, { useState } from "react";
import { hod } from "../../api/hodApi";
import { Button } from "../../components/Common.jsx";

export default function StudentTools({ refresh }) {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);

  async function upload(event) {
    event.preventDefault();
    const form = new FormData();
    form.append("file", file);
    const response = await hod.bulkUploadStudents(form);
    setResult(response.data.data);
    refresh();
  }

  return (
    <div className="tool-strip">
      <a className="button link-button" href={hod.studentTemplateUrl()} target="_blank" rel="noreferrer">Template</a>
      <form onSubmit={upload}>
        <input type="file" accept=".xlsx" onChange={(event) => setFile(event.target.files[0])} required />
        <Button>Bulk Upload</Button>
      </form>
      {result && <span>Created {result.created}, updated {result.updated}, skipped {result.skipped.length}</span>}
    </div>
  );
}
