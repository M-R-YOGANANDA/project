import React from "react";
import { hod } from "../../api/hodApi";

export default function WindowActions({ rows, refresh, type = "internal" }) {
  async function open(id) {
    await hod.openInternal(id);
    refresh();
  }

  async function close(id) {
    await hod.closeInternal(id);
    refresh();
  }

  async function finalizeInternal(id) {
    if (!window.confirm("Finalize this IA? This cannot be undone.")) return;
    await hod.finalizeInternal(id);
    refresh();
  }

  async function closeAttendance(id) {
    await hod.closeAttendanceWindow(id);
    refresh();
  }

  async function finalizeAttendance(id) {
    if (!window.confirm("Finalize this attendance window? This cannot be undone.")) return;
    await hod.finalizeAttendanceWindow(id);
    refresh();
  }

  async function deleteQp(id) {
    if (!window.confirm("Delete this question paper?")) return;
    await hod.deleteQp(id);
    refresh();
  }

  if (type === "attendance") {
    return (
      <div className="action-list">
        {rows.map((row) => (
          <div key={row.id} className="action-row">
            <span>{row.course_code} {row.window_date}</span>
            <button onClick={() => closeAttendance(row.id)} disabled={!row.is_open || row.is_finalized}>Close</button>
            <button onClick={() => finalizeAttendance(row.id)} disabled={row.is_finalized}>Finalize</button>
          </div>
        ))}
      </div>
    );
  }

  if (type === "qp") {
    return (
      <div className="action-list">
        {rows.map((row) => (
          <div key={row.id} className="action-row">
            <span>{row.original_name}</span>
            <a className="button link-button" href={hod.qpDownloadUrl(row.id)} target="_blank" rel="noreferrer">Download</a>
            <button className="danger" onClick={() => deleteQp(row.id)}>Delete</button>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="action-list">
      {rows.map((row) => (
        <div key={row.id} className="action-row">
          <span>{row.name}</span>
          <button onClick={() => open(row.id)} disabled={row.is_finalized || row.is_window_open}>Open</button>
          <button onClick={() => close(row.id)} disabled={row.is_finalized || !row.is_window_open}>Close</button>
          <button onClick={() => finalizeInternal(row.id)} disabled={row.is_finalized}>Finalize</button>
        </div>
      ))}
    </div>
  );
}
