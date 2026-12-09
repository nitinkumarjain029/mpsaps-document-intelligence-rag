
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/ai/ask/stream";

const starterPrompts = [
  {
    icon: "⌘",
    title: "Explain a concept",
    text: "Explain FastAPI in simple Hindi with 3 examples",
  },
  {
    icon: "⌁",
    title: "Write some code",
    text: "Write a Python function to reverse a string",
  },
  {
    icon: "✳",
    title: "Learn something new",
    text: "Explain RAG in GenAI in simple language",
  },
  {
    icon: "↗",
    title: "Improve my skills",
    text: "Give me a roadmap to become a GenAI developer",
  },
];

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem("genai-theme") || "dark";
    } catch {
      return "dark";
    }
  });

  const readerRef = useRef(null);
  const bottomRef = useRef(null);
  const textareaRef = useRef(null);

  // Prevent duplicate requests before React updates loading state.
  const requestInProgressRef = useRef(false);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;

    try {
      localStorage.setItem("genai-theme", theme);
    } catch {
      // Theme still works if browser storage is unavailable.
    }
  }, [theme]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function handleAsk(e) {
    e?.preventDefault();

    // Synchronous guard against duplicate submissions.
    if (requestInProgressRef.current) return;

    const prompt = question.trim();

    if (!prompt) return;

    requestInProgressRef.current = true;

    setQuestion("");
    setError("");
    setLoading(true);

    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: prompt,
    };

    const assistantMessage = {
      id: crypto.randomUUID(),
      role: "assistant",
      content: "",
    };

    setMessages((previous) => [
      ...previous,
      userMessage,
      assistantMessage,
    ]);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: prompt,
        }),
      });

      if (!response.ok) {
        throw new Error(
          response.status === 503
            ? "AI service is unavailable. Check Ollama and try again."
            : `Request failed with status ${response.status}.`
        );
      }

      if (!response.body) {
        throw new Error("Streaming is not supported by this response.");
      }

      const reader = response.body.getReader();
      readerRef.current = reader;

      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();

        if (done) break;

        const chunk = decoder.decode(value, { stream: true });

        if (chunk) {
          setMessages((previous) =>
            previous.map((message) =>
              message.id === assistantMessage.id
                ? {
                    ...message,
                    content: message.content + chunk,
                  }
                : message
            )
          );
        }
      }

      const remaining = decoder.decode();

      if (remaining) {
        setMessages((previous) =>
          previous.map((message) =>
            message.id === assistantMessage.id
              ? {
                  ...message,
                  content: message.content + remaining,
                }
              : message
          )
        );
      }
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      readerRef.current = null;
      requestInProgressRef.current = false;
      setLoading(false);
      textareaRef.current?.focus();
    }
  }

  function startNewChat() {
    if (requestInProgressRef.current) return;

    setMessages([]);
    setQuestion("");
    setError("");
  }

  async function copyAnswer(content) {
    try {
      await navigator.clipboard.writeText(content);
    } catch {
      setError("Unable to copy. Please copy the answer manually.");
    }
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleAsk();
    }
  }

  const hasConversation = messages.length > 0;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a
          className="brand"
          href="#"
          onClick={(e) => e.preventDefault()}
        >
          <span className="brand-icon">✳</span>
          <span>
            GenAI<span className="brand-light"> Studio</span>
          </span>
        </a>

        <button
          className="new-chat-button"
          onClick={startNewChat}
          disabled={loading}
        >
          <span className="plus-icon">＋</span>
          <span>New chat</span>
          <span className="shortcut">↵</span>
        </button>

        <div className="sidebar-section">
          <span className="sidebar-label">WORKSPACE</span>

          <div className="sidebar-item active">
            <span>◈</span>
            <span>AI Assistant</span>
            <span className="active-dot" />
          </div>

          <div className="sidebar-item muted">
            <span>⌘</span>
            <span>Local model</span>
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="model-card">
            <span className="status-dot" />
            <div>
              <div className="model-name">Llama 3.2 · 1B</div>
              <div className="model-caption">Running locally</div>
            </div>
          </div>

          <div className="sidebar-footer">
            <span className="avatar">AI</span>
            <div className="profile-text">
              <div className="profile-name">Personal workspace</div>
              <div className="profile-caption">Private AI assistant</div>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-panel">
        <header className="topbar">
          <div className="mobile-brand">
            <span className="brand-icon">✳</span>
            GenAI Studio
          </div>

          <div className="topbar-context">
            <span className="breadcrumb">Workspace</span>
            <span className="breadcrumb-separator">/</span>
            <span className="breadcrumb-current">AI Assistant</span>
          </div>

          <div className="topbar-actions">
            <span className="connection-status">
              <span className="status-dot" />
              Local AI
            </span>

            <button
              className="theme-toggle"
              onClick={() =>
                setTheme((current) =>
                  current === "dark" ? "light" : "dark"
                )
              }
              aria-label={`Switch to ${
                theme === "dark" ? "light" : "dark"
              } mode`}
              title="Change appearance"
            >
              <span>{theme === "dark" ? "☀" : "☾"}</span>
              <span className="theme-label">
                {theme === "dark" ? "Light mode" : "Dark mode"}
              </span>
            </button>
          </div>
        </header>

        <section className="chat-area">
          {!hasConversation ? (
            <div className="welcome">
              <div className="welcome-symbol">✳</div>
              <div className="eyebrow">YOUR PERSONAL AI WORKSPACE</div>

              <h1>
                What can I help you <span>build?</span>
              </h1>

              <p className="welcome-description">
                Ask questions, explore ideas, or write code.
                <br className="desktop-break" />
                Your AI runs locally on your machine.
              </p>

              <div className="prompt-grid">
                {starterPrompts.map((prompt) => (
                  <button
                    className="prompt-card"
                    key={prompt.title}
                    onClick={() => {
                      setQuestion(prompt.text);
                      textareaRef.current?.focus();
                    }}
                  >
                    <span className="prompt-icon">{prompt.icon}</span>

                    <span className="prompt-content">
                      <span className="prompt-title">
                        {prompt.title}
                      </span>
                      <span className="prompt-description">
                        {prompt.text}
                      </span>
                    </span>

                    <span className="prompt-arrow">↗</span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="conversation">
              {messages.map((message) => (
                <div
                  className={
                    message.role === "user"
                      ? "message user-message"
                      : "message assistant-message"
                  }
                  key={message.id}
                >
                  <span
                    className={
                      message.role === "user"
                        ? "message-avatar user-avatar"
                        : "message-avatar assistant-avatar"
                    }
                  >
                    {message.role === "user" ? "Y" : "✳"}
                  </span>

                  <div className="message-body">
                    <div className="message-author">
                      {message.role === "user"
                        ? "You"
                        : "GenAI Assistant"}
                    </div>

                    {message.role === "assistant" ? (
                      <>
                        <div className="markdown-content">
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.content}
                          </ReactMarkdown>

                          {loading &&
                            message.id ===
                              messages[messages.length - 1]?.id && (
                              <span className="typing-cursor" />
                            )}
                        </div>

                        {message.content && !loading && (
                          <button
                            className="copy-button"
                            onClick={() => copyAnswer(message.content)}
                          >
                            ▢ Copy response
                          </button>
                        )}
                      </>
                    ) : (
                      <div className="message-text">
                        {message.content}
                      </div>
                    )}

                    {message.role === "assistant" &&
                      loading &&
                      !message.content &&
                      message.id ===
                        messages[messages.length - 1]?.id && (
                        <div className="thinking-indicator">
                          <span />
                          <span />
                          <span />
                          <small>Thinking...</small>
                        </div>
                      )}
                  </div>
                </div>
              ))}

              <div ref={bottomRef} />
            </div>
          )}

          {error && (
            <div className="error-banner" role="alert">
              <span>⚠</span>
              <span>{error}</span>
              <button
                onClick={() => setError("")}
                aria-label="Dismiss error"
              >
                ×
              </button>
            </div>
          )}
        </section>

        <footer className="composer-area">
          <form className="composer" onSubmit={handleAsk}>
            <textarea
              ref={textareaRef}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Message your AI assistant..."
              rows={1}
              maxLength={4000}
              disabled={loading}
              aria-label="Your message"
            />

            <div className="composer-bottom">
              <div className="composer-hint">
                <span className="hint-dot" />
                <span>Powered by local Ollama</span>
              </div>

              <div className="composer-actions">
                <span className="keyboard-hint">↵ Send</span>

                <button
                  className="send-button"
                  type="submit"
                  disabled={loading || !question.trim()}
                  aria-label="Send message"
                >
                  ↑
                </button>
              </div>
            </div>
          </form>

          <p className="disclaimer">
            AI can make mistakes. Review important information.
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;
