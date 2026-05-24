import React, { createContext, useContext, useEffect, useState } from "react";
import { getCollegeSettings } from "../api/collegeApi";

const CollegeContext = createContext(null);

export function CollegeProvider({ children }) {
  const [settings, setSettings] = useState({ college_name: "College Attendance System" });

  useEffect(() => {
    getCollegeSettings().then((response) => setSettings(response.data.data)).catch(() => {});
  }, []);

  return <CollegeContext.Provider value={{ settings, setSettings }}>{children}</CollegeContext.Provider>;
}

export const useCollege = () => useContext(CollegeContext);
