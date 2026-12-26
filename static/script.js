
const messageInput = document.getElementById("message");
const chatArea = document.getElementById("chatArea");
const sendButton = document.getElementById("sendButton");

let currentConversationId = null;


/* DISPLAY MESSAGES */

function addMessage(message, type) {

    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${type}-message`;

    if (type === "ai") {

        const avatar = document.createElement("div");

        avatar.className = "avatar";
        avatar.textContent = "AI";

        messageDiv.appendChild(avatar);
    }

    const content = document.createElement("div");

    content.className = "message-content";
    content.textContent = message;

    messageDiv.appendChild(content);

    chatArea.appendChild(messageDiv);

    chatArea.scrollTop = chatArea.scrollHeight;

    return messageDiv;
}


/* CLEAR CHAT SCREEN */

function clearMessages() {

    chatArea.innerHTML = "";

}


/* LOAD CONVERSATIONS */

async function loadConversations() {

    try {

        const response = await fetch("/conversations");

        if (!response.ok) {
            throw new Error("Could not load conversations.");
        }

        const conversations = await response.json();

        const list = document.getElementById("conversationList");

        list.innerHTML = "";

        conversations.forEach(conversation => {

            const item = document.createElement("div");

            item.className = "conversation-item";

            if (conversation.id === currentConversationId) {
                item.classList.add("active");
            }

            const title = document.createElement("span");

            title.textContent = conversation.title;

            title.onclick = () => openConversation(conversation.id);

            const deleteButton = document.createElement("button");

            deleteButton.textContent = "×";
            deleteButton.title = "Delete conversation";

            deleteButton.onclick = () => {
                deleteConversation(conversation.id);
            };

            item.appendChild(title);
            item.appendChild(deleteButton);

            list.appendChild(item);

        });

    } catch (error) {

        console.error(error);

    }

}


/* CREATE NEW CHAT */

async function newChat() {

    if (sendButton.disabled) return;

    try {

        const response = await fetch("/conversations", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not create conversation.");
        }

        currentConversationId = data.id;

        clearMessages();

        const welcome = document.createElement("div");

        welcome.className = "welcome";

        const icon = document.createElement("div");
        icon.className = "welcome-icon";
        icon.textContent = "✦";

        const heading = document.createElement("h1");
        heading.textContent = "Welcome to StudyMate AI";

        const description = document.createElement("p");
        description.textContent = "How can I help you today?";

        welcome.appendChild(icon);
        welcome.appendChild(heading);
        welcome.appendChild(description);

        chatArea.appendChild(welcome);

        await loadConversations();

        messageInput.focus();

    } catch (error) {

        alert(error.message);

    }

}


/* OPEN PREVIOUS CONVERSATION */

async function openConversation(id) {

    if (sendButton.disabled) return;

    try {

        const response = await fetch(`/conversations/${id}`);

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not open conversation.");
        }

        currentConversationId = id;

        clearMessages();

        if (data.messages.length === 0) {

            const welcome = document.createElement("div");

            welcome.className = "welcome";

            const heading = document.createElement("h1");
            heading.textContent = "Welcome to StudyMate AI";

            welcome.appendChild(heading);

            chatArea.appendChild(welcome);

        }

        data.messages.forEach(item => {

            addMessage(
                item.message,
                item.role === "user" ? "user" : "ai"
            );

        });

        await loadConversations();

    } catch (error) {

        alert(error.message);

    }

}


/* DELETE CONVERSATION */

async function deleteConversation(id) {

    if (!confirm("Are you sure you want to delete this conversation?")) {
        return;
    }

    try {

        const response = await fetch(`/conversations/${id}`, {
            method: "DELETE"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not delete conversation.");
        }

        if (currentConversationId === id) {

            currentConversationId = null;

            clearMessages();

            const welcome = document.createElement("div");
            welcome.className = "welcome";

            const heading = document.createElement("h1");
            heading.textContent = "Welcome to StudyMate AI";

            welcome.appendChild(heading);

            chatArea.appendChild(welcome);

        }

        await loadConversations();

    } catch (error) {

        alert(error.message);

    }

}


/* SEND MESSAGE */

async function sendMessage() {

    const message = messageInput.value.trim();

    if (!message || sendButton.disabled) return;

    if (!currentConversationId) {

        await newChat();

        if (!currentConversationId) return;

    }

    addMessage(message, "user");

    messageInput.value = "";

    sendButton.disabled = true;

    const loading = addMessage("Thinking...", "ai");

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                message: message,

                conversation_id: currentConversationId

            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed.");
        }

        loading.querySelector(".message-content").textContent =
            data.response || "No response received.";

        await loadConversations();

    } catch (error) {

        loading.querySelector(".message-content").textContent =
            "Error: " + error.message;

    } finally {

        sendButton.disabled = false;

        messageInput.focus();

        chatArea.scrollTop = chatArea.scrollHeight;

    }

}


/* SUGGESTION BUTTONS */

function useSuggestion(message) {

    messageInput.value = message;

    sendMessage();

}


/* ENTER KEY */

messageInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {

        sendMessage();

    }

});


/* INITIALIZE APPLICATION */

document.addEventListener("DOMContentLoaded", async function() {

    await loadConversations();

    await newChat();

});


// Document upload (RAG)
document.getElementById("fileInput").addEventListener("change", async (event) => {
    const input = event.target;
    const status = document.getElementById("uploadStatus");
    if (!input.files.length) return;

    const form = new FormData();
    form.append("file", input.files[0]);
    status.textContent = "Reading document...";

    try {
        const response = await fetch("/upload", { method: "POST", body: form });
        const data = await response.json();
        status.textContent = data.message || data.error;
    } catch (error) {
        status.textContent = "Upload failed. Files must be under 10 MB.";
    }
    input.value = "";
});
