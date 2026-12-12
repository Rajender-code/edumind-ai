
import api from "./api";

const knowledgeBaseService = {
  async getConversations() {
    const response = await api.get("knowledge/conversations/");
    return response.data;
  },

  async createConversation(title = "New Knowledge Chat") {
    const response = await api.post("knowledge/conversations/", {
      title,
    });
    return response.data;
  },

  async getConversation(conversationId) {
    const response = await api.get(
      `knowledge/conversations/${conversationId}/`
    );
    return response.data;
  },

  async sendMessage(
    conversationId,
    question,
    limit = 5,
    documentId = null
  ) {
    const payload = {
      question,
      limit,
    };

    if (documentId !== null && documentId !== "") {
      payload.document_id = Number(documentId);
    }

    const response = await api.post(
      `knowledge/conversations/${conversationId}/messages/`,
      payload
    );

    return response.data;
  },

  async askQuestion(
    question,
    limit = 5,
    documentId = null
  ) {
    const payload = {
      question,
      limit,
    };

    if (documentId !== null && documentId !== "") {
      payload.document_id = Number(documentId);
    }

    const response = await api.post(
      "knowledge/ask/",
      payload
    );

    return response.data;
  },

  async getDocuments() {
    const response = await api.get("knowledge/documents/");
    return response.data;
  },

  async uploadDocument(file, title) {
    const formData = new FormData();
    formData.append("file", file);

    if (title) {
      formData.append("title", title);
    }

    const response = await api.post(
      "knowledge/documents/",
      formData
    );

    return response.data;
  },

  async extractDocument(documentId) {
    const response = await api.post(
      `knowledge/documents/${documentId}/extract/`
    );

    return response.data;
  },
};

export default knowledgeBaseService;
