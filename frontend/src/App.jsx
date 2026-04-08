import { useState } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const uploadResume = async () => {
    if (!file) return alert("Upload a file first");

    setLoading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      await fetch("http://127.0.0.1:8000/upload", {
        method: "POST",
        body: formData,
      });

      alert("✅ Resume uploaded!");
    } catch (error) {
      alert("❌ Upload failed");
    }

    setLoading(false);
  };

  const askQuestion = async () => {
    if (!query) return;

    const newMessages = [...messages, { type: "user", text: query }];
    setMessages(newMessages);

    setLoading(true);

    try {
      const res = await fetch(`http://127.0.0.1:8000/ask?query=${query}`, {
        method: "POST",
      });

      const data = await res.json();

      setMessages([
        ...newMessages,
        { type: "bot", text: data.answer || "No response" },
      ]);
    } catch (error) {
      setMessages([
        ...newMessages,
        { type: "bot", text: "Error getting response" },
      ]);
    }

    setLoading(false);
    setQuery("");
  };

  return (
    <div className="app">
      <h1>Resume AI Assistant</h1>

      <div className="upload">
        <input type="file" onChange={(e) => setFile(e.target.files[0])} />
        <button
          className="upload-btn"
          onClick={uploadResume}
          disabled={loading}
        >
          {loading ? "Uploading..." : "Upload Resume"}
        </button>
      </div>

      <div className="chat">
        {messages.map((msg, i) => (
          <div key={i} className={msg.type}>
            {msg.text}
          </div>
        ))}

        {/* 👇 ADD THIS PART */}
        {loading && (
          <div className="bot thinking">
            <span className="spinner"></span> Thinking...
          </div>
        )}
      </div>

      <div className="input-box">
        <input
          type="text"
          placeholder="Ask something..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button
          onClick={() => {
            console.log("BUTTON CLICKED"); // 👈 ADD THIS
            askQuestion();
          }}
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default App;
