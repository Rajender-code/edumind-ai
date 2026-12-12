
import api from "./api";

// ------------------------------------
// 1. Existing AI Tutor API
// ------------------------------------

export const askAITutor = async (question, history = []) => {
  const response = await api.post("ai-tutor/ask/", {
    question,
    history,
  });

  return response.data;
};


// ------------------------------------
// 2. Get all saved conversations
// ------------------------------------

export const getConversations = async () => {
  const response = await api.get(
    "ai-tutor/conversations/"
  );

  return response.data;
};


// ------------------------------------
// 3. Create a new conversation
// ------------------------------------

export const createConversation = async (
  title = "New Chat"
) => {
  const response = await api.post(
    "ai-tutor/conversations/",
    {
      title,
    }
  );

  return response.data;
};


// ------------------------------------
// 4. Retrieve one conversation
// ------------------------------------

export const getConversation = async (
  conversationId
) => {
  const response = await api.get(
    `ai-tutor/conversations/${conversationId}/`
  );

  return response.data;
};


// ------------------------------------
// 5. Send a question and save messages
// ------------------------------------

export const sendConversationMessage = async (
  conversationId,
  question
) => {
  const response = await api.post(
    `ai-tutor/conversations/${conversationId}/messages/`,
    {
      question,
    }
  );

  return response.data;
};


// ------------------------------------
// 6. Delete a conversation
// ------------------------------------

export const deleteConversation = async (
  conversationId
) => {
  const response = await api.delete(
    `ai-tutor/conversations/${conversationId}/`
  );

  return response.data;
};
