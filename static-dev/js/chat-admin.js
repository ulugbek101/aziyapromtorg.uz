(function () {
    const root = document.getElementById("adminChat");
    if (!root) return;

    const i18n = JSON.parse(document.getElementById("chatAdminI18n").textContent);
    const baseTitle = document.title;
    const el = {
        connDot: document.getElementById("chatConnDot"),
        connText: document.getElementById("chatConnText"),
        adminsOnline: document.getElementById("chatAdminsOnline"),
        activeList: document.getElementById("chatActiveList"),
        activeEmpty: document.getElementById("chatActiveEmpty"),
        activeCount: document.getElementById("chatActiveCount"),
        queueList: document.getElementById("chatQueueList"),
        queueEmpty: document.getElementById("chatQueueEmpty"),
        queueCount: document.getElementById("chatQueueCount"),
        closedList: document.getElementById("chatClosedList"),
        closedEmpty: document.getElementById("chatClosedEmpty"),
        placeholder: document.getElementById("chatPlaceholder"),
        pane: document.getElementById("chatPane"),
        paneName: document.getElementById("chatPaneName"),
        paneAvatar: document.getElementById("chatPaneAvatar"),
        paneDot: document.getElementById("chatPaneDot"),
        paneStatus: document.getElementById("chatPaneStatus"),
        takeBtn: document.getElementById("chatTakeBtn"),
        closeBtn: document.getElementById("chatCloseBtn"),
        body: document.getElementById("chatPaneBody"),
        messages: document.getElementById("chatPaneMessages"),
        typing: document.getElementById("chatPaneTyping"),
        composer: document.getElementById("chatPaneComposer"),
        input: document.getElementById("chatPaneInput"),
        readonly: document.getElementById("chatPaneReadonly"),
        sidebar: document.getElementById("chatSidebar"),
        main: document.getElementById("chatMain"),
        backBtn: document.getElementById("chatBackBtn"),
    };

    const isDesktop = () => window.matchMedia("(min-width: 768px)").matches;

    function showMobileView(view) {
        el.sidebar.classList.toggle("hidden", view === "pane");
        el.main.classList.toggle("hidden", view !== "pane");
        el.main.classList.toggle("flex", view === "pane");
    }

    const state = {
        me: null,
        maxActive: 1,
        admins: [],
        sessions: new Map(),
        current: root.dataset.openToken || null,
        socket: null,
        reconnectDelay: 1000,
        heartbeat: null,
        typingTimer: null,
        typingSent: false,
        visitorTypingTimer: null,
    };

    function escapeHtml(text) {
        return String(text).replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
    }

    function formatTime(iso) {
        if (!iso) return "";
        const d = new Date(iso);
        const today = new Date();
        const sameDay = d.toDateString() === today.toDateString();
        return sameDay
            ? d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})
            : d.toLocaleDateString([], {day: "2-digit", month: "2-digit"}) + " " + d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
    }

    function send(payload) {
        if (state.socket && state.socket.readyState === WebSocket.OPEN) {
            state.socket.send(JSON.stringify(payload));
        }
    }

    function beep() {
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.frequency.value = 880;
            gain.gain.value = 0.05;
            osc.connect(gain).connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.15);
        } catch (e) {
            /* audio not available */
        }
    }

    function myActiveCount() {
        let n = 0;
        state.sessions.forEach((s) => {
            if (s.status === "active" && s.admin && s.admin.id === state.me.id) n += 1;
        });
        return n;
    }

    function totalUnread() {
        let n = 0;
        state.sessions.forEach((s) => {
            if (s.status !== "closed" && (!s.admin || s.admin.id === state.me.id)) n += s.unread || 0;
        });
        return n;
    }

    function updateTitle() {
        const n = totalUnread();
        document.title = n > 0 ? `(${n}) ${baseTitle}` : baseTitle;
    }

    function initials(name) {
        return String(name || "?").trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
    }

    function autoGrow(textarea) {
        textarea.style.height = "auto";
        textarea.style.height = Math.min(textarea.scrollHeight, 160) + "px";
    }

    function notify(title, body) {
        if (!("Notification" in window) || Notification.permission !== "granted" || document.hasFocus()) return;
        try {
            const n = new Notification(title, {body: body, icon: "/static/images/logo.png", tag: "aziya-chat"});
            n.onclick = () => { window.focus(); n.close(); };
        } catch (e) {
            /* notifications not available */
        }
    }

    function renderAdmins() {
        el.adminsOnline.innerHTML = state.admins.length
            ? state.admins.map((a) => `<span class="px-2 py-0.5 rounded-full bg-green-100 text-green-800 font-semibold">${escapeHtml(a.name)}</span>`).join("")
            : `<span class="text-gray-400">${i18n.nobody}</span>`;
    }

    function sessionItem(s) {
        const active = s.token === state.current;
        const unread = s.unread > 0 ? `<span class="min-w-5 h-5 px-1.5 rounded-full bg-red-500 text-white text-xs font-bold flex items-center justify-center">${s.unread}</span>` : "";
        const last = s.last_message ? escapeHtml(s.last_message.text).slice(0, 60) : "";
        const sub = s.status === "waiting"
            ? `${i18n.waiting} #${s.queue_position || ""}`
            : s.status === "active" && s.admin && s.admin.id !== state.me.id
                ? `${i18n.servedBy} ${escapeHtml(s.admin.name)}`
                : last;
        return `
            <button type="button" data-token="${s.token}"
                    class="flex flex-row items-center gap-3 px-4 py-3 text-left border-b border-gray-100 border-l-4 hover:bg-gray-50 transition ${active ? "bg-red-50 border-l-red-500" : "border-l-transparent"}">
                <span class="relative w-10 h-10 shrink-0 rounded-full bg-gray-900 text-white text-sm font-tektur font-bold flex items-center justify-center">${escapeHtml(initials(s.fullname))}
                    <span class="absolute -bottom-0.5 -right-0.5 w-3 h-3 rounded-full ring-2 ring-white ${s.visitor_online ? "bg-green-500" : "bg-gray-300"}"></span>
                </span>
                <span class="flex flex-col min-w-0 flex-1">
                    <span class="flex flex-row justify-between gap-2">
                        <span class="font-semibold text-sm truncate ${s.unread > 0 ? "text-gray-900" : "text-gray-700"}">${escapeHtml(s.fullname)}</span>
                        <span class="text-xs text-gray-400 shrink-0">${formatTime(s.last_message ? s.last_message.created : s.queued_at)}</span>
                    </span>
                    <span class="text-xs text-gray-500 truncate">${sub}</span>
                </span>
                ${unread}
            </button>`;
    }

    function renderLists() {
        const active = [], queue = [], closed = [];
        state.sessions.forEach((s) => {
            if (s.status === "active") active.push(s);
            else if (s.status === "waiting") queue.push(s);
            else if (s.status === "closed") closed.push(s);
        });
        const mine = active.filter((s) => s.admin && s.admin.id === state.me.id);
        const others = active.filter((s) => !(s.admin && s.admin.id === state.me.id));
        queue.sort((a, b) => (a.queued_at || "").localeCompare(b.queued_at || ""));
        closed.sort((a, b) => (b.last_message ? b.last_message.created : "").localeCompare(a.last_message ? a.last_message.created : ""));

        el.activeList.innerHTML = mine.concat(others).map(sessionItem).join("");
        el.activeEmpty.classList.toggle("hidden", active.length > 0);
        el.activeCount.textContent = mine.length ? `${mine.length}/${state.maxActive}` : "";
        el.queueList.innerHTML = queue.map(sessionItem).join("");
        el.queueEmpty.classList.toggle("hidden", queue.length > 0);
        el.queueCount.textContent = String(queue.length);
        el.queueCount.classList.toggle("hidden", queue.length === 0);
        el.queueCount.classList.toggle("flex", queue.length > 0);
        el.closedList.innerHTML = closed.slice(0, 30).map(sessionItem).join("");
        el.closedEmpty.classList.toggle("hidden", closed.length > 0);
        updateTitle();
    }

    function renderMessage(m) {
        const div = document.createElement("div");
        if (m.sender === "system") {
            div.className = "self-center text-xs text-gray-500 bg-gray-200 rounded-full px-3 py-1 my-1";
            div.textContent = m.text;
        } else {
            const mine = m.sender === "admin";
            div.className = "flex flex-col max-w-[75%] md:max-w-[65%] rounded-2xl px-3.5 py-2 text-sm shadow-sm " +
                (mine ? "self-end bg-red-500 text-white rounded-br-sm" : "self-start bg-white text-gray-900 border border-gray-200 rounded-bl-sm");
            const author = mine ? (m.admin || i18n.you) : i18n.visitor;
            div.innerHTML = `<span class="text-[11px] font-semibold ${mine ? "opacity-80" : "text-gray-500"}">${escapeHtml(author)}</span>` +
                `<span class="whitespace-pre-wrap break-words">${escapeHtml(m.text)}</span>` +
                `<span class="text-[10px] opacity-70 self-end">${formatTime(m.created)}</span>`;
        }
        el.messages.appendChild(div);
    }

    function scrollToBottom() {
        el.body.scrollTop = el.body.scrollHeight;
    }

    function renderPane() {
        const s = state.current ? state.sessions.get(state.current) : null;
        el.placeholder.classList.toggle("hidden", !!s);
        el.pane.classList.toggle("hidden", !s);
        el.pane.classList.toggle("flex", !!s);
        if (!s) return;

        el.paneName.textContent = s.fullname;
        el.paneAvatar.textContent = initials(s.fullname);
        el.paneDot.className = `w-2 h-2 rounded-full ${s.visitor_online ? "bg-green-500" : "bg-gray-400"}`;
        const presence = s.visitor_online ? i18n.online : i18n.offline;
        const stage = s.status === "waiting" ? ` · ${i18n.waiting} #${s.queue_position || ""}`
            : s.status === "active" && s.admin ? ` · ${i18n.servedBy} ${s.admin.name}`
                : s.status === "closed" ? ` · ${i18n.closed}` : "";
        el.paneStatus.textContent = presence + stage;

        const mine = s.status === "active" && s.admin && s.admin.id === state.me.id;
        el.closeBtn.classList.toggle("hidden", !mine);
        el.takeBtn.classList.toggle("hidden", s.status !== "waiting");
        el.composer.classList.toggle("hidden", !mine);
        el.composer.classList.toggle("flex", mine);

        let note = "";
        if (s.status === "waiting") note = myActiveCount() >= state.maxActive ? i18n.busy : i18n.readonlyQueue;
        else if (s.status === "active" && !mine) note = i18n.readonlyOther;
        else if (s.status === "closed") note = i18n.readonlyClosed;
        el.readonly.textContent = note;
        el.readonly.classList.toggle("hidden", !note);
        if (mine && isDesktop()) el.input.focus();
    }

    function openSession(token) {
        state.current = token;
        el.messages.innerHTML = "";
        el.typing.classList.add("hidden");
        const url = new URL(window.location);
        url.searchParams.set("token", token);
        window.history.replaceState({}, "", url);
        send({type: "open", token: token});
        showMobileView("pane");
        renderLists();
        renderPane();
    }

    function backToList() {
        state.current = null;
        const url = new URL(window.location);
        url.searchParams.delete("token");
        window.history.replaceState({}, "", url);
        showMobileView("list");
        renderLists();
        renderPane();
    }

    function upsert(session) {
        const prev = state.sessions.get(session.token);
        state.sessions.set(session.token, session);
        return prev;
    }

    function showVisitorTyping(isTyping) {
        clearTimeout(state.visitorTypingTimer);
        const s = state.sessions.get(state.current);
        el.typing.textContent = `${s ? s.fullname : i18n.visitor} ${i18n.typing}`;
        el.typing.classList.toggle("hidden", !isTyping);
        if (isTyping) {
            state.visitorTypingTimer = setTimeout(() => el.typing.classList.add("hidden"), 4000);
            scrollToBottom();
        }
    }

    function setConn(color, text) {
        el.connDot.className = `w-2 h-2 rounded-full ${color}`;
        el.connText.textContent = text;
    }

    function connect() {
        const protocol = window.location.protocol === "https:" ? "wss" : "ws";
        const socket = new WebSocket(`${protocol}://${window.location.host}/ws/chat/admin/`);
        state.socket = socket;

        socket.onopen = () => {
            state.reconnectDelay = 1000;
            setConn("bg-green-500", i18n.connected);
            clearInterval(state.heartbeat);
            state.heartbeat = setInterval(() => send({type: "heartbeat"}), 20000);
        };

        socket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === "init") {
                state.me = data.me;
                state.maxActive = data.max_active;
                state.admins = data.admins;
                state.sessions = new Map();
                data.active.concat(data.queue, data.closed).forEach((s) => state.sessions.set(s.token, s));
                renderAdmins();
                renderLists();
                if (state.current && state.sessions.has(state.current)) openSession(state.current);
                else renderPane();
            } else if (data.type === "presence") {
                state.admins = data.admins;
                renderAdmins();
                renderLists();
                renderPane();
            } else if (data.type === "session") {
                const prev = upsert(data.session);
                const s = data.session;
                const becameMine = s.status === "active" && s.admin && s.admin.id === state.me.id &&
                    !(prev && prev.status === "active" && prev.admin && prev.admin.id === state.me.id);
                if (becameMine) {
                    beep();
                    if (!state.current || !state.sessions.get(state.current) || state.sessions.get(state.current).status !== "active") {
                        openSession(s.token);
                        return;
                    }
                }
                if (s.token === state.current && data.messages) {
                    el.messages.innerHTML = "";
                    data.messages.forEach(renderMessage);
                    scrollToBottom();
                }
                renderLists();
                renderPane();
            } else if (data.type === "history") {
                upsert(data.session);
                if (data.token === state.current) {
                    el.messages.innerHTML = "";
                    data.messages.forEach(renderMessage);
                    scrollToBottom();
                }
                renderLists();
                renderPane();
            } else if (data.type === "message") {
                if (data.token === state.current) {
                    renderMessage(data.message);
                    showVisitorTyping(false);
                    scrollToBottom();
                    if (data.message.sender === "visitor") send({type: "read", token: data.token});
                }
                if (data.message.sender === "visitor" && (data.token !== state.current || !document.hasFocus())) {
                    beep();
                    const s = state.sessions.get(data.token);
                    notify(s ? s.fullname : i18n.visitor, data.message.text);
                }
            } else if (data.type === "typing") {
                if (data.token === state.current) showVisitorTyping(data.is_typing);
            }
        };

        socket.onclose = (event) => {
            clearInterval(state.heartbeat);
            if (event.code === 4403) {
                window.location.href = "/";
                return;
            }
            setConn("bg-red-500", i18n.reconnecting);
            setTimeout(connect, state.reconnectDelay);
            state.reconnectDelay = Math.min(state.reconnectDelay * 2, 15000);
        };
    }

    function stopTyping() {
        clearTimeout(state.typingTimer);
        if (state.typingSent) {
            state.typingSent = false;
            send({type: "typing", token: state.current, is_typing: false});
        }
    }

    function sendMessage() {
        const text = el.input.value.trim();
        if (!text || !state.current) return;
        send({type: "message", token: state.current, text: text});
        el.input.value = "";
        autoGrow(el.input);
        stopTyping();
    }

    root.addEventListener("click", (event) => {
        const item = event.target.closest("button[data-token]");
        if (item) openSession(item.dataset.token);
    });

    el.backBtn.addEventListener("click", backToList);
    el.takeBtn.addEventListener("click", () => send({type: "take", token: state.current}));
    el.closeBtn.addEventListener("click", () => send({type: "close", token: state.current}));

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
            send({type: "typing", token: state.current, is_typing: true});
        }
        clearTimeout(state.typingTimer);
        state.typingTimer = setTimeout(stopTyping, 2000);
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !isDesktop() && state.current) backToList();
    });

    root.addEventListener("click", () => {
        if ("Notification" in window && Notification.permission === "default") Notification.requestPermission();
    }, {once: true});

    connect();
})();
