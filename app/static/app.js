const uploadForm = document.getElementById("upload-form");
const chatForm = document.getElementById("chat-form");

async function loadDocuments() {
  const list = document.getElementById("document-list");

  try {
    const response = await fetch("/api/documents");
    const docs = await response.json();

    list.innerHTML = "";

    if (!docs.length) {
      list.innerHTML = "<li>No PDFs uploaded yet.</li>";
      return;
    }

    docs.forEach(doc => {
      const item = document.createElement("li");

const name = document.createElement("span");
name.textContent = doc.filename;
const deleteButton = document.createElement("button");
deleteButton.textContent = "Delete";

deleteButton.addEventListener("click", async () => {

    if (!confirm(`Delete ${doc.filename}?`)) return;

    const response = await fetch(`/api/documents/${doc.id}`, {
        method: "DELETE"
    });

    const result = await response.json();

    if (!response.ok) {
        alert(result.detail || "Delete failed");
        return;
    }

    loadDocuments();
});

item.appendChild(name);
item.appendChild(deleteButton);

list.appendChild(item);
    });

  } catch {
    list.textContent = "Could not load documents.";
  }
}


uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const file = document.getElementById("pdf-file").files[0];
  const status = document.getElementById("upload-status");

  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  status.textContent = "Reading PDF, creating chunks and embeddings...";

  try {
    const response = await fetch("/api/documents/upload", {
      method: "POST",
      body: formData
    });

    const result = await response.json();

    if (!response.ok) throw new Error(result.detail || "Upload failed");

    status.textContent = `Success: ${result.filename} processed into ${result.chunk_count} chunks.`;

    uploadForm.reset();
    loadDocuments();

  } catch (error) {
    status.textContent = error.message;
  }
});


chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const question = document.getElementById("question").value.trim();
  const status = document.getElementById("chat-status");
  const answerBox = document.getElementById("answer");

  status.textContent = "Searching document chunks and generating an answer...";
  answerBox.textContent = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question})
    });

    const result = await response.json();

    if (!response.ok) throw new Error(result.detail || "Question failed");

    status.textContent = "Answer generated";
    answerBox.textContent = result.answer;

  } catch (error) {
    status.textContent = error.message;
  }
});


loadDocuments();