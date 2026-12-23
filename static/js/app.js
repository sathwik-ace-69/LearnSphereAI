let currentTopicId = null;

const pdfFile = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const questionInput = document.getElementById("question");
const sendBtn = document.getElementById("sendBtn");
const chatBox = document.getElementById("chatBox");

questionInput.disabled = true;
sendBtn.disabled = true;

function addMessage(message, type) {
    const div = document.createElement("div");
    div.className = `message ${type}`;
    div.textContent = message;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
    return div;
}

function addTutorResponse(data) {
    const wrapper = document.createElement("div");
    wrapper.className = "message bot";

    const answer = document.createElement("p");
    answer.textContent = data.answer || "No answer was returned.";
    wrapper.appendChild(answer);

    if (data.sources && data.sources.length) {
        const sources = document.createElement("small");
        sources.textContent = `Sources: Pages ${data.sources.join(", ")}`;
        wrapper.appendChild(sources);
    }

    if (Array.isArray(data.images)) {
        data.images.forEach((item) => {
            if (!item.url) return;
            const figure = document.createElement("figure");
            figure.className = "answer-image";
            const image = document.createElement("img");
            image.src = item.url;
            image.alt = item.title || "Relevant study diagram";
            image.loading = "lazy";
            const caption = document.createElement("figcaption");
            caption.textContent = item.title || "Related diagram";
            figure.append(image, caption);
            wrapper.appendChild(figure);
        });
    }

    chatBox.appendChild(wrapper);
    chatBox.scrollTop = chatBox.scrollHeight;
}

uploadBtn.addEventListener("click", async () => {
    const file = pdfFile.files[0];
    if (!file) {
        uploadStatus.textContent = "Please select a PDF first.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);
    uploadBtn.disabled = true;
    uploadStatus.textContent = "Uploading and processing PDF...";

    try {
        const response = await fetch("/upload", { method: "POST", body: formData });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Upload failed.");

        currentTopicId = data.topic_id;
        questionInput.disabled = false;
        sendBtn.disabled = false;
        uploadStatus.textContent = `Ready: ${data.filename} — ${data.chunks} chunks indexed.`;
        addMessage(`I've processed ${data.filename}. Ask me questions about this material.`, "bot");
    } catch (error) {
        uploadStatus.textContent = error.message;
    } finally {
        uploadBtn.disabled = false;
    }
});

async function sendQuestion() {
    const question = questionInput.value.trim();
    if (!question) return;
    if (!currentTopicId) {
        addMessage("Please upload a PDF before asking questions.", "bot");
        return;
    }

    addMessage(question, "user");
    questionInput.value = "";
    sendBtn.disabled = true;
    const thinking = addMessage("Thinking…", "bot");

    const formData = new FormData();
    formData.append("topic_id", currentTopicId);
    formData.append("question", question);

    try {
        const response = await fetch("/chat", { method: "POST", body: formData });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Unable to get an answer.");
        thinking.remove();
        addTutorResponse(data);
    } catch (error) {
        thinking.textContent = error.message;
    } finally {
        sendBtn.disabled = false;
    }
}

sendBtn.addEventListener("click", sendQuestion);
questionInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") sendQuestion();
});
