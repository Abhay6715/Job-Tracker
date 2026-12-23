import { useState } from "react";
import Login from "./Login.jsx";
import Tracker from "./Tracker.jsx";

export default function App() {
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));
  return loggedIn ? <Tracker /> : <Login onLogin={() => setLoggedIn(true)} />;
}
