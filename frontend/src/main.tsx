import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { App } from "./App";
import { DocumentLanguage } from "./lib/interfaceLanguage";
import "./index.css";

const root = createRoot(document.getElementById("root")!);
root.render(
  <React.StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <DocumentLanguage />
        <App />
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>,
);
