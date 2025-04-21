const ipAddress = localStorage.getItem("ip");
const fullName = localStorage.getItem("fullName");
const userDataForm = document.getElementById("userDataForm");
const userChatWindow = document.getElementById("userChatWindow");
const chatMessagesContainer = document.getElementById("chatMessagesContainer");
const sendMessageToSocketBtn = document.getElementById("sendMessageToSocketBtn");


function initiateSocketConnection() {

    // Stop websocket connection if no any ip or fullname saved in localstorage
    if (!ipAddress || !fullName) return;

    // Remove initial form for full name
    userDataForm.classList.add("hidden");
    userDataForm.classList.remove("block");

    // Show chat window after
    userChatWindow.classList.remove("hidden");
    userChatWindow.classList.add("block");

    const socketURL = "ws://" + window.location.host + "/ws/chat"
    const socket = new WebSocket(`${socketURL}/chat_${ipAddress}_${fullName}/`);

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

        if (prevMessages && prevMessages.length > 0) {
            prevMessages.forEach(message => {
                chatMessagesContainer.innerHTML += `
                    <div class="flex flex-row justify-${message.sender !== fullName ? 'start' : 'end'}">
                        <div class="rounded-xl bg-${message.sender !== fullName ? 'blue' : 'green'}-500 py-2 px-4 flex flex-col items-end">
                            <p class="text-sm font-sembold">${message.content}</p>
                            <span class="text-xs">${message.created}</span>
                        </div>
                    </div>
                `
            })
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
        }
    };
    
    // Send a new message
    function sendMessage(message) {
        socket.send(JSON.stringify({
            ip: ipAddress,
            fullName: fullName,
            message: message
        }));
    }
    
    // Close the socket when done
    function closeConnection() {
        socket.close();
    }
}

initiateSocketConnection()
