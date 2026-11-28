
import { useEffect, useRef, useState } from "react";
import MarkdownRenderer from "./components/MarkdownRenderer";

const API_URL = "http://127.0.0.1:8000";
const STORAGE_KEY = "siva-assistant-chats";

function App() {

function SivaAvatar({ size = "md", state = "idle", className = "" }) {
  const sizes = {
    sm: "h-9 w-9",
    md: "h-12 w-12",
    lg: "h-24 w-24",
  };

  const isThinking = state === "thinking";
  const isListening = state === "listening";
  const isSpeaking = state === "speaking";

  return (
    <div
      className={`${sizes[size] || sizes.md} ${className}
        relative flex shrink-0 items-center justify-center
        rounded-2xl border border-cyan-300/30
        bg-gradient-to-br from-[#263b78] via-[#5144b8] to-[#171d43]
        shadow-lg shadow-violet-500/20 transition-all duration-300
        ${isThinking ? "animate-pulse shadow-blue-500/50" : ""}
        ${isListening ? "ring-2 ring-cyan-400 ring-offset-2 ring-offset-[#0b1020]" : ""}
        ${isSpeaking ? "shadow-cyan-400/60" : ""}`}
      aria-label={`Siva avatar ${state}`}
    >
      {isListening && (
        <span className="absolute -inset-1 rounded-2xl border border-cyan-400 animate-ping opacity-40" />
      )}

      <svg viewBox="0 0 100 100" className="relative z-10 h-full w-full">
        <ellipse cx="50" cy="91" rx="24" ry="5" fill="#070d28" />
        <path d="M50 8 L50 19" stroke="#a5f3fc" strokeWidth="3" strokeLinecap="round" />
        <circle cx="50" cy="7" r="5" fill="#67e8f9" className={isListening ? "animate-pulse" : ""} />
        <path
          d="M19 42 Q19 20 50 20 Q81 20 81 42 L81 61 Q81 80 50 80 Q19 80 19 61 Z"
          fill="#e2e8f0" stroke="#93c5fd" strokeWidth="2"
        />
        <rect x="13" y="43" width="9" height="19" rx="4" fill="#67e8f9" />
        <rect x="78" y="43" width="9" height="19" rx="4" fill="#67e8f9" />
        <rect x="25" y="32" width="50" height="38" rx="15" fill="#101b3b" stroke="#647de8" strokeWidth="2" />
        <ellipse cx="39" cy="49" rx="5" ry={isThinking ? "4" : "7"} fill="#67e8f9" className={isListening ? "animate-pulse" : ""} />
        <ellipse cx="61" cy="49" rx="5" ry={isThinking ? "4" : "7"} fill="#67e8f9" className={isListening ? "animate-pulse" : ""} />
        {isSpeaking ? (
          <ellipse cx="50" cy="60" rx="5" ry="6" fill="#67e8f9" className="animate-pulse" />
        ) : (
          <path d="M43 59 Q50 65 57 59" fill="none" stroke="#a5f3fc" strokeWidth="2.5" strokeLinecap="round" />
        )}
        <path d="M37 80 L34 91 M63 80 L66 91" stroke="#cbd5e1" strokeWidth="6" strokeLinecap="round" />
      </svg>

      {isSpeaking && (
        <span className="absolute -inset-1 rounded-2xl border border-cyan-400/70 animate-pulse" />
      )}
    </div>
  );
}

  // Load saved conversations
  const [chatState, setChatState] = useState(() => {
    try {
      const saved = JSON.parse(
        localStorage.getItem(STORAGE_KEY) || "[]"
      );

      return {
        chats: saved,
        activeChatId: saved[0]?.id || `session-${Date.now()}`,
      };
    } catch {
      return {
        chats: [],
        activeChatId: `session-${Date.now()}`,
      };
    }
  });

  const { chats, activeChatId } = chatState;

  const activeChat = chats.find(
    (chat) => chat.id === activeChatId
  );

  const messages = activeChat?.messages || [];

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [dark, setDark] = useState(true);

  // Document upload states
const fileInputRef = useRef(null);
const [uploading, setUploading] = useState(false);

  // Speech-to-text states
  const [recording, setRecording] = useState(false);
  const [sttLoading, setSttLoading] = useState(false);
  const [recordingLanguage, setRecordingLanguage] = useState("en");
  const [recordingTime, setRecordingTime] = useState(0);

  const mediaRecorderRef = useRef(null);
  const microphoneStreamRef = useRef(null);
  const recordingChunksRef = useRef([]);
  const recordingTimerRef = useRef(null);

  // TTS states
  const [selectedLanguage, setSelectedLanguage] = useState("en");
  const [speakingKey, setSpeakingKey] = useState(null);
  const [ttsLoadingKey, setTtsLoadingKey] = useState(null);

  const audioRef = useRef(null);
  const audioUrlRef = useRef(null);

  // Automatically save conversations
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(chats));
  }, [chats]);

  // Clean up audio when component unmounts
  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
        audioUrlRef.current = null;
      }
    };
  }, []);

  // Stop currently playing audio
  const stopSpeech = () => {
  if (audioRef.current) {
    audioRef.current.pause();
    audioRef.current.currentTime = 0;
    audioRef.current = null;
  }

  if (audioUrlRef.current) {
    URL.revokeObjectURL(audioUrlRef.current);
    audioUrlRef.current = null;
  }

  setSpeakingKey(null);
  setTtsLoadingKey(null);
};

