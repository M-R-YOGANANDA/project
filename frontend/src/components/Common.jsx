import React from "react";

export function Button({ children, ...props }) {
  return <button className="button" {...props}>{children}</button>;
}

export function Field({ label, ...props }) {
  return (
    <label className="field">
      <span>{label}</span>
      <input {...props} />
    </label>
  );
}

export function Table({ rows }) {
  if (!rows?.length) return <p className="muted">No records found.</p>;
  const keys = Object.keys(rows[0]).filter((key) => !String(key).includes("hash"));
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>{keys.map((key) => <th key={key}>{key.replaceAll("_", " ")}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={row.id || index}>{keys.map((key) => <td key={key}>{String(row[key] ?? "")}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
