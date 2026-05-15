// Wait for the HTML page to load before running javascript
window.onload = function () {

    // 1. Get HTML elements from the page
    var sendBtn = document.getElementById("sendBtn");
    var userInput = document.getElementById("userInput");
    var chatContainer = document.getElementById("chatContainer");
    var loadingIndicator = document.getElementById("loadingIndicator");

    // 3. Setup Enter Key press
    userInput.onkeypress = function (event) {
        if (event.key === "Enter") {
            sendMessage();
        }
    };

    // Setup Send Button click
    sendBtn.onclick = function () {
        sendMessage();
    };

    // 4. Function for the suggestion buttons in UI
    window.sendSuggestion = function (text) {
        userInput.value = text;
        sendMessage();
    };

    // 5. Main function to send message to backend
    function sendMessage() {
        var text = userInput.value;

        // Don't send if text box is empty
        if (text == "") {
            return;
        }

        // Show User Message on screen
        showUserMessage(text);

        // Clear text input box
        userInput.value = "";

        // Show Loading Animation
        loadingIndicator.style.display = "block";

        // Scroll down to see new messages
        chatContainer.scrollTop = chatContainer.scrollHeight;

        // Send request to Flask Backend using Fetch API
        fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: text }) // Send message as JSON
        })
            .then(function (response) {
                // Convert received data to JSON
                return response.json();
            })
            .then(function (data) {
                // Hide Loading Animation
                loadingIndicator.style.display = "none";

                // Show Bot Answer on screen
                showBotMessage(data.response, data.role);
            })
            .catch(function (error) {
                console.log("Error:", error);

                // Hide loading and show error message
                loadingIndicator.style.display = "none";
                showBotMessage("Sorry, I am facing some connection issues.", "Campus Assistant");
            });
    }

    // 6. Helper Function to show user message in UI
    function showUserMessage(text) {
        var messageHTML = `
            <div class="message user-message">
                <div class="message-content">
                    <p>` + text + `</p>
                </div>
            </div>
        `;
        chatContainer.innerHTML = chatContainer.innerHTML + messageHTML;
        chatContainer.scrollTop = chatContainer.scrollHeight; // Scroll down
    }

    // 7. Helper Function to show bot message in UI
    function showBotMessage(text, role) {
        // Format text to handle newlines
        var formattedText = text.replace(/\n/g, '<br>');

        var messageHTML = `
            <div class="message bot-message">
                <div class="message-content glassmorphism">
                    <div class="role-badge"><i class="fa-solid fa-robot"></i> ` + role + `</div>
                    <p>` + formattedText + `</p>
                </div>
            </div>
        `;
        chatContainer.innerHTML = chatContainer.innerHTML + messageHTML;
        chatContainer.scrollTop = chatContainer.scrollHeight; // Scroll down
    }
};
