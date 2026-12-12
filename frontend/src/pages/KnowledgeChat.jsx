
import "./KnowledgeChat.css";

import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import knowledgeBaseService from "../services/knowledgeBaseService";

function KnowledgeChat() {
  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);
  const [messages, setMessages] = useState([]);

  const [documents, setDocuments] = useState([]);
  const [selectedDocumentId, setSelectedDocumentId] = useState("");

  const [selectedFile, setSelectedFile] = useState(null);
  const [documentTitle, setDocumentTitle] = useState("");
  const [uploading, setUploading] = useState(false);
  const [processingDocumentId, setProcessingDocumentId] = useState(null);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadError, setUploadError] = useState("");

  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [error, setError] = useState("");

  const processedDocuments = documents.filter(
    (document) => document.status === "processed"
  );

  const activeSelectedDocument = processedDocuments.find(
    (document) => String(document.id) === String(selectedDocumentId)
  );

  const getList = (data) => {
    if (Array.isArray(data)) return data;
    return data?.results || [];
  };

  const getErrorMessage = (err, fallback) => {
    const data = err.response?.data;

    if (typeof data === "string") return data;
    if (data?.error) return data.error;
    if (data?.detail) return data.detail;

    if (data && typeof data === "object") {
      return Object.entries(data)
        .map(([key, value]) => {
          const message = Array.isArray(value)
            ? value.join(", ")
            : String(value);

          return `${key}: ${message}`;
        })
        .join(" | ");
    }

    return fallback;
  };

  const loadConversations = async () => {
    try {
      const data = await knowledgeBaseService.getConversations();
      setConversations(getList(data));
    } catch (err) {
      console.error("Conversation history error:", err);
      setError("Unable to load conversation history.");
    } finally {
      setLoadingHistory(false);
    }
  };

  const loadDocuments = async () => {
    try {
      const data = await knowledgeBaseService.getDocuments();
      setDocuments(getList(data));
    } catch (err) {
      console.error("Document list error:", err);
      setUploadError(
        getErrorMessage(err, "Unable to load uploaded documents.")
      );
    }
  };

  useEffect(() => {
    loadConversations();
    loadDocuments();
  }, []);

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];

    setSelectedFile(file || null);
    setUploadMessage("");
    setUploadError("");

    if (file && !documentTitle.trim()) {
      setDocumentTitle(file.name.replace(/\.[^/.]+$/, ""));
    }
  };

  const handleUploadDocument = async (event) => {
    event.preventDefault();

    if (!selectedFile || uploading) return;

    const allowedExtensions = ["pdf", "docx", "pptx"];
    const extension = selectedFile.name.split(".").pop().toLowerCase();

    if (!allowedExtensions.includes(extension)) {
      setUploadError("Only PDF, DOCX and PPTX files are supported.");
      return;
    }

    if (selectedFile.size > 20 * 1024 * 1024) {
      setUploadError("File size cannot exceed 20 MB.");
      return;
    }

    if (selectedFile.size === 0) {
      setUploadError("Empty files cannot be uploaded.");
      return;
    }

    try {
      setUploading(true);
      setUploadError("");
      setUploadMessage("Uploading document...");

      const uploadedDocument =
        await knowledgeBaseService.uploadDocument(
          selectedFile,
          documentTitle.trim()
        );

      setUploadMessage("Upload successful. Processing document...");

      setProcessingDocumentId(uploadedDocument.id);

      await loadDocuments();

      const extractionResult =
        await knowledgeBaseService.extractDocument(
          uploadedDocument.id
        );

      setUploadMessage(
        `Document processed successfully. ${
          extractionResult.indexing?.total_chunks ?? 0
        } chunks created. ${
          extractionResult.indexing?.embeddings_processed ?? 0
        } embeddings generated.`
      );

      setSelectedFile(null);
      setDocumentTitle("");

      const fileInput = document.getElementById(
        "knowledge-document-file"
      );

      if (fileInput) fileInput.value = "";

      await loadDocuments();

      // Automatically select the newly processed document.
      setSelectedDocumentId(String(uploadedDocument.id));
    } catch (err) {
      console.error("Document upload or processing error:", err);

      setUploadError(
        getErrorMessage(
          err,
          "Document upload or processing failed. Check the backend terminal."
        )
      );

      await loadDocuments();
    } finally {
      setUploading(false);
      setProcessingDocumentId(null);
    }
  };

  const handleOpenConversation = async (conversationId) => {
    try {
      setLoading(true);
      setError("");

      const data = await knowledgeBaseService.getConversation(
        conversationId
      );

      setActiveConversation(data);
      setMessages(data.messages || []);
    } catch (err) {
      console.error("Open conversation error:", err);
      setError("Unable to open this conversation.");
    } finally {
      setLoading(false);
    }
  };

  const handleNewConversation = () => {
    setActiveConversation(null);
    setMessages([]);
    setQuestion("");
    setError("");
  };

  const handleSendMessage = async (event) => {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || loading) return;

    try {
      setLoading(true);
      setError("");

      let conversation = activeConversation;

      if (!conversation) {
        conversation = await knowledgeBaseService.createConversation(
          "New Knowledge Chat"
        );

        setActiveConversation(conversation);
      }

      await knowledgeBaseService.sendMessage(
        conversation.id,
        trimmedQuestion,
        5,
        activeSelectedDocument?.id || null
      );

      setQuestion("");

      const updatedConversation =
        await knowledgeBaseService.getConversation(
          conversation.id
        );

      setActiveConversation(updatedConversation);
      setMessages(updatedConversation.messages || []);

      const updatedList =
        await knowledgeBaseService.getConversations();

      setConversations(getList(updatedList));
    } catch (err) {
      console.error("Send knowledge message error:", err);

      setError(
        getErrorMessage(
          err,
          "Unable to send your message. Please try again."
        )
      );
    } finally {
      setLoading(false);
    }
  };

  const renderSources = (sources) => {
    if (!Array.isArray(sources) || sources.length === 0) {
      return null;
    }

    return (
      <div className="mt-3">
        <h6 className="fw-semibold">
          Sources and References ({sources.length})
        </h6>

        {sources.map((source, index) => (
          <div
            key={source.chunk_id || index}
            className="border rounded p-3 mb-2 bg-white"
          >
            <p className="mb-1">
              <strong>Uploaded File:</strong>{" "}
              {source.original_filename ||
                source.document_title ||
                source.source ||
                "Document"}
            </p>

            {source.document_title && (
              <p className="mb-1">
                <strong>Document Title:</strong>{" "}
                {source.document_title}
              </p>
            )}

            {source.chunk_index !== undefined && (
              <p className="mb-1">
                <strong>Chunk:</strong> {source.chunk_index}
              </p>
            )}

            {source.page_number && (
              <p className="mb-1">
                <strong>PDF Page:</strong> {source.page_number}
              </p>
            )}

            {source.slide_number && (
              <p className="mb-1">
                <strong>Slide:</strong> {source.slide_number}
              </p>
            )}

            {source.similarity !== undefined && (
              <p className="mb-0">
                <strong>Similarity:</strong>{" "}
                {(Number(source.similarity) * 100).toFixed(2)}%
              </p>
            )}
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="container-fluid py-4">
      <div className="mb-4">
        <h2>EduMind AI Knowledge Chat</h2>

        <p className="text-muted">
          Upload learning documents, select a document, ask questions
          about its content, and continue your previous discussions.
        </p>
      </div>

      {/* Document upload section */}
      <div className="card shadow-sm mb-4">
        <div className="card-header">
          <h5 className="mb-0">Upload Learning Documents</h5>
        </div>

        <div className="card-body">
          <form onSubmit={handleUploadDocument}>
            <div className="mb-3">
              <label htmlFor="document-title" className="form-label">
                Document Title
              </label>

              <input
                id="document-title"
                type="text"
                className="form-control"
                placeholder="Enter document title"
                value={documentTitle}
                onChange={(event) =>
                  setDocumentTitle(event.target.value)
                }
                disabled={uploading}
              />
            </div>

            <div className="mb-3">
              <label
                htmlFor="knowledge-document-file"
                className="form-label"
              >
                Select File
              </label>

              <input
                id="knowledge-document-file"
                type="file"
                className="form-control"
                accept=".pdf,.docx,.pptx"
                onChange={handleFileChange}
                disabled={uploading}
              />

              <small className="text-muted">
                Supported formats: PDF, DOCX and PPTX. Maximum size: 20 MB.
              </small>
            </div>

            {selectedFile && (
              <p className="text-muted">
                Selected: {selectedFile.name}
              </p>
            )}

            <button
              type="submit"
              className="btn btn-primary"
              disabled={uploading || !selectedFile}
            >
              {uploading ? "Uploading and Processing..." : "Upload Document"}
            </button>
          </form>

          {uploadMessage && (
            <div className="alert alert-success mt-3 mb-0">
              {uploadMessage}
            </div>
          )}

          {uploadError && (
            <div className="alert alert-danger mt-3 mb-0">
              {uploadError}
            </div>
          )}
        </div>
      </div>

      {/* Uploaded document list */}
      <div className="card shadow-sm mb-4">
        <div className="card-header d-flex justify-content-between align-items-center">
          <h5 className="mb-0">My Uploaded Documents</h5>

          <button
            type="button"
            className="btn btn-outline-primary btn-sm"
            onClick={loadDocuments}
            disabled={uploading}
          >
            Refresh
          </button>
        </div>

        <div className="card-body">
          {documents.length === 0 ? (
            <p className="text-muted mb-0">
              No documents uploaded yet.
            </p>
          ) : (
            <div className="table-responsive">
              <table className="table table-bordered table-hover align-middle">
                <thead>
                  <tr>
                    <th>Document</th>
                    <th>Type</th>
                    <th>Size</th>
                    <th>Status</th>
                  </tr>
                </thead>

                <tbody>
                  {documents.map((document) => (
                    <tr key={document.id}>
                      <td>
                        <strong>{document.title}</strong>
                        <br />
                        <small className="text-muted">
                          {document.original_filename}
                        </small>
                      </td>

                      <td>
                        {document.file_type?.toUpperCase() || "—"}
                      </td>

                      <td>
                        {document.file_size
                          ? `${(document.file_size / 1024 / 1024).toFixed(2)} MB`
                          : "—"}
                      </td>

                      <td>
                        <span
                          className={`badge ${
                            document.status === "processed"
                              ? "bg-success"
                              : document.status === "failed"
                              ? "bg-danger"
                              : document.status === "processing"
                              ? "bg-warning text-dark"
                              : "bg-secondary"
                          }`}
                        >
                          {processingDocumentId === document.id
                            ? "Processing..."
                            : document.status || "Uploaded"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <div className="row g-3">
        {/* Conversation sidebar */}
        <div className="col-md-4 col-lg-3">
          <div className="card shadow-sm h-100">
            <div className="card-body">
              <button
                type="button"
                className="btn btn-primary w-100 mb-3"
                onClick={handleNewConversation}
                disabled={loading}
              >
                + New Conversation
              </button>

              <h5 className="mb-3">Your Conversations</h5>

              {loadingHistory && (
                <p className="text-muted">
                  Loading conversations...
                </p>
              )}

              {!loadingHistory && conversations.length === 0 && (
                <p className="text-muted">
                  No previous conversations yet.
                </p>
              )}

              <div className="list-group">
                {conversations.map((conversation) => (
                  <button
                    type="button"
                    key={conversation.id}
                    className={`list-group-item list-group-item-action ${
                      activeConversation?.id === conversation.id
                        ? "active"
                        : ""
                    }`}
                    onClick={() =>
                      handleOpenConversation(conversation.id)
                    }
                    disabled={loading}
                  >
                    <div className="fw-semibold">
                      {conversation.title}
                    </div>

                    <small>
                      {conversation.updated_at
                        ? new Date(
                            conversation.updated_at
                          ).toLocaleString()
                        : ""}
                    </small>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Chat area */}
        <div className="col-md-8 col-lg-9">
          <div className="card shadow-sm">
            <div className="card-header">
              <h5 className="mb-0">
                {activeConversation?.title || "New Knowledge Chat"}
              </h5>
            </div>

            <div className="card-body">
              {/* Document selection */}
              <div className="border rounded p-3 mb-4">
                <label
                  htmlFor="knowledge-document-select"
                  className="form-label fw-semibold"
                >
                  Choose a document for your question
                </label>

                <select
                  id="knowledge-document-select"
                  className="form-select"
                  value={
                    activeSelectedDocument
                      ? String(activeSelectedDocument.id)
                      : ""
                  }
                  onChange={(event) =>
                    setSelectedDocumentId(event.target.value)
                  }
                  disabled={loading}
                >
                  <option value="">
                    All Documents — Search all processed documents
                  </option>

                  {processedDocuments.map((document) => (
                    <option
                      key={document.id}
                      value={String(document.id)}
                    >
                      {document.original_filename || document.title}
                    </option>
                  ))}
                </select>

                <small className="text-muted d-block mt-2">
                  Only processed documents are available for selection.
                  Selecting one restricts the search to that document.
                </small>

                {activeSelectedDocument && (
                  <div className="alert alert-info mt-3 mb-0">
                    <strong>Selected document:</strong>{" "}
                    {activeSelectedDocument.original_filename ||
                      activeSelectedDocument.title}
                  </div>
                )}
              </div>

              {messages.length === 0 && (
                <div className="text-center py-5">
                  <h5>Welcome to EduMind AI</h5>

                  <p className="text-muted">
                    Upload a learning document above, select it here,
                    and ask a question about its content.
                  </p>
                </div>
              )}

              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`mb-4 ${
                    message.role === "user"
                      ? "text-end"
                      : "text-start"
                  }`}
                >
                  <div
                    className={`d-inline-block text-start rounded p-3 ${
                      message.role === "user"
                        ? "bg-primary text-white"
                        : "bg-light border"
                    }`}
                    style={{ maxWidth: "95%" }}
                  >
                    <div className="fw-semibold mb-2">
                      {message.role === "user"
                        ? "You"
                        : "EduMind AI"}
                    </div>

                    {message.role === "assistant" ? (
                      <div className="rag-answer">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>
                          {message.content || ""}
                        </ReactMarkdown>
                      </div>
                    ) : (
                      <div style={{ whiteSpace: "pre-wrap" }}>
                        {message.content}
                      </div>
                    )}

                    {message.role === "assistant" &&
                      renderSources(message.sources)}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="text-center py-3">
                  <div
                    className="spinner-border spinner-border-sm text-primary"
                    role="status"
                  />

                  <p className="text-muted mt-2 mb-0">
                    EduMind AI is preparing your answer...
                  </p>
                </div>
              )}

              {error && (
                <div className="alert alert-danger" role="alert">
                  {error}
                </div>
              )}
            </div>

            <div className="card-footer">
              <form onSubmit={handleSendMessage}>
                <label className="form-label fw-semibold">
                  Your question
                </label>

                <textarea
                  className="form-control mb-3"
                  rows="3"
                  placeholder="Ask EduMind AI a question about your documents..."
                  value={question}
                  onChange={(event) =>
                    setQuestion(event.target.value)
                  }
                  disabled={loading}
                />

                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={loading || !question.trim()}
                >
                  {loading ? "Sending..." : "Send Message"}
                </button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default KnowledgeChat;