// Stop microphone recording and release resources

const stopRecording = () => {
  if (recordingTimerRef.current) {
    clearInterval(recordingTimerRef.current);
    recordingTimerRef.current = null;
  }

  // Stop recorder first. Its onstop handler will release the microphone.
  if (
    mediaRecorderRef.current &&
    mediaRecorderRef.current.state !== "inactive"
  ) {
    mediaRecorderRef.current.stop();
  } else if (microphoneStreamRef.current) {
    microphoneStreamRef.current.getTracks().forEach((track) => track.stop());
    microphoneStreamRef.current = null;
  }

  setRecording(false);
  setRecordingTime(0);
};


// Send recorded audio to Sarvam AI STT
const transcribeAudio = async (audioBlob) => {
  setSttLoading(true);
  setError("");

  try {
    const extension = audioBlob.type.includes("ogg")
      ? "ogg"
      : audioBlob.type.includes("mp4")
        ? "mp4"
        : audioBlob.type.includes("wav")
          ? "wav"
          : "webm";

    const formData = new FormData();

    formData.append("audio", audioBlob, `siva_recording.${extension}`);
    formData.append("language", recordingLanguage);

    const response = await fetch(`${API_URL}/stt`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "Speech recognition failed.");
    }

    const data = await response.json();

    if (!data.transcript?.trim()) {
      throw new Error("No speech detected. Please try again.");
    }

    setInput((previous) =>
      previous.trim()
        ? `${previous.trim()} ${data.transcript}`
        : data.transcript
    );
  } catch (err) {
    console.error("STT Error:", err);
    setError(err.message || "Unable to recognize speech.");
  } finally {
    setSttLoading(false);
  }
};


