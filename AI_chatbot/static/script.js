function sendMessage() {
    const input = document.getElementById("userInput");
    const chatbox = document.getElementById("chatbox");

    let message = input.value.trim();
    if (message === "") return;

    // Show user message
    chatbox.innerHTML += `<p class="user"><b>You:</b> ${message}</p>`;
    chatbox.scrollTop = chatbox.scrollHeight;

    input.value = "";

    // Typing animation
    chatbox.innerHTML += `<p id="typingAnimation" class="bot">Bot is typing...</p>`;
    chatbox.scrollTop = chatbox.scrollHeight;

    // Send to Flask backend
    fetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ message: message })
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById("typingAnimation").remove();

        chatbox.innerHTML += `<p class="bot"><b>Bot:</b> ${data.reply}</p>`;
        chatbox.scrollTop = chatbox.scrollHeight;
    })
    .catch(error => {
        console.error("Error:", error);
        document.getElementById("typingAnimation").remove();
        chatbox.innerHTML += `<p class="bot"><b>Bot:</b> Error connecting to server.</p>`;
    });
}
