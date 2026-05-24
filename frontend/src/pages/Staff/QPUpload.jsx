import React, { useEffect, useState } from "react";
import { staff } from "../../api/staffApi";
import { Button, Table } from "../../components/Common.jsx";

export default function QPUpload() {
  const [internals, setInternals] = useState([]);
  const [papers, setPapers] = useState([]);
  const [internalId, setInternalId] = useState("");
  const [file, setFile] = useState(null);

  async function refresh() {
    const [open, qps] = await Promise.all([staff.openInternals(), staff.qps()]);
    setInternals(open.data.data);
    setPapers(qps.data.data);
  }

  useEffect(() => {
    refresh();
  }, []);

  async function submit(event) {
    event.preventDefault();
    const form = new FormData();
    form.append("internal_id", internalId);
    form.append("file", file);
    await staff.uploadQp(form);
    await refresh();
  }

  return (
    <div>
      <h2>Upload Question Paper</h2>
      <form className="inline-form" onSubmit={submit}>
        <select value={internalId} onChange={(e) => setInternalId(e.target.value)} required>
          <option value="">Select internal</option>
          {internals.map((internal) => <option key={internal.id} value={internal.id}>{internal.name}</option>)}
        </select>
        <input type="file" accept="application/pdf" onChange={(e) => setFile(e.target.files[0])} required />
        <Button>Upload</Button>
      </form>
      <div className="action-list">
        {papers.map((paper) => (
          <div className="action-row" key={paper.id}>
            <span>{paper.original_name}</span>
            <a className="button link-button" href={staff.qpDownloadUrl(paper.id)} target="_blank" rel="noreferrer">Download</a>
          </div>
        ))}
      </div>
      <Table rows={papers} />
    </div>
  );
}
