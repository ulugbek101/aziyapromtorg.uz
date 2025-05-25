// ------------------ Open and Close chat windows ------------------
const closeChatModalBtn = document.getElementById("closeChatModalBtn");
const openChatModalBtn = document.getElementById("openChatModalBtn");
const chatModal = document.getElementById("chatModal");
const initiateChatBtn = document.getElementById("initiateChatBtn");
const chatMemberFullNameError = document.getElementById("chatMemberFullNameError");
const chatModalPingEffect = document.getElementById("chatWindowPing");
const adminStatusContainerOnline = document.getElementById("adminStatusContainer1");
const adminStatusContainerOffline = document.getElementById("adminStatusContainer2");


function scrollUserChatToBottom() {
    const chatMessagesContainer = document.getElementById("chatMessagesContainer").parentElement;
    chatMessagesContainer.scrollTop = chatMessagesContainer.scrollHeight;
}

function handleCloseChatModal(e) {
    e.preventDefault();
    toggleChatMemberFullNameError(true);

    chatModal.classList.remove("block");
    chatModal.classList.add("hidden");

    chatModalPingEffect.classList.add("block");
    chatModalPingEffect.classList.remove("hidden");
}

function handleOpenChatModal(e) {
    e.preventDefault();
    chatModal.classList.remove("hidden");
    chatModal.classList.add("block");

    chatModalPingEffect.classList.remove("block");
    chatModalPingEffect.classList.add("hidden");

    scrollUserChatToBottom()
}

function handleCloseUserDataFormAndOpenChat() {
    const userDataForm = document.getElementById("userDataForm");
    const userChatWindow = document.getElementById("userChatWindow");

    userDataForm.classList.remove("flex");
    userDataForm.classList.add("hidden");

    userChatWindow.classList.remove("hidden");
    userChatWindow.classList.add("block");

}

closeChatModalBtn.addEventListener("click", handleCloseChatModal);
openChatModalBtn.addEventListener("click", handleOpenChatModal);
// ------------------------------------------------------------------


// Initiate chat member
function toggleChatMemberFullNameError(clearFullName = false) {
    const fullName = document.getElementById("chatMemberFullName");

    if (clearFullName) {
        fullName.value = "";
    }

    if (chatMemberFullNameError.classList.contains("hidden")) {
        chatMemberFullNameError.classList.remove("hidden");
        chatMemberFullNameError.classList.add("block");
        fullName.classList.remove("border-gray-800");
        fullName.classList.add("border-red-500");
    } else {
        chatMemberFullNameError.classList.remove("block");
        chatMemberFullNameError.classList.add("hidden");
        fullName.classList.remove("border-red-500");
        fullName.classList.add("border-gray-800");
    }
}

initiateChatBtn.addEventListener("click", (e) => {
    e.preventDefault();

    const fullName = document.getElementById("chatMemberFullName");

    if (fullName.value.trim().length < 3) {
        // Show error
        toggleChatMemberFullNameError();
    } else {
        if (chatMemberFullNameError.classList.contains("block")) {
            // Hide error
            toggleChatMemberFullNameError();
        }
        sendUserData(fullName.value)
    }
})

async function getUserIPAddress() {
    try {
        const response = await fetch('https://api.ipify.org?format=json');
        const data = await response.json();
        return data.ip;
    } catch (error) {
        console.log("Error while fetching IP address");
        return null
    }
}

async function sendUserData(fullName) {
    const ipAddress = await getUserIPAddress();
    const response = await fetch(`/chat/initiate-user?ip=${ipAddress}&fullName=${fullName}`)

    if (response.ok) {
        const data = await response.json()
        localStorage.setItem("ip", data.details.ip)
        localStorage.setItem("fullName", data.details.full_name)

        // Close user data form and start web socket connection
        handleCloseUserDataFormAndOpenChat()
        initiateSocketConnection();
    } else {
        console.log("Error while initiating user", response.json())
        window.location.reload()
    }
}


function initiateSocketConnection() {
    const ipAddress = localStorage.getItem("ip");
    const fullName = localStorage.getItem("fullName");
    const userDataForm = document.getElementById("userDataForm");
    const userChatWindow = document.getElementById("userChatWindow");
    const chatMessagesContainer = document.getElementById("chatMessagesContainer");
    const sendMessageToSocketBtn = document.getElementById("sendMessageToSocketBtn");

    // Stop websocket connection if no any ip or fullname saved in localstorage
    if (!ipAddress || !fullName) return;

    if (userDataForm.classList.contains("flex")) {
        // Remove initial form for full name if exists
        userDataForm.classList.add("hidden");
        userDataForm.classList.remove("flex");
    }

    if (userChatWindow.classList.contains("hidden")) {
        // Show chat window after if not already shown
        userChatWindow.classList.remove("hidden");
        userChatWindow.classList.add("block");
    }

    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
    const socketURL = protocol + "://" + window.location.host + "/ws/chat"
    const socket = new WebSocket(`${socketURL}/chat_${ipAddress}/`);

    sendMessageToSocketBtn.addEventListener("click", (e) => {
        const socketMessage = document.getElementById("socketMessage");

        if (socketMessage.value.trim().length > 0) {
            sendMessage(socketMessage.value)
        }
    })

    // When the WebSocket connection is opened
    socket.onopen = function (e) {
        console.log("Websocket connection is open");
    };


    // When a message is received
    socket.onmessage = function (e) {
        const data = JSON.parse(e.data);
        const prevMessages = data?.messages;
        const type = data?.type;

        if (type === 'initialConnection') {
            const adminStatus = data?.admin_status
            if (prevMessages && prevMessages.length > 0) {
                prevMessages.forEach(message => {
                    chatMessagesContainer.innerHTML += `
                        <div class="flex flex-row justify-${message.ip !== ipAddress ? 'start' : 'end'}">
                            <div class="rounded-xl bg-${message.ip !== ipAddress ? 'blue' : 'green'}-500 py-2 px-4 flex flex-col items-end">
                                <p class="text-sm font-sembold">${message.content}</p>
                                <span class="text-xs">${message.created}</span>
                            </div>
                        </div>
                    `
                })
            }
            changeAdminStatus(adminStatus)
        }

        if (type === "chat_message") {

            chatMessagesContainer.innerHTML += `
                <div class="flex flex-row justify-${data.sender !== fullName ? 'start' : 'end'}">
                    <div class="rounded-xl bg-${data.sender !== fullName ? 'blue' : 'green'}-500 py-2 px-4 flex flex-col items-end">
                        <p class="text-sm font-sembold">${data.message}</p>
                        <span class="text-xs">${data.created}</span>
                    </div>
                </div>
            `
            scrollUserChatToBottom()
        }

        // Listen for admin's online/offline status
        if (data?.type === "admin_status") {
            const adminStatus = data?.status;
            changeAdminStatus(adminStatus);
        }
    };

    function changeAdminStatus(adminStatus) {
        if (adminStatus === "online") {
            adminStatusContainerOnline.classList.remove("hidden");
            adminStatusContainerOffline.classList.add("hidden");
        } else if (adminStatus === "offline") {
            adminStatusContainerOnline.classList.add("hidden");
            adminStatusContainerOffline.classList.remove("hidden");
        }
    }

    // Send a new message
    function sendMessage(message) {
        socket.send(JSON.stringify({
            ip: ipAddress,
            fullName: fullName,
            message: message
        }));
        document.getElementById("socketMessage").value = "";
    }

    // Close the socket when done
    function closeConnection() {
        socket.close();
    }
}

initiateSocketConnection()
