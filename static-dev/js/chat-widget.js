(function () {
    const widget = document.getElementById("chatWidget");
    if (!widget) return;

    const i18n = JSON.parse(document.getElementById("chatI18n").textContent);
    const el = {
        panel: document.getElementById("chatPanel"),
        openBtn: document.getElementById("chatOpenBtn"),
        closeBtn: document.getElementById("chatCloseBtn"),
        badge: document.getElementById("chatUnreadBadge"),
        statusDot: document.getElementById("chatStatusDot"),
        statusText: document.getElementById("chatStatusText"),
        queueNote: document.getElementById("chatQueueNote"),
        body: document.getElementById("chatBody"),
        messages: document.getElementById("chatMessages"),
        typing: document.getElementById("chatTyping"),
        nameForm: document.getElementById("chatNameForm"),
        nameInput: document.getElementById("chatNameInput"),
        nameError: document.getElementById("chatNameError"),
        composer: document.getElementById("chatComposer"),
        input: document.getElementById("chatInput"),
    };

    const state = {
        token: localStorage.getItem("chat_token"),
        fullname: localStorage.getItem("chat_name"),
        socket: null,
        session: null,
        adminsOnline: false,
        unread: 0,
        open: false,
        reconnectDelay: 1000,
        heartbeat: null,
        typingTimer: null,
        typingSent: false,
        adminTypingTimer: null,
    };

    function escapeHtml(text) {
        return text.replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
    }

    function formatTime(iso) {
        const d = new Date(iso);
        return d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
    }

    function scrollToBottom() {
        el.body.scrollTop = el.body.scrollHeight;
    }

    function renderMessage(message) {
        const div = document.createElement("div");
        if (message.sender === "system") {
            div.className = "self-center text-xs text-gray-500 bg-gray-200 rounded-full px-3 py-1 my-1";
            div.textContent = message.text;
        } else {
            const mine = message.sender === "visitor";
            div.className = "flex flex-col max-w-[85%] rounded-2xl px-3.5 py-2 text-sm shadow-sm " +
                (mine ? "self-end bg-red-500 text-white rounded-br-sm" : "self-start bg-white text-gray-900 border border-gray-200 rounded-bl-sm");
            const author = mine ? "" : `<span class="text-[11px] font-semibold text-gray-500">${escapeHtml(message.admin || i18n.admin)}</span>`;
            div.innerHTML = `${author}<span class="whitespace-pre-wrap break-words">${escapeHtml(message.text)}</span>` +
                `<span class="text-[10px] opacity-70 self-end">${formatTime(message.created)}</span>`;
        }
        el.messages.appendChild(div);
    }

    function setStatus(color, text) {
        el.statusDot.className = `w-2 h-2 rounded-full ${color}`;
        el.statusText.textContent = text;
    }

    function setNote(text) {
        el.queueNote.textContent = text || "";
        el.queueNote.classList.toggle("hidden", !text);
    }

    function renderStatus() {
        const s = state.session;
        if (!s) {
            setStatus("bg-gray-400", i18n.connecting);
            return;
        }
        if (s.status === "active" && s.admin) {
            const online = s.admin.online;
            setStatus(online ? "bg-green-400" : "bg-red-400", `${s.admin.name} · ${online ? i18n.online : i18n.offline}`);
            setNote("");
        } else if (s.status === "waiting") {
            if (state.adminsOnline) {
                setStatus("bg-amber-400", `${i18n.queued} ${s.queue_position || 1}`);
                setNote(i18n.queuedNote);
            } else {
                setStatus("bg-red-400", i18n.adminOffline);
                setNote(i18n.offlineNote);
            }
        } else {
            setStatus(state.adminsOnline ? "bg-green-400" : "bg-red-400", state.adminsOnline ? i18n.adminOnline : i18n.adminOffline);
            setNote(s.status === "closed" ? i18n.closed : (state.adminsOnline ? "" : i18n.offlineNote));
        }
    }

    function showAdminTyping(isTyping) {
        clearTimeout(state.adminTypingTimer);
        const name = state.session && state.session.admin ? state.session.admin.name : i18n.admin;
        el.typing.textContent = `${name} ${i18n.typing}`;
        el.typing.classList.toggle("hidden", !isTyping);
        if (isTyping) {
            state.adminTypingTimer = setTimeout(() => el.typing.classList.add("hidden"), 4000);
            scrollToBottom();
        }
    }

    function setUnread(count) {
        state.unread = count;
        el.badge.textContent = count > 9 ? "9+" : String(count);
        el.badge.classList.toggle("hidden", count === 0);
    }

    const isDesktop = () => window.matchMedia("(min-width: 768px)").matches;

    function autoGrow(textarea) {
        textarea.style.height = "auto";
        textarea.style.height = Math.min(textarea.scrollHeight, 128) + "px";
    }

    function focusInput() {
        if (!isDesktop()) return;
        (state.token ? el.input : el.nameInput).focus();
    }

    function openPanel() {
        state.open = true;
        el.panel.classList.remove("hidden");
        el.panel.classList.add("flex");
        el.openBtn.classList.add("hidden");
        document.body.classList.toggle("overflow-hidden", !isDesktop());
        setUnread(0);
        focusInput();
        scrollToBottom();
    }

    function closePanel() {
        state.open = false;
        el.panel.classList.add("hidden");
        el.panel.classList.remove("flex");
        el.openBtn.classList.remove("hidden");
        document.body.classList.remove("overflow-hidden");
    }

    function showComposer() {
        el.nameForm.classList.add("hidden");
        el.composer.classList.remove("hidden");
        el.composer.classList.add("flex");
    }

    async function startSession(fullname) {
        const response = await fetch(widget.dataset.startUrl, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({fullname: fullname || state.fullname || "", token: state.token || ""}),
        });
        if (!response.ok) {
            localStorage.removeItem("chat_token");
            state.token = null;
            return false;
        }
        const data = await response.json();
        state.token = data.token;
        state.fullname = data.fullname;
        localStorage.setItem("chat_token", data.token);
        localStorage.setItem("chat_name", data.fullname);
        return true;
    }

    function send(payload) {
        if (state.socket && state.socket.readyState === WebSocket.OPEN) {
            state.socket.send(JSON.stringify(payload));
        }
    }

    function connect() {
        const protocol = window.location.protocol === "https:" ? "wss" : "ws";
        const socket = new WebSocket(`${protocol}://${window.location.host}/ws/chat/visitor/${state.token}/`);
        state.socket = socket;

        socket.onopen = () => {
            state.reconnectDelay = 1000;
            clearInterval(state.heartbeat);
            state.heartbeat = setInterval(() => send({type: "heartbeat"}), 20000);
        };

        socket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === "init") {
                state.session = data.session;
                state.adminsOnline = data.admins_online;
                el.messages.innerHTML = "";
                data.messages.forEach(renderMessage);
                renderStatus();
                scrollToBottom();
            } else if (data.type === "session") {
                state.session = data.session;
                renderStatus();
            } else if (data.type === "presence") {
                state.adminsOnline = data.admins_online;
                state.session = data.session;
                renderStatus();
            } else if (data.type === "message") {
                renderMessage(data.message);
                if (data.message.sender === "admin") {
                    showAdminTyping(false);
                    if (!state.open) setUnread(state.unread + 1);
                }
                scrollToBottom();
            } else if (data.type === "typing") {
                showAdminTyping(data.is_typing);
            }
        };

        socket.onclose = (event) => {
            clearInterval(state.heartbeat);
            if (event.code === 4404) {
                localStorage.removeItem("chat_token");
                state.token = null;
                el.composer.classList.add("hidden");
                el.nameForm.classList.remove("hidden");
                return;
            }
            setStatus("bg-gray-400", i18n.reconnecting);
            setTimeout(connect, state.reconnectDelay);
            state.reconnectDelay = Math.min(state.reconnectDelay * 2, 15000);
        };
    }

    function sendMessage() {
        const text = el.input.value.trim();
        if (!text) return;
        send({type: "message", text: text});
        el.input.value = "";
        autoGrow(el.input);
        stopTyping();
    }

    function stopTyping() {
        clearTimeout(state.typingTimer);
        if (state.typingSent) {
            state.typingSent = false;
            send({type: "typing", is_typing: false});
        }
    }

    el.openBtn.addEventListener("click", openPanel);
    el.closeBtn.addEventListener("click", closePanel);
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && state.open) closePanel();
    });

    el.nameForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const name = el.nameInput.value.trim();
        if (name.length < 3) {
            el.nameError.classList.remove("hidden");
            return;
        }
        el.nameError.classList.add("hidden");
        if (await startSession(name)) {
            showComposer();
            connect();
            focusInput();
        }
    });

    el.composer.addEventListener("submit", (event) => {
        event.preventDefault();
        sendMessage();
    });

    el.input.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey && isDesktop()) {
            event.preventDefault();
            sendMessage();
        }
    });

    el.input.addEventListener("input", () => {
        autoGrow(el.input);
        if (!state.typingSent) {
            state.typingSent = true;
            send({type: "typing", is_typing: true});
        }
        clearTimeout(state.typingTimer);
        state.typingTimer = setTimeout(stopTyping, 2000);
    });

    if (state.token) {
        startSession().then((ok) => {
            if (ok) {
                showComposer();
                connect();
            }
        });
    }
})();