const startRecording = async () => {
  try {
    setError("");

    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("Microphone access requires localhost or HTTPS.");
    }

    if (!window.MediaRecorder) {
      throw new Error("Your browser does not support audio recording.");
    }

    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      },
    });

    microphoneStreamRef.current = stream;
    recordingChunksRef.current = [];

    // Check microphone input
    const track = stream.getAudioTracks()[0];

    console.log("Microphone track:", track.label);
    console.log("Microphone settings:", track.getSettings());

    const mimeType = MediaRecorder.isTypeSupported(
      "audio/webm;codecs=opus"
    )
      ? "audio/webm;codecs=opus"
      : "audio/webm";

    const recorder = new MediaRecorder(stream, { mimeType });

    mediaRecorderRef.current = recorder;

    console.log("Recorder MIME type:", recorder.mimeType);

    recorder.ondataavailable = (event) => {
      console.log("Audio chunk received:", event.data.size, "bytes");

      if (event.data.size > 0) {
        recordingChunksRef.current.push(event.data);
      }
    };

    recorder.onerror = (event) => {
      console.error("MediaRecorder error:", event.error);
      setError("Microphone recording failed.");
    };

    recorder.onstop = async () => {
      const audioBlob = new Blob(recordingChunksRef.current, {
        type: recorder.mimeType,
      });

      console.log("Final audio size:", audioBlob.size, "bytes");
      console.log("Final audio type:", audioBlob.type);

      recordingChunksRef.current = [];

      stream.getTracks().forEach((track) => track.stop());

      if (microphoneStreamRef.current === stream) {
        microphoneStreamRef.current = null;
      }

      if (audioBlob.size > 0) {
        await transcribeAudio(audioBlob);
      } else {
        setError("No audio was captured. Check your microphone.");
      }
    };

    // Emit audio chunks every second
    recorder.start(1000);

    setRecording(true);
    setRecordingTime(0);

    recordingTimerRef.current = setInterval(() => {
      setRecordingTime((previous) => previous + 1);
    }, 1000);

  } catch (err) {
    console.error("Microphone Error:", err);
    setError(err.message || "Unable to access microphone.");
    setRecording(false);

    if (microphoneStreamRef.current) {
      microphoneStreamRef.current.getTracks().forEach((track) => track.stop());
      microphoneStreamRef.current = null;
    }
  }
};

  // Generate and play speech using Sarvam AI
  const speakMessage = async (text, messageKey) => {
    // Stop audio if the same message is already playing
    if (speakingKey === messageKey || ttsLoadingKey === messageKey) {
      stopSpeech();
      return;
    }

    // Stop any previously playing audio
    stopSpeech();

    setError("");
    setTtsLoadingKey(messageKey);

    try {
      const response = await fetch(`${API_URL}/tts`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text,
          language: selectedLanguage,
          pace: 1.0,
        }),
      });

      if (!response.ok) {
        throw new Error(`Speech API error: ${response.status}`);
      }

      const audioBlob = await response.blob();
      const audioUrl = URL.createObjectURL(audioBlob);

      audioUrlRef.current = audioUrl;

      const audio = new Audio(audioUrl);
      audioRef.current = audio;

      audio.onended = () => {
        if (audioRef.current === audio) {
          audioRef.current = null;
          setSpeakingKey(null);

          if (audioUrlRef.current === audioUrl) {
            URL.revokeObjectURL(audioUrl);
            audioUrlRef.current = null;
          }
        }
      };

      audio.onerror = () => {
        if (audioRef.current === audio) {
          audioRef.current = null;
          setSpeakingKey(null);
          setError("Unable to play the generated audio.");
        }

        if (audioUrlRef.current === audioUrl) {
          URL.revokeObjectURL(audioUrl);
          audioUrlRef.current = null;
        }
      };

      setTtsLoadingKey(null);
      setSpeakingKey(messageKey);

      await audio.play();
    } catch (err) {
      console.error("TTS Error:", err);

      setTtsLoadingKey(null);
      setSpeakingKey(null);

      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
        audioUrlRef.current = null;
      }

      setError(
        "Speech generation failed. Please check your backend and Sarvam API."
      );
    }
  };

  // Create a new conversation
  const startNewChat = () => {
    stopSpeech();

    const id = `session-${Date.now()}-${Math.random()
      .toString(36)
      .slice(2, 7)}`;

    const newChat = {
      id,
      title: "New Chat",
      messages: [],
      updatedAt: Date.now(),
    };

    setChatState((previous) => ({
      chats: [newChat, ...previous.chats],
      activeChatId: id,
    }));

    setInput("");
    setError("");
  };

