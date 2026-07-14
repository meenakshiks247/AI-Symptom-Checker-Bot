// ===============================
// AI Symptom Checker - script.js
// ===============================

// DOM Elements
const chatBox = document.getElementById("chatBox");
const input = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const typing = document.getElementById("typing");

const riskBadge = document.getElementById("riskBadge");
const conditionList = document.getElementById("conditionList");
const recommendation = document.getElementById("recommendation");

const newChatBtn = document.getElementById("newChatBtn");

// -------------------------------
// Session ID
// -------------------------------

let sessionId = localStorage.getItem("sessionId");

if (!sessionId) {

    sessionId = crypto.randomUUID();

    localStorage.setItem(
        "sessionId",
        sessionId
    );

}

// -------------------------------
// Add Message
// -------------------------------

function addMessage(message, sender) {

    const wrapper = document.createElement("div");

    wrapper.className = sender + "-message";

    const bubble = document.createElement("div");

    bubble.className = "bubble";

    bubble.innerText = message;

    wrapper.appendChild(bubble);

    chatBox.appendChild(wrapper);

    chatBox.scrollTop = chatBox.scrollHeight;

}

// -------------------------------
// Typing Indicator
// -------------------------------

function showTyping() {

    typing.style.display = "block";

}

function hideTyping() {

    typing.style.display = "none";

}

// -------------------------------
// Update Risk Badge
// -------------------------------

function updateRisk(risk) {

    riskBadge.className = "risk";

    switch (risk) {

        case "Low":

            riskBadge.classList.add("low");

            break;

        case "Medium":

            riskBadge.classList.add("medium");

            break;

        case "High":

            riskBadge.classList.add("high");

            break;

        case "Emergency":

            riskBadge.classList.add("emergency");

            break;

        default:

            riskBadge.classList.add("unknown");

    }

    riskBadge.innerText = risk;

}

// -------------------------------
// Update Conditions
// -------------------------------

function updateConditions(list) {

    conditionList.innerHTML = "";

    if (list.length === 0) {

        const li = document.createElement("li");

        li.innerText = "None";

        conditionList.appendChild(li);

        return;

    }

    list.forEach(condition => {

        const li = document.createElement("li");

        li.innerText = condition;

        conditionList.appendChild(li);

    });

}

// -------------------------------
// Recommendation
// -------------------------------

function updateRecommendation(text) {

    recommendation.innerText = text;

}

// -------------------------------
// Send Message
// -------------------------------

async function sendMessage(customMessage = null) {

    const message = customMessage || input.value.trim();

    if (message === "") return;

    addMessage(message, "user");

    input.value = "";

    showTyping();

    sendBtn.disabled = true;

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {

                "Content-Type": "application/json"

            },

            body: JSON.stringify({

                sessionId: sessionId,

                message: message

            })

        });

        const data = await response.json();

        hideTyping();

        sendBtn.disabled = false;

        if (data.sessionId) {

            sessionId = data.sessionId;

            localStorage.setItem(

                "sessionId",

                sessionId

            );

        }

        addMessage(

            data.reply,

            "bot"

        );

        updateRisk(

            data.risk

        );

        updateConditions(

            data.possible_conditions

        );

        updateRecommendation(

            data.recommendation

        );

    }

    catch (error) {

        console.log(error);

        hideTyping();

        sendBtn.disabled = false;

        addMessage(

            "Unable to connect to the server.",

            "bot"

        );

    }

}

// -------------------------------
// Send Button
// -------------------------------

sendBtn.addEventListener(

    "click",

    () => {

        sendMessage();

    }

);

// -------------------------------
// Enter Key
// -------------------------------

input.addEventListener(

    "keypress",

    function(event) {

        if (event.key === "Enter") {

            sendMessage();

        }

    }

);

// -------------------------------
// Symptom Buttons
// -------------------------------

const symptomButtons = document.querySelectorAll(".symptom-btn");

symptomButtons.forEach(button => {

    button.addEventListener(

        "click",

        () => {

            const symptom = button.innerText.replace(/[^\w\s]/gi, "").trim();

            sendMessage(

                "I have " + symptom

            );

        }

    );

});

// -------------------------------
// New Chat
// -------------------------------

newChatBtn.addEventListener(

    "click",

    () => {

        if (

            confirm(

                "Start a new conversation?"

            )

        ) {

            localStorage.removeItem(

                "sessionId"

            );

            sessionId = crypto.randomUUID();

            localStorage.setItem(

                "sessionId",

                sessionId

            );

            chatBox.innerHTML = "";

            addMessage(

                "Hello! Tell me about your symptoms.",

                "bot"

            );

            updateRisk("Unknown");

            updateConditions([]);

            updateRecommendation(

                "Start chatting to receive recommendations."

            );

        }

    }

);

// -------------------------------
// Initial Greeting
// -------------------------------

window.onload = () => {

    input.focus();

};