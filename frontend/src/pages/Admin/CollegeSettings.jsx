import React, { useEffect, useState } from "react";
import { getCollegeSettings, updateCollegeSettings } from "../../api/collegeApi";
import { Button, Field } from "../../components/Common.jsx";
import { useCollege } from "../../context/CollegeContext.jsx";

export default function CollegeSettings() {
  const [form, setForm] = useState({ college_name: "", address: "", phone: "", email: "" });
  const { setSettings } = useCollege();

  useEffect(() => {
    getCollegeSettings().then((response) => setForm(response.data.data));
  }, []);

  async function submit(event) {
    event.preventDefault();
    const response = await updateCollegeSettings(form);
    setSettings(response.data.data);
  }

  return (
    <form onSubmit={submit}>
      <h2>College Settings</h2>
      <div className="inline-form">
        {["college_name", "address", "phone", "email"].map((name) => (
          <Field key={name} label={name.replaceAll("_", " ")} value={form[name] || ""} onChange={(e) => setForm({ ...form, [name]: e.target.value })} />
        ))}
        <Button>Save</Button>
      </div>
    </form>
  );
}
