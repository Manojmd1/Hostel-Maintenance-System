// ================== SECTION NAVIGATION ==================
function showSection(id) {
    document.querySelectorAll(".section").forEach(sec => sec.classList.remove("active"));
    document.getElementById(id).classList.add("active");

    // Load complaints dynamically when user clicks "View Complaints"
    if (id === "view") {
        loadComplaints();
    }
}

// ================== REGISTER ==================
document.getElementById("registerForm")?.addEventListener("submit", async function (e) {
    e.preventDefault();

    const user = {
        name: document.getElementById("regName").value,
        room: document.getElementById("regRoom").value,
        contact: document.getElementById("regContact").value,
        email: document.getElementById("regEmail").value,
        password: document.getElementById("regPassword").value
    };

    try {
        const res = await fetch("/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(user)
        });

        const data = await res.json();
        document.getElementById("registerMsg").innerText = data.message;

        if (data.success) {
            showSection("login"); // switch to login after successful registration
        }
    } catch (err) {
        document.getElementById("registerMsg").innerText = "⚠️ Registration failed.";
        console.error(err);
    }
});

// ================== LOGIN ==================
document.getElementById("loginForm")?.addEventListener("submit", async function (e) {
    e.preventDefault();

    const credentials = {
        email: document.getElementById("loginEmail").value,
        password: document.getElementById("loginPassword").value
    };

    try {
        const res = await fetch("/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(credentials)
        });

        const data = await res.json();
        document.getElementById("loginMsg").innerText = data.message;

        if (data.success) {
            showSection("home");
        }
    } catch (err) {
        document.getElementById("loginMsg").innerText = "⚠️ Login failed.";
        console.error(err);
    }
});

// ================== LOGOUT ==================
async function logoutUser() {
    try {
        const res = await fetch("/logout");
        const data = await res.json();
        alert(data.message);
        showSection("login");
    } catch (err) {
        console.error("Logout failed", err);
    }
}

// ================== COMPLAINT FORM ==================
document.getElementById("complaintForm")?.addEventListener("submit", async function (e) {
    e.preventDefault();

    // Auto-fill complaint date = today
    const today = new Date().toISOString().split("T")[0];

    const complaint = {
        name: document.getElementById("name").value,
        room: document.getElementById("room").value,
        contact: document.getElementById("contact").value,
        issue: document.getElementById("issue_type").value,
        description: document.getElementById("description").value,
        complaint_date: today,
        delay_duration: "0 days", // default when submitting
        status: "Pending"
    };

    try {
        const res = await fetch("/api/add", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(complaint)
        });

        const data = await res.json();

        if (data.success) {
            document.getElementById("responseMsg").innerText = "✅ Complaint submitted successfully!";
            this.reset();

            if (document.getElementById("view").classList.contains("active")) {
                loadComplaints(); // refresh table if user is on "View Complaints"
            }
        } else {
            document.getElementById("responseMsg").innerText = "❌ Error: " + (data.error || data.message);
        }
    } catch (err) {
        document.getElementById("responseMsg").innerText = "⚠️ Failed to submit complaint.";
        console.error(err);
    }
});

// ================== VIEW COMPLAINTS ==================
async function loadComplaints() {
    const container = document.getElementById("complaintsList");
    container.innerHTML = "Loading...";

    try {
        const res = await fetch("/api/list");
        const complaints = await res.json();

        if (complaints.success === false) {
            container.innerHTML = `<p>⚠️ ${complaints.message}</p>`;
            return;
        }

        if (complaints.length === 0) {
            container.innerHTML = "<p>No complaints yet.</p>";
            return;
        }

        let html = `<table border="1" cellspacing="0" cellpadding="8">
                        <tr>
                            <th>Student</th>
                            <th>Room</th>
                            <th>Contact</th>
                            <th>Issue</th>
                            <th>Date</th>
                            <th>Delay</th>
                            <th>Description</th>
                            <th>Status</th>
                        </tr>`;

        complaints.forEach((c) => {
            html += `<tr>
                        <td>${c["Student Name"]}</td>
                        <td>${c["Room Number"]}</td>
                        <td>${c["Contact"]}</td>
                        <td>${c["Issue Type"]}</td>
                        <td>${c["Initial Complaint Date"]}</td>
                        <td>${c["Delay Duration"]}</td>
                        <td>${c["Description"]}</td>
                        <td>${c["Status"]}</td>
                    </tr>`;
        });

        html += "</table>";
        container.innerHTML = html;

    } catch (err) {
        container.innerHTML = "<p>⚠️ Failed to load complaints.</p>";
        console.error(err);
    }
}
