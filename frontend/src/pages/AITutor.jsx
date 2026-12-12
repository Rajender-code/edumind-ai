
import { useEffect, useRef, useState } from "react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  getConversations,
  createConversation,
  getConversation,
  sendConversationMessage,
  deleteConversation,
} from "../services/aiTutorService";

import "../styles/AITutor.css";


function AITutor() {
  const [conversations, setConversations] = useState([]);

  const [currentConversationId, setCurrentConversationId] =
    useState(null);

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! I'm EduMind AI, your personal learning tutor. Ask me anything about programming, technology, or your studies!",
    },
  ]);

  const [question, setQuestion] = useState("");

  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);

  const [error, setError] = useState("");

  const messagesEndRef = useRef(null);


  // Handle both normal arrays and paginated API responses.
  const extractConversations = (data) => {
    if (Array.isArray(data)) {
      return data;
    }

    if (Array.isArray(data?.results)) {
      return data.results;
    }

    return [];
  };


  // Load all saved conversations.
  const loadConversations = async () => {
    const data = await getConversations();

    const savedConversations = extractConversations(data);

    setConversations(savedConversations);

    return savedConversations;
  };


  // Automatically scroll to the latest message.
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);


  // Restore conversations when the page opens or refreshes.
  useEffect(() => {
    const initializeChat = async () => {
      try {
        setLoadingHistory(true);
        setError("");

        const savedConversations = await loadConversations();

        // Open the most recently updated conversation.
        if (savedConversations.length > 0) {
          const latestConversation = savedConversations[0];

          await openConversation(latestConversation.id);
        }
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          err.response?.data?.error ||
          "Unable to load your conversation history."
        );
      } finally {
        setLoadingHistory(false);
      }
    };

    initializeChat();
  }, []);


  // Open an existing conversation.
  const openConversation = async (conversationId) => {
    try {
      setError("");

      const data = await getConversation(conversationId);

      setCurrentConversationId(data.id);

      const savedMessages = (data.messages || []).map(
        (message) => ({
          role: message.role,
          content: message.content,
        })
      );

      setMessages([
        {
          role: "assistant",
          content:
            "Welcome back! Continue your learning conversation.",
        },
        ...savedMessages,
      ]);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.error ||
        "Unable to open this conversation."
      );
    }
  };


  // Create a new conversation.
  const handleNewChat = async () => {
    if (loading) return;

    try {
      setError("");
      setLoadingHistory(true);

      const data = await createConversation("New Chat");

      setCurrentConversationId(data.id);

      setMessages([
        {
          role: "assistant",
          content:
            "Hello! I'm EduMind AI. What would you like to learn today?",
        },
      ]);

      await loadConversations();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.error ||
        "Unable to create a new conversation."
      );
    } finally {
      setLoadingHistory(false);
    }
  };


  // Send a question and save the response.
  const handleSubmit = async (event) => {
    event.preventDefault();

    const submittedQuestion = question.trim();

    if (!submittedQuestion || loading) {
      return;
    }

    setQuestion("");
    setError("");
    setLoading(true);

    // Display the user's question immediately.
    setMessages((previousMessages) => [
      ...previousMessages,
      {
        role: "user",
        content: submittedQuestion,
      },
    ]);

    try {
      let conversationId = currentConversationId;

      // Create a conversation automatically if none is selected.
      if (!conversationId) {
        const newConversation = await createConversation(
          submittedQuestion.slice(0, 200)
        );

        conversationId = newConversation.id;

        setCurrentConversationId(conversationId);
      }

      // Send the question to Gemini through the backend.
      const data = await sendConversationMessage(
        conversationId,
        submittedQuestion
      );

      // Display the saved AI answer.
      setMessages((previousMessages) => [
        ...previousMessages,
        {
          role: "assistant",
          content: data.answer,
        },
      ]);

      // Refresh the sidebar and updated conversation title.
      await loadConversations();

    } catch (err) {
      const errorMessage =
        err.response?.data?.error ||
        err.response?.data?.detail ||
        err.message ||
        "Unable to send your question. Please try again.";

      setError(errorMessage);

    } finally {
      setLoading(false);
    }
  };


  // Delete a conversation.
  const handleDeleteConversation = async (
    event,
    conversationId
  ) => {
    event.stopPropagation();

    if (loading) return;

    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) return;

    try {
      setError("");

      await deleteConversation(conversationId);

      const updatedConversations = await loadConversations();

      // If the active conversation was deleted, open another one.
      if (currentConversationId === conversationId) {
        if (updatedConversations.length > 0) {
          await openConversation(updatedConversations[0].id);
        } else {
          setCurrentConversationId(null);

          setMessages([
            {
              role: "assistant",
              content:
                "Hello! I'm EduMind AI. Start a new conversation whenever you're ready!",
            },
          ]);
        }
      }

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.error ||
        "Unable to delete this conversation."
      );
    }
  };


  return (
    <div className="container-fluid py-4">

      <div className="row g-3">

        {/* Conversation History Sidebar */}
        <div className="col-lg-3">

          <div className="card shadow-sm border-0 h-100">

            <div className="card-header bg-primary text-white p-3">

              <h5 className="mb-0">
                <i className="bi bi-chat-left-text me-2"></i>
                Chat History
              </h5>

            </div>


            <div className="card-body p-2">

              <button
                type="button"
                className="btn btn-primary w-100 mb-3"
                onClick={handleNewChat}
                disabled={loading || loadingHistory}
              >
                <i className="bi bi-plus-circle me-2"></i>
                New Chat
              </button>


              {loadingHistory ? (

                <div className="text-center py-4">

                  <div className="spinner-border spinner-border-sm text-primary"></div>

                  <p className="small text-muted mt-2">
                    Loading conversations...
                  </p>

                </div>

              ) : conversations.length === 0 ? (

                <div className="text-center text-muted py-4">

                  <i className="bi bi-chat-square-text fs-2"></i>

                  <p className="small mt-2">
                    No conversations yet.
                  </p>

                  <p className="small">
                    Start a new chat!
                  </p>

                </div>

              ) : (

                <div
                  className="list-group list-group-flush"
                  style={{
                    maxHeight: "550px",
                    overflowY: "auto",
                  }}
                >

                  {conversations.map((conversation) => (

                    <div
                      key={conversation.id}
                      className={`list-group-item list-group-item-action d-flex justify-content-between align-items-center ${
                        currentConversationId === conversation.id
                          ? "active"
                          : ""
                      }`}
                      style={{
                        cursor: "pointer",
                      }}
                      onClick={() => {
                        if (!loading) {
                          openConversation(conversation.id);
                        }
                      }}
                    >

                      <div
                        className="text-truncate me-2"
                        style={{
                          minWidth: 0,
                        }}
                      >

                        <i className="bi bi-chat-dots me-2"></i>

                        <span className="small">
                          {conversation.title || "New Chat"}
                        </span>

                      </div>


                      <button
                        type="button"
                        className={`btn btn-sm ${
                          currentConversationId === conversation.id
                            ? "btn-outline-light"
                            : "btn-outline-danger"
                        }`}
                        title="Delete conversation"
                        disabled={loading}
                        onClick={(event) =>
                          handleDeleteConversation(
                            event,
                            conversation.id
                          )
                        }
                      >

                        <i className="bi bi-trash"></i>

                      </button>

                    </div>

                  ))}

                </div>

              )}

            </div>

          </div>

        </div>


        {/* Main AI Tutor Chat Area */}
        <div className="col-lg-9">

          <div className="card shadow-sm border-0">

            {/* Chat Header */}
            <div className="card-header bg-primary text-white p-3">

              <div className="d-flex justify-content-between align-items-center">

                <div>

                  <h4 className="mb-1">
                    <i className="bi bi-robot me-2"></i>
                    EduMind AI Tutor
                  </h4>

                  <small>
                    Your personal AI-powered learning assistant
                  </small>

                </div>

                <span className="badge bg-success">
                  AI Tutor Online
                </span>

              </div>

            </div>


            {/* Chat Messages */}
            <div
              className="card-body bg-light"
              style={{
                height: "550px",
                overflowY: "auto",
              }}
            >

              {messages.map((message, index) => (

                <div
                  key={index}
                  className={`d-flex mb-3 ${
                    message.role === "user"
                      ? "justify-content-end"
                      : "justify-content-start"
                  }`}
                >

                  <div
                    className={`p-3 rounded shadow-sm ${
                      message.role === "user"
                        ? "bg-primary text-white"
                        : "bg-white border"
                    }`}
                    style={{
                      maxWidth: "90%",
                      minWidth: "120px",
                      overflowWrap: "anywhere",
                    }}
                  >

                    {/* Message Sender */}
                    <div className="small fw-bold mb-2">

                      {message.role === "user" ? (

                        <>
                          <i className="bi bi-person-circle me-1"></i>
                          You
                        </>

                      ) : (

                        <>
                          <i className="bi bi-robot me-1"></i>
                          EduMind AI
                        </>

                      )}

                    </div>


                    {/* Markdown Rendering */}
                    <div className="ai-tutor-message">

                      {message.role === "assistant" ? (

                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                        >
                          {message.content}
                        </ReactMarkdown>

                      ) : (

                        <div
                          style={{
                            whiteSpace: "pre-wrap",
                          }}
                        >
                          {message.content}
                        </div>

                      )}

                    </div>

                  </div>

                </div>

              ))}


              {/* Loading Indicator */}
              {loading && (

                <div className="d-flex justify-content-start mb-3">

                  <div className="bg-white border rounded p-3 shadow-sm">

                    <div className="spinner-border spinner-border-sm text-primary me-2"></div>

                    EduMind AI is thinking...

                  </div>

                </div>

              )}


              <div ref={messagesEndRef}></div>

            </div>


            {/* Error Message */}
            {error && (

              <div className="alert alert-danger m-3 mb-0">

                <i className="bi bi-exclamation-triangle me-2"></i>

                {error}

              </div>

            )}


            {/* Question Input */}
            <div className="card-footer bg-white p-3">

              <form onSubmit={handleSubmit}>

                <div className="input-group">

                  <input
                    type="text"
                    className="form-control"
                    placeholder="Ask EduMind AI a question..."
                    value={question}
                    onChange={(event) =>
                      setQuestion(event.target.value)
                    }
                    disabled={loading || loadingHistory}
                    maxLength={4000}
                  />


                  <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={
                      loading ||
                      loadingHistory ||
                      !question.trim()
                    }
                  >

                    {loading ? (

                      <span className="spinner-border spinner-border-sm"></span>

                    ) : (

                      <>
                        <i className="bi bi-send me-1"></i>
                        Send
                      </>

                    )}

                  </button>

                </div>


                <small className="text-muted mt-2 d-block">

                  Your conversations are saved to your EduMind AI account.

                  AI-generated answers may occasionally contain errors.
                  Verify important information.

                </small>

              </form>

            </div>

          </div>

        </div>

      </div>

    </div>
  );
}


export default AITutor;
