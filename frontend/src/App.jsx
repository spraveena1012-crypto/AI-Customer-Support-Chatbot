
import { useState, useEffect, useRef } from "react";
import "./App.css";

const API = "http://127.0.0.1:5000";

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    fetch(`${API}/api/history`)
      .then(res => res.json())
      .then(data => setMessages(data.history || []))
      .catch(err => console.error(err));
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async (text = input) => {
    if (!text.trim() || loading) return;

    const userMessage = { role: "user", message: text.trim() };

    setMessages(prev => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch(`${API}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text.trim() })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Something went wrong.");
      }

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          message: data.answer,
          human_support: data.human_support,
          support_email: data.support_email,
          support_phone: data.support_phone
        }
      ]);
    } catch (error) {
      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          message: "Unable to connect to the server. Please try again."
        }
      ]);
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = async () => {
    try {
      await fetch(`${API}/api/clear`, { method: "POST" });
      setMessages([]);
    } catch (error) {
      console.error(error);
      alert("Unable to clear chat.");
    }
  };

  const suggestions = [
    "Tell me about TechNova Solutions",
    "What are your pricing plans?",
    "What is your refund policy?",
    "How long does delivery take?"
  ];

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-icon">✦</div>
          <div>
            <h2>TechNova Support</h2>
            <span>AI Customer Assistance</span>
          </div>
        </div>
        <button className="clear-btn" onClick={clearChat}>
          Clear Chat
        </button>
      </header>

      <main className="chat-container">
        <div className="welcome">
          <div className="welcome-icon">✦</div>
          <h1>How can we help you?</h1>
          <p>Ask us anything about TechNova Solutions.</p>
        </div>

        {messages.length === 0 && (
          <div className="suggestions">
            {suggestions.map((question, index) => (
              <button key={index}
                onClick={() => sendMessage(question)}>
                {question} →
              </button>
            ))}
          </div>
        )}

        <div className="messages">
          {messages.map((msg, index) => (
            <div className={`message-row ${msg.role}`} key={index}>
              <div className="avatar">
                {msg.role === "user" ? "U" : "✦"}
              </div>

              <div className="message-content">
                <span className="sender">
                  {msg.role === "user" ? "You" : "TechNova AI"}
                </span>
                <div className="bubble">
                  {msg.message}
                </div>

                {msg.human_support && (
                  <div className="support-info">
                    <strong>Human support required</strong>
                    <p>Email: {msg.support_email}</p>
                    <p>Phone: {msg.support_phone}</p>
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="typing">AI is typing...</div>
          )}
          <div ref={chatEndRef} />
        </div>

        <div className="input-area">
          <input
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => {
              if (e.key === "Enter") sendMessage();
            }}
            placeholder="Type your message here..."
            disabled={loading}
          />
          <button
            onClick={() => sendMessage()}
            disabled={loading || !input.trim()}>
            Send ↑
          </button>
        </div>

        <p className="footer-note">
          Powered by Gemini AI · TechNova Solutions
        </p>
      </main>
    </div>
  );
}

export default App;
