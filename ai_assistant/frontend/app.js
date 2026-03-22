(function () {
  const STORAGE_KEY = "ai_assistant_session_id";

  const messagesEl = document.getElementById("messages");
  const inputEl = document.getElementById("input");
  const sendBtn = document.getElementById("send");
  const loadingEl = document.getElementById("loading");

  function getSessionId() {
    let id = localStorage.getItem(STORAGE_KEY);
    if (!id) {
      id = crypto.randomUUID ? crypto.randomUUID() : "session-" + Date.now();
      localStorage.setItem(STORAGE_KEY, id);
    }
    return id;
  }

  function appendMessage(role, content) {
    const div = document.createElement("div");
    div.className = "message " + role;
    const contentEl = document.createElement("div");
    contentEl.className = "content";
    contentEl.textContent = content;
    div.appendChild(contentEl);
    messagesEl.appendChild(div);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function setLoading(show) {
    loadingEl.classList.toggle("hidden", !show);
    if (show) {
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }
    sendBtn.disabled = show;
  }

  async function sendQuestion() {
    const question = inputEl.value.trim();
    if (!question) return;

    inputEl.value = "";
    appendMessage("user", question);
    setLoading(true);

    try {
      const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: question,
          session_id: getSessionId(),
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || "请求失败");
      }

      const data = await res.json();
      appendMessage("assistant", data.answer);

      if (data.session_id) {
        localStorage.setItem(STORAGE_KEY, data.session_id);
      }
    } catch (e) {
      appendMessage(
        "assistant",
        "抱歉，出了点问题：" + (e.message || "请稍后重试")
      );
    } finally {
      setLoading(false);
    }
  }

  sendBtn.addEventListener("click", sendQuestion);

  inputEl.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendQuestion();
    }
  });

  // 自动调整 textarea 高度
  inputEl.addEventListener("input", function () {
    this.style.height = "auto";
    this.style.height = Math.min(this.scrollHeight, 120) + "px";
  });
})();
