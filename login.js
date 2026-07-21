function switchTab(tab) {
    document.querySelectorAll('.tab, .form').forEach(el => {
        el.classList.remove('active');
    });
    document.getElementById(`${tab}Form`).classList.add('active');
    document.querySelector(`[onclick="switchTab('${tab}')"]`).classList.add('active');
}

// Registration
document.getElementById("registerForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("registerEmail").value;
    const password = document.getElementById("registerPassword").value;

    try {
        const response = await fetch("http://127.0.0.1:5001/register", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();
        if (response.ok) {
            localStorage.setItem("user_id", data.user_id);
            localStorage.setItem("userEmail", email);
            window.location.href = "script.html";
        } else {
            alert(data.error || "Registration failed");
        }
    } catch (error) {
        alert("Connection error");
    }
});

// Login
document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("loginEmail").value;
    const password = document.getElementById("loginPassword").value;

    try {
        const response = await fetch("http://127.0.0.1:5001/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();
        if (data.success) {
            localStorage.setItem("user_id", data.user_id);  // ✅ Store user ID
            localStorage.setItem("userEmail", email);
            window.location.href = "chatbot.html";  // ✅ Redirect to chatbot.html
        } else {
            alert(data.error || "Login failed");
        }
    } catch (error) {
        alert("Login failed");
    }
});
async function loginUser(event) {
    event.preventDefault();

    let formData = new FormData(event.target);
    let jsonData = Object.fromEntries(formData.entries());

    try {
        let response = await fetch("http://127.0.0.1:5001/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(jsonData),
        });

        let result = await response.json();
        console.log("DEBUG - Login Response:", result);

        if (result.success) {
            localStorage.setItem("user_id", result.user_id);  // ✅ Store user_id correctly
            localStorage.setItem("userEmail", jsonData.email); // ✅ Store email for profile fetching

            alert("Login successful!");
            window.location.href = "/chatbot.html";
        } else {
            alert("Login failed: " + result.error);
        }
    } catch (error) {
        console.error("Login Error:", error);
        alert("Login request failed.");
    }
}

// Auto-logout after 1 hour
setTimeout(() => {
    localStorage.clear();
    window.location.href = "login.html";
}, 3600000);