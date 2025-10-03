import { useState } from "react";

function App() {
  const [messages, setMessages] = useState([{ sender: "bot", text: " Hi, I’m CryptoBuddy – your AI-powered financial sidekick!" }]);
  const [input, setInput] = useState("");

  const sendMessage = async () => {
    if (!input.trim()) return;
    setMessages([...messages, { sender: "user", text: input }]);
    try {
      const res = await fetch(`/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input })
      });
      if (!res.ok) {
        throw new Error(`API error ${res.status}`);
      }
      const json = await res.json();
      setMessages(prev => [...prev, { sender: "bot", text: json.response }]);
      setInput("");
    } catch (err) {
      setMessages(prev => [...prev, { sender: "bot", text: `Request failed: ${err.message}` }]);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 to-green-50">
      <header className="p-4 bg-blue-900 text-white font-bold text-lg flex items-center">
        CryptoBuddy
      </header>
      <main className="flex-1 overflow-y-auto p-4 space-y-2">
        {messages.map((msg, i) => (
          <div key={i} className={`p-3 rounded-2xl max-w-lg ${msg.sender === "bot" ? "bg-green-100 text-gray-800 self-start" : "bg-blue-500 text-white self-end ml-auto"}`}>
            {msg.text}
          </div>
        ))}
      </main>
      <footer className="p-4 flex gap-2 border-t">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && sendMessage()}
          className="flex-1 p-2 rounded-lg border"
          placeholder="Ask me about crypto..."
        />
        <button onClick={sendMessage} className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition">
          Send
        </button>
      </footer>
    </div>
  );
}

export default App;
