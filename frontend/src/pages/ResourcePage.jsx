import React, { useEffect, useMemo, useState } from "react";
import { Button, Field, Table } from "../components/Common.jsx";

export default function ResourcePage({ title, load, create, update, remove, fields = [], actions }) {
  const initial = useMemo(() => Object.fromEntries(fields.map((field) => [field.name, field.default || ""])), [fields]);
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState(initial);
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState("");

  async function refresh() {
    const response = await load();
    setRows(response.data.data || []);
  }

  useEffect(() => {
    refresh().catch(() => setError("Could not load records"));
  }, []);

  async function submit(event) {
    event.preventDefault();
    if (!create) return;
    setError("");
    try {
      if (editingId && update) {
        await update(editingId, form);
      } else {
        await create(form);
      }
      setForm(initial);
      setEditingId(null);
      await refresh();
    } catch (err) {
      setError(err.response?.data?.message || "Save failed");
    }
  }

  function edit(row) {
    setEditingId(row.id);
    setForm(Object.fromEntries(fields.map((field) => [field.name, row[field.name] ?? field.default ?? ""])));
  }

  async function deleteRow(row) {
    if (!remove || !window.confirm(`Delete ${title} record #${row.id}?`)) return;
    await remove(row.id);
    await refresh();
  }

  return (
    <div>
      <h2>{title}</h2>
      {error && <div className="error">{error}</div>}
      {create && (
        <form className="inline-form" onSubmit={submit}>
          {fields.map((field) => (
            <Field key={field.name} label={field.label} type={field.type || "text"} value={form[field.name] ?? ""} onChange={(e) => setForm({ ...form, [field.name]: e.target.value })} />
          ))}
          <Button>{editingId ? "Update" : "Save"}</Button>
          {editingId && <button type="button" onClick={() => { setEditingId(null); setForm(initial); }}>Cancel</button>}
        </form>
      )}
      {actions?.(rows, refresh)}
      {(update || remove) && rows.length > 0 && (
        <div className="action-list">
          {rows.map((row) => (
            <div className="action-row" key={row.id}>
              <span>#{row.id} {row.name || row.full_name || row.course_name || row.batch_name || row.usn || row.original_name}</span>
              {update && <button type="button" onClick={() => edit(row)}>Edit</button>}
              {remove && <button type="button" className="danger" onClick={() => deleteRow(row)}>Delete</button>}
            </div>
          ))}
        </div>
      )}
      <Table rows={rows} />
    </div>
  );
}
