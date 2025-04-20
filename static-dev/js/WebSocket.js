const socket = new WebSocket('ws://' + window.location.host + '/ws/chat/');

// Generating anonId
function getOrCreateAnonymousId() {
    let anonId = localStorage.getItem('anon_id');
    if (!anonId) {
        anonId = self.crypto.randomUUID();
        localStorage.setItem('anon_id', anonId);
    }

    // Set a cookie too so Django can read it from HTTP request
    document.cookie = `anon_id=${anonId}; path=/; max-age=31536000`; // 1 year
}

getOrCreateAnonymousId();


// When the WebSocket connection is opened
socket.onopen = function () {
    // Send the initial message (if any, like the user's fullname)
    const messageData = {
        message: "Hello, Admin!"
    };
    socket.send(JSON.stringify(messageData));
};

// When a message is received
socket.onmessage = function (e) {
    const data = JSON.parse(e.data);
    // Handle incoming message (display it in the chat)
    console.log('New message:', data.message);
};

// Set the anon_id in cookies (received from backend) when first connecting
socket.onmessage = function (e) {
    const data = JSON.parse(e.data);
    if (data.type === 'set_cookie') {
        document.cookie = `anon_id=${data.anon_id}; path=/;`;
    }
};

// Send a new message
function sendMessage(message) {
    socket.send(JSON.stringify({
        message: message
    }));
}

// Close the socket when done
function closeConnection() {
    socket.close();
}