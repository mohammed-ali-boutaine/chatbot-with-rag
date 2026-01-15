import { useState, useRef, useEffect } from "react"
import { Send, Upload, File, X, Loader2, Bot, User } from "lucide-react"

const API_URL = "http://localhost:8001"

function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [uploadedFile, setUploadedFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleFileSelect = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    const formData = new FormData()
    formData.append("file", file)

    setIsUploading(true)
    try {
      const response = await fetch(`${API_URL}/documents/upload`, {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || "Upload failed")
      }

      const data = await response.json()
      setUploadedFile({ name: file.name, chunks: data.chunks_added })
      setMessages(prev => [...prev, {
        type: "system",
        content: `📄 File "${file.name}" uploaded successfully (${data.chunks_added} chunks)`
      }])
    } catch (error) {
      setMessages(prev => [...prev, {
        type: "error",
        content: `Failed to upload file: ${error.message}`
      }])
    } finally {
      setIsUploading(false)
      if (fileInputRef.current) {
        fileInputRef.current.value = ""
      }
    }
  }

  const handleSend = async () => {
    if (!input.trim() || isLoading) return

    const userMessage = input.trim()
    setInput("")
    setMessages(prev => [...prev, { type: "user", content: userMessage }])
    setIsLoading(true)

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: userMessage, top_k: 3 }),
      })

      if (!response.ok) {
        throw new Error("Failed to get response")
      }

      const data = await response.json()
      setMessages(prev => [...prev, {
        type: "assistant",
        content: data.response,
        sources: data.sources
      }])
    } catch (error) {
      setMessages(prev => [...prev, {
        type: "error",
        content: "Sorry, I couldn't process your request. Please try again."
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="min-h-screen bg-[hsl(var(--background))] text-[hsl(var(--foreground))] flex flex-col">
      {/* Header */}
      <header className="border-b border-[hsl(var(--border))] bg-[hsl(var(--card))] px-6 py-4 w-full">
        <div className="max-w-[786px] mx-auto flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-[hsl(var(--primary))] flex items-center justify-center">

            <Bot className="w-6 h-6 text-white text-center m-auto" />
          </div>
          <div>
            <h1 className="text-xl font-semibold">RAG Chatbot</h1>
            <p className="text-sm text-[hsl(var(--muted-foreground))]">
              Ask questions about your documents
            </p>
          </div>
        </div>
      </header>

      {/* Chat Messages */}
      <main className={`flex-1 overflow-y-auto px-4 py-6 w-full ${messages.length === 0 ? 'flex items-center justify-center' : ''}`}>
        <div className="max-w-786px mx-auto space-y-4 w-full">
          {messages.length === 0 && (
            <div className="text-center w-full mx-auto">
              <Bot className="w-16 h-16 mb-4 text-[hsl(var(--muted-foreground))] opacity-50 m-auto" style={{margin:"0px auto"}}/>
              <h2 className="text-2xl font-semibold mb-2">Welcome!</h2>
              <p className="text-[hsl(var(--muted-foreground))] mb-8">
                Upload a document and start asking questions
              </p>
              
              {/* Centered Input */}
              <div className="space-y-3">
                {uploadedFile && (
                  <div className="flex items-center gap-2 bg-[hsl(var(--muted))] rounded-lg px-3 py-2 text-sm">
                    <File className="w-4 h-4 text-[hsl(var(--primary))]" />
                    <span className="flex-1">{uploadedFile.name}</span>
                    <button
                      onClick={() => setUploadedFile(null)}
                      className="text-[hsl(var(--muted-foreground))] hover:text-[hsl(var(--foreground))]"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                )}

                <div className="flex gap-2">
                  <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileSelect}
                    accept=".pdf,.txt,.md"
                    className="hidden"
                  />
                  
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    disabled={isUploading}
                    className="flex items-center justify-center px-3 py-2.5 bg-[hsl(var(--muted))] hover:bg-[hsl(var(--muted-foreground))] rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed min-w-[48px]"
                    title="Upload document"
                  >
                    {isUploading ? (
                      <Loader2 className="w-5 h-5 animate-spin" />
                    ) : (
                      <Upload className="w-5 h-5" />
                    )}
                  </button>

                  <div className="flex-1 relative">
                    <textarea
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      onKeyDown={handleKeyPress}
                      placeholder="Ask a question..."
                      className="w-full bg-[hsl(var(--background))] border border-[hsl(var(--border))] rounded-lg px-4 py-2.5 resize-none focus:outline-none focus:ring-2 focus:ring-[hsl(var(--primary))] placeholder:text-[hsl(var(--muted-foreground))] placeholder:pl-0.5"
                      rows="1"
                      style={{ minHeight: "44px", maxHeight: "120px" }}
                    />
                  </div>

                  <button
                    onClick={handleSend}
                    disabled={!input.trim() || isLoading}
                    className="flex items-center justify-center px-3 py-2.5 bg-[hsl(var(--primary))] hover:bg-[hsl(var(--primary))]/90 text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed min-w-[48px]"
                  >
                    <Send className="w-5 h-5" />
                  </button>
                </div>

                <p className="text-xs text-[hsl(var(--muted-foreground))] text-center mt-2">
                  Press Enter to send, Shift+Enter for new line
                </p>
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex gap-3 ${
                message.type === "user" ? "justify-end" : "justify-start"
              }`}
            >
              {message.type !== "user" && message.type !== "system" && (
                <div className="w-8 h-8 rounded-full bg-[hsl(var(--primary))] flex items-center justify-center flex-shrink-0">
                  <Bot className="w-5 h-5 text-white" />
                </div>
              )}

              <div
                className={`rounded-lg px-4 py-3 max-w-[80%] ${
                  message.type === "user"
                    ? "bg-[hsl(var(--primary))] text-white"
                    : message.type === "system"
                    ? "bg-[hsl(var(--muted))] text-[hsl(var(--foreground))] italic w-full max-w-full text-center"
                    : message.type === "error"
                    ? "bg-red-900/20 text-red-400 border border-red-800"
                    : "bg-[hsl(var(--card))] border border-[hsl(var(--border))]"
                }`}
              >
                <p className="whitespace-pre-wrap">{message.content}</p>
                {message.sources && message.sources.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-[hsl(var(--border))] space-y-2">
                    <p className="text-xs font-semibold text-[hsl(var(--muted-foreground))]">
                      Sources:
                    </p>
                    {message.sources.map((source, idx) => (
                      <div
                        key={idx}
                        className="text-xs bg-[hsl(var(--muted))] rounded p-2"
                      >
                        <p className="line-clamp-2">{source.content}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {message.type === "user" && (
                <div className="w-8 h-8 rounded-full bg-[hsl(var(--muted))] flex items-center justify-center flex-shrink-0">
                  <User className="w-5 h-5" />
                </div>
              )}
            </div>
          ))}

          {isLoading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-[hsl(var(--primary))] flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <div className="bg-[hsl(var(--card))] border border-[hsl(var(--border))] rounded-lg px-4 py-3">
                <Loader2 className="w-5 h-5 animate-spin" />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </main>

      {/* Input Area */}
      {messages.length > 0 && (
        <footer className="border-t border-[hsl(var(--border))] bg-[hsl(var(--card))] px-4 py-4 w-full">
          <div className="max-w-[786px] mx-auto">
          {uploadedFile && (
            <div className="mb-3 flex items-center gap-2 bg-[hsl(var(--muted))] rounded-lg px-3 py-2 text-sm">
              <File className="w-4 h-4 text-[hsl(var(--primary))]" />
              <span className="flex-1">{uploadedFile.name}</span>
              <button
                onClick={() => setUploadedFile(null)}
                className="text-[hsl(var(--muted-foreground))] hover:text-[hsl(var(--foreground))]"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          )}

          <div className="flex gap-2">
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileSelect}
              accept=".pdf,.txt,.md"
              className="hidden"
            />
            
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={isUploading}
              className="flex items-center justify-center px-3 py-2.5 bg-[hsl(var(--muted))] hover:bg-[hsl(var(--muted-foreground))] rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed min-w-[48px]"
              title="Upload document"
            >
              {isUploading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <Upload className="w-5 h-5" />
              )}
            </button>

            <div className="flex-1 relative">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyPress}
                placeholder="Ask a question..."
                className="w-full bg-[hsl(var(--background))] border border-[hsl(var(--border))] rounded-lg px-4 py-2.5 resize-none focus:outline-none focus:ring-2 focus:ring-[hsl(var(--primary))] placeholder:text-[hsl(var(--muted-foreground))] placeholder:pl-0.5"
                rows="1"
                style={{ minHeight: "44px", maxHeight: "120px" }}
              />
            </div>

            <button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="flex items-center justify-center px-3 py-2.5 bg-[hsl(var(--primary))] hover:bg-[hsl(var(--primary))]/90 text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed min-w-[48px]"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>

          <p className="text-xs text-[hsl(var(--muted-foreground))] text-center mt-2">
            Press Enter to send, Shift+Enter for new line
          </p>
          </div>
        </footer>
      )}
    </div>
  )
}

export default App
