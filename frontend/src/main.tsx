import React from "react";
import ReactDOM from "react-dom/client";
import { ConfigProvider } from "antd";
import App from "./App";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.SrictMode>
    <ConfigProvider
    theme={{ 
      token: {
        colorPrimary: "#2563eb",
        borderRadius: 8,
      }
     }}
     >
      <App />
     </ConfigProvider>
  </React.SrictMode>
);