// Upload document to the current chat
const uploadDocument = async (event) => {
  const file = event.target.files?.[0];

  if (!file || uploading) return;

  const allowedExtensions = [
    ".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"
  ];

  const extension = file.name
    .substring(file.name.lastIndexOf("."))
    .toLowerCase();

  if (!allowedExtensions.includes(extension)) {
    setError("Unsupported file format.");
    event.target.value = "";
    return;
  }

  if (file.size > 20 * 1024 * 1024) {
    setError("File must be smaller than 20 MB.");
    event.target.value = "";
    return;
  }

  setUploading(true);
  setError("");

  try {
    const formData = new FormData();
    formData.append("chat_id", activeChatId);
    formData.append("file", file);

    const response = await fetch(`${API_URL}/upload-document`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Document upload failed.");
    }

    setChatState((previous) => ({
      ...previous,
      chats: previous.chats.map((chat) =>
        chat.id === activeChatId
          ? {
              ...chat,
              documents: [
                ...(chat.documents || []),
                {
                  document_id: data.document_id,
                  filename: data.filename,
                  pages_processed: data.pages_processed,
                  chunks_stored: data.chunks_stored,
                },
              ],
            }
          : chat
      ),
    }));

    console.log("Document uploaded:", data);
  } catch (err) {
    console.error("Document upload error:", err);
    setError(err.message || "Unable to upload document.");
  } finally {
    setUploading(false);
    event.target.value = "";
  }
};


  // Switch between conversations
  const openChat = (id) => {
    stopSpeech();

    setChatState((previous) => ({
      ...previous,
      activeChatId: id,
    }));

    setInput("");
    setError("");
  };

  // Delete a conversation
  const deleteChat = (id) => {
    stopSpeech();

    setChatState((previous) => {
      const remaining = previous.chats.filter(
        (chat) => chat.id !== id
      );

      return {
        chats: remaining,
        activeChatId:
          previous.activeChatId === id
            ? remaining[0]?.id || `session-${Date.now()}`
            : previous.activeChatId,
      };
    });
  };

  // Send message to FastAPI
  const sendMessage = async (event) => {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading) return;

    const currentId = activeChatId;

    stopSpeech();
    setInput("");
    setError("");
    setLoading(true);

    // Save user message immediately
    setChatState((previous) => {
      const existing = previous.chats.find(
        (chat) => chat.id === currentId
      );

      const chat = existing || {
        id: currentId,
        title: "New Chat",
        messages: [],
        updatedAt: Date.now(),
      };

      const updatedChat = {
        ...chat,
        title:
          chat.messages.length === 0
            ? message.slice(0, 35)
            : chat.title,
        messages: [
          ...chat.messages,
          { role: "user", content: message },
        ],
        updatedAt: Date.now(),
      };

      return {
        chats: [
          updatedChat,
          ...previous.chats.filter(
            (item) => item.id !== currentId
          ),
        ],
        activeChatId: currentId,
      };
    });

    try {
      const hasDocuments = activeChat?.documents?.length > 0;

const response = await fetch(
  `${API_URL}${hasDocuments ? "/document-chat" : "/chat"}`,
  {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message,
          session_id: currentId,
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      // Save assistant response
      setChatState((previous) => ({
        ...previous,
        chats: previous.chats.map((chat) =>
          chat.id === currentId
            ? {
                ...chat,
                messages: [
                  ...chat.messages,
                  {
  role: "assistant",
  content: data.response,
  sources: data.sources || [],
},
                ],
                updatedAt: Date.now(),
              }
            : chat
        ),
      }));
    } catch (err) {
      setError(
        "Unable to connect. Please check your backend server."
      );
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const suggestions = [
    { icon: "✦", title: "Explore an idea", prompt: "Explain Agentic AI with practical examples." },
    { icon: "⌘", title: "Build something", prompt: "Help me plan and build a useful AI project." },
    { icon: "◈", title: "Study smarter", prompt: "Help me prepare a focused study plan for GATE 2027." },
    { icon: "⌁", title: "Quick calculation", prompt: "Calculate 250 multiplied by 45." },
  ];

  const [sidebarOpen, setSidebarOpen] = useState(false);
  const hasMessages = messages.length > 0;
  const currentMode = recording ? "Listening" : speakingKey ? "Speaking" : loading ? "Thinking" : "Ready";
  const themeClass = dark ? "siva-dark" : "siva-light";

  return (
    <div className={`siva-app ${themeClass}`}>
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />

      {sidebarOpen && <button className="sidebar-backdrop" aria-label="Close navigation" onClick={() => setSidebarOpen(false)} />}
      <aside className={`siva-sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand-row">
          <SivaAvatar size="sm" />
          <div className="brand-copy"><span className="brand-name">SIVA<span>AI</span></span><span className="brand-caption">PERSONAL INTELLIGENCE</span></div>
          <button className="icon-button sidebar-close" onClick={() => setSidebarOpen(false)} aria-label="Close sidebar">×</button>
        </div>

        <button className="new-chat-button" onClick={() => { startNewChat(); setSidebarOpen(false); }}>
          <span className="plus-mark">＋</span><span>New conversation</span><kbd>⌘ K</kbd>
        </button>

        <div className="sidebar-section-label"><span>YOUR WORKSPACE</span><span className="sidebar-count">{chats.filter((chat) => chat.messages.length > 0).length}</span></div>
        <div className="chat-history-list">
          {chats.filter((chat) => chat.messages.length > 0).map((chat) => (
            <div key={chat.id} className={`history-item ${activeChatId === chat.id ? "history-active" : ""}`}>
              <button className="history-open" onClick={() => { openChat(chat.id); setSidebarOpen(false); }} title={chat.title}>
                <span className="history-icon">◷</span><span className="history-title">{chat.title}</span>
              </button>
              <button className="history-delete" onClick={() => deleteChat(chat.id)} aria-label="Delete conversation" title="Delete">×</button>
            </div>
          ))}
          {chats.every((chat) => chat.messages.length === 0) && <div className="history-empty">Your conversations will appear here.</div>}
        </div>

        <div className="sidebar-bottom">
          <div className="system-card">
            <div className="system-card-top"><span className="status-pulse" /> <span>LOCAL SYSTEMS</span><span className="system-online">ONLINE</span></div>
            <div className="system-line"><span>Ollama · Qwen</span><span className="tiny-check">✓</span></div>
            <div className="system-line"><span>Qdrant memory</span><span className="tiny-check">✓</span></div>
            <div className="system-line"><span>Sarvam voice</span><span className="tiny-check">✓</span></div>
          </div>
          <div className="sidebar-footer"><span>◈</span> Powered by MCP <span className="footer-dot">·</span> Private & local</div>
        </div>
      </aside>

      <main className="siva-main">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-button menu-button" onClick={() => setSidebarOpen(true)} aria-label="Open navigation">☰</button>
            <div className="topbar-title"><span className="topbar-eyebrow">YOUR AI COMPANION</span><strong>{hasMessages ? (activeChat?.title || "Conversation") : "Workspace"}</strong></div>
          </div>
          <div className="topbar-actions">
            <div className="connection-pill"><span className="status-pulse" /> <span>Systems operational</span></div>
            <div className="mode-pill"><span className={`mode-indicator ${recording ? "mode-listening" : speakingKey ? "mode-speaking" : loading ? "mode-thinking" : ""}`} />{currentMode}</div>
            <button className="theme-toggle" onClick={() => setDark(!dark)} title="Toggle appearance"><span>{dark ? "☼" : "☾"}</span><span className="theme-label">{dark ? "Light" : "Dark"}</span></button>
            <button className="top-new-chat" onClick={startNewChat}>＋ <span>New chat</span></button>
          </div>
        </header>

        <section className={`conversation-area ${hasMessages ? "conversation-active" : ""}`}>
          {activeChat?.documents?.length > 0 && (
            <div className="document-strip"><div className="document-strip-label">CONTEXT FILES</div>{activeChat.documents.map((document) => (
              <div key={document.document_id} className="document-chip"><span className="document-chip-icon">▤</span><span className="document-chip-name">{document.filename}</span><span className="document-chip-meta">{document.pages_processed} pages</span></div>
            ))}</div>
          )}

          <div className="conversation-inner">
            {!hasMessages ? (
              <div className="welcome-screen">
                <div className="welcome-orbit orbit-a" /><div className="welcome-orbit orbit-b" />
                <div className="hero-avatar-wrap"><div className="hero-avatar-glow" /><SivaAvatar size="lg" /></div>
                <div className="welcome-kicker"><span className="kicker-spark">✦</span> INTELLIGENCE, AT YOUR SERVICE</div>
                <h1>Think freely.<br /><span>I'll handle the rest.</span></h1>
                <p className="welcome-description">I'm Siva, your personal AI companion. Ask questions, explore ideas, work with documents, or turn your next big thought into a plan.</p>
                <div className="suggestion-heading"><span>GET STARTED</span><span className="suggestion-heading-line" /></div>
                <div className="suggestion-grid">{suggestions.map((item) => (
                  <button key={item.title} className="suggestion-card" onClick={() => setInput(item.prompt)}><span className="suggestion-icon">{item.icon}</span><span className="suggestion-card-copy"><strong>{item.title}</strong><small>{item.prompt}</small></span><span className="suggestion-arrow">↗</span></button>
                ))}</div>
              </div>
            ) : (
              <div className="message-list">
                {messages.map((message, index) => {
                  const messageKey = `${activeChatId}-${index}`;
                  const isAssistant = message.role === "assistant";
                  return (
                    <article key={messageKey} className={`message-row ${isAssistant ? "assistant-row" : "user-row"}`}>
                      {isAssistant && <div className="message-avatar"><SivaAvatar size="sm" state={speakingKey === messageKey ? "speaking" : "idle"} /></div>}
                      <div className={`message-column ${isAssistant ? "assistant-column" : "user-column"}`}>
                        <div className={`message-meta ${isAssistant ? "" : "user-meta"}`}><strong>{isAssistant ? "Siva" : "You"}</strong>{isAssistant && <span className="message-ai-tag">AI RESPONSE</span>}</div>
                        <div className={`message-bubble ${isAssistant ? "assistant-bubble" : "user-bubble"}`}>
                          {isAssistant ? <MarkdownRenderer content={message.content} /> : <p className="user-message-text">{message.content}</p>}
                          {isAssistant && message.sources?.length > 0 && <div className="source-panel"><div className="source-title"> <span>▤</span> SOURCES USED</div><div className="source-list">{message.sources.map((source, sourceIndex) => <div key={`${source.filename}-${source.page}-${sourceIndex}`} className="source-chip"><span>▧</span><span>{source.filename}</span><small>Page {source.page}</small></div>)}</div></div>}
                          {isAssistant && <div className="message-tools"><select value={selectedLanguage} onChange={(event) => setSelectedLanguage(event.target.value)} disabled={ttsLoadingKey === messageKey || speakingKey === messageKey} aria-label="Speech language"><option value="en">English voice</option><option value="te">తెలుగు voice</option><option value="hi">हिन्दी voice</option></select><button onClick={() => speakMessage(message.content, messageKey)} disabled={ttsLoadingKey !== null && ttsLoadingKey !== messageKey} className={speakingKey === messageKey ? "tool-speaking" : ""}>{ttsLoadingKey === messageKey ? <><span className="mini-loader" /> Preparing audio</> : speakingKey === messageKey ? "Ⅱ Stop audio" : "▶ Listen"}</button></div>}
                        </div>
                      </div>
                    </article>
                  );
                })}
                {loading && <div className="thinking-row"><SivaAvatar size="sm" state="thinking" /><div className="thinking-bubble"><span className="thinking-label">Siva is thinking</span><span className="thinking-dots"><i /><i /><i /></span></div></div>}
                <div className="message-bottom-space" />
              </div>
            )}
            {error && <div className="error-banner"><span>!</span>{error}</div>}
          </div>
        </section>

        <footer className="composer-area">
          <form onSubmit={sendMessage} className="composer-wrap">
            <div className={`composer-shell ${recording ? "composer-recording" : ""}`}>
              <input ref={fileInputRef} type="file" accept=".pdf,.docx,.txt,.png,.jpg,.jpeg" onChange={uploadDocument} className="hidden" />
              <div className="composer-toolbar">
                <div className="composer-tools-left">
                  <button type="button" className="composer-tool upload-tool" onClick={() => fileInputRef.current?.click()} disabled={uploading || loading}><span>＋</span>{uploading ? "Uploading file…" : "Attach"}</button>
                  <span className="toolbar-divider" />
                  <select value={recordingLanguage} onChange={(event) => setRecordingLanguage(event.target.value)} disabled={recording || sttLoading} className="voice-language" aria-label="Speech recognition language"><option value="en">EN</option><option value="te">TE</option><option value="hi">HI</option></select>
                  <button type="button" onClick={recording ? stopRecording : startRecording} disabled={sttLoading || loading} className={`composer-tool mic-tool ${recording ? "mic-active" : ""}`}>{recording ? "■ Stop" : "◉ Voice"}</button>
                  {recording && <span className="recording-timer"><span /> {Math.floor(recordingTime / 60)}:{String(recordingTime % 60).padStart(2, "0")}</span>}
                  {sttLoading && <span className="processing-label">Transcribing…</span>}
                </div>
                <span className="composer-hint">{activeChat?.documents?.length ? "DOCUMENT MODE" : "SIVA AI"}</span>
              </div>
              <div className="composer-input-row">
                <textarea value={input} onChange={(event) => setInput(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); event.currentTarget.form?.requestSubmit(); } }} placeholder="Ask Siva anything…" rows={1} disabled={loading} />
                <button type="submit" className="send-button" disabled={!input.trim() || loading || recording || sttLoading} aria-label="Send message">↑</button>
              </div>
            </div>
            <p className="composer-disclaimer">Siva can make mistakes. Verify important information. <span>·</span> Enter to send, Shift + Enter for a new line</p>
          </form>
        </footer>
      </main>
    </div>
  );
}

export default App;
