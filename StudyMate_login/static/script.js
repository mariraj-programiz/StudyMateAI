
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

        let lastGroup = "";

        conversations.forEach(conversation => {
            // Server times are labelled GMT but are local, so read them as UTC.
            const made = new Date(conversation.created_at);
            const today = new Date();
            const group = made.getUTCDate() === today.getDate() &&
                made.getUTCMonth() === today.getMonth() &&
                made.getUTCFullYear() === today.getFullYear() ? "Today" : "Earlier";
            if (group !== lastGroup) {
                const label = document.createElement("p");
                label.textContent = lastGroup = group;
                list.appendChild(label);
            }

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
        heading.textContent = "What are we studying today?";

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
            heading.textContent = "What are we studying today?";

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
            heading.textContent = "What are we studying today?";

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


// Voice input: record, convert to WAV, transcribe
const micButton = document.getElementById("micButton");
let recorder = null;

async function toWav(blob) {
    const context = new AudioContext({ sampleRate: 16000 });
    const audio = await context.decodeAudioData(await blob.arrayBuffer());
    await context.close();
    const samples = audio.getChannelData(0);
    const view = new DataView(new ArrayBuffer(44 + samples.length * 2));
    const text = (at, s) => [...s].forEach((c, i) => view.setUint8(at + i, c.charCodeAt(0)));
    text(0, "RIFF"); view.setUint32(4, 36 + samples.length * 2, true);
    text(8, "WAVEfmt "); view.setUint32(16, 16, true);
    view.setUint16(20, 1, true); view.setUint16(22, 1, true);
    view.setUint32(24, 16000, true); view.setUint32(28, 32000, true);
    view.setUint16(32, 2, true); view.setUint16(34, 16, true);
    text(36, "data"); view.setUint32(40, samples.length * 2, true);
    samples.forEach((s, i) =>
        view.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s)) * 32767, true));
    return new Blob([view], { type: "audio/wav" });
}

micButton.addEventListener("click", async () => {
    const status = document.getElementById("uploadStatus");
    if (recorder && recorder.state === "recording") {
        recorder.stop();
        return;
    }
    let stream;
    try {
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (error) {
        status.textContent = "Allow microphone access to use voice input.";
        return;
    }
    const parts = [];
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = (event) => parts.push(event.data);
    recorder.onstop = async () => {
        clearTimeout(limit);
        stream.getTracks().forEach((track) => track.stop());
        micButton.classList.remove("recording");
        status.textContent = "Transcribing...";
        try {
            const form = new FormData();
            form.append("audio", await toWav(new Blob(parts)), "voice.wav");
            const response = await fetch("/transcribe", { method: "POST", body: form });
            const data = await response.json();
            if (data.text) document.getElementById("message").value = data.text;
            status.textContent = data.error || (data.text ? "" : "No speech heard.");
        } catch (error) {
            status.textContent = "Voice input failed.";
        }
    };
    recorder.start();
    const active = recorder;
    const limit = setTimeout(() => active.state === "recording" && active.stop(), 120000);
    micButton.classList.add("recording");
    status.textContent = "Recording... click the mic again to stop.";
});


// Diagrams: draw ```mermaid blocks found in AI messages
if (window.mermaid) {
    mermaid.initialize({ startOnLoad: false, securityLevel: "strict", theme: "dark" });
    let diagramCount = 0;

    async function drawDiagrams(box) {
        const parts = box.textContent.split(/```mermaid\s*([\s\S]*?)```/);
        if (parts.length < 2) return;

        // Odd positions are diagram code, even positions are normal text.
        const nodes = parts.map((part, i) => {
            if (i % 2 === 0) return document.createTextNode(part);
            const holder = document.createElement("div");
            holder.style.cssText = "white-space:pre-wrap;overflow-x:auto";
            holder.textContent = part;
            return holder;
        });
        box.replaceChildren(...nodes);

        for (let i = 1; i < nodes.length; i += 2) {
            const id = `diagram${++diagramCount}`;
            try {
                const { svg } = await mermaid.render(id, parts[i]);
                nodes[i].style.whiteSpace = "normal";
                nodes[i].innerHTML = svg;
            } catch (error) {
                document.getElementById("d" + id)?.remove(); // keep the code as text
            }
        }
        chatArea.scrollTop = chatArea.scrollHeight;
    }

    new MutationObserver(() => {
        chatArea.querySelectorAll(".ai-message .message-content").forEach(drawDiagrams);
    }).observe(chatArea, { childList: true, subtree: true });
}


// Interface: feature cards, typing animation, sidebar toggle
const cardTemplate = document.querySelector(".suggestions").cloneNode(true);

chatArea.addEventListener("click", (event) => {
    const card = event.target.closest("[data-prompt]");
    if (!card) return;
    messageInput.value = card.dataset.prompt;
    messageInput.focus();
});

new MutationObserver(() => {
    const welcome = chatArea.querySelector(".welcome");
    if (welcome && chatArea.querySelector(".message")) welcome.remove();
    else if (welcome && !welcome.querySelector(".suggestions")) {
        welcome.appendChild(cardTemplate.cloneNode(true));
    }
    chatArea.querySelectorAll(".ai-message .message-content").forEach((box) =>
        box.classList.toggle("typing", box.textContent === "Thinking..."));
}).observe(chatArea, { childList: true, subtree: true });

document.getElementById("menuButton").addEventListener("click", () =>
    document.querySelector(".app-container").classList.toggle("toggled"));

// Return to the login page when the session has ended
const plainFetch = window.fetch;
window.fetch = async (...args) => {
    const response = await plainFetch(...args);
    if (response.status === 401) location.href = "/login";
    return response;
};
