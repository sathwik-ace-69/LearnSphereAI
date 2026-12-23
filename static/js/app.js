
let currentTopicId = null;

const pdfFile = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const questionInput = document.getElementById("question");
const sendBtn = document.getElementById("sendBtn");
const chatBox = document.getElementById("chatBox");

// Display messages
function addMessage(message, type) {
    const div = document.createElement("div");
    div.className = `message ${type}`;
    div.textContent = message;

    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Upload PDF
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
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        currentTopicId = data.topic_id;

        uploadStatus.textContent =
            `Successfully uploaded! ${data.chunks} text chunks created.`;

        addMessage(
            `I've processed ${data.filename}. Ask me questions about it!`,
            "bot"
        );

    } catch (error) {
        uploadStatus.textContent = error.message;
    } finally {
        uploadBtn.disabled = false;
    }
});

// Ask AI Tutor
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

    const formData = new FormData();
    formData.append("topic_id", currentTopicId);
    formData.append("question", question);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to get an answer.");
        }

        let answer = data.answer;

        if (data.sources?.length) {
            answer += `\n\nSources: Pages ${data.sources.join(", ")}`;
        }

        addMessage(answer, "bot");

    } catch (error) {
        addMessage(error.message, "bot");
    } finally {
        sendBtn.disabled = false;
    }
}

sendBtn.addEventListener("click", sendQuestion);

questionInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        sendQuestion();
    }
});
