
const API_BASE = "https://3ess3jka91.execute-api.ap-south-1.amazonaws.com/prod";
let people = [];
let results = {};

let savedData = {
    people: [],
    checkins: [],
    alerts: []
};


// Get priority CSS class
function priorityClass(priority) {
    const value = (priority || "normal").toLowerCase();

    if (value === "normal") return "normal";
    if (value === "caution") return "caution";

    return "high";
}


// Load dashboard data
async function loadDashboard() {
    const container = document.getElementById("peopleContainer");

    container.innerHTML = "<p>Loading saved records...</p>";

    try {
        const response = await fetch(`${API_BASE}/data`);

        if (!response.ok) {
            throw new Error("Unable to load saved records");
        }

        savedData = await response.json();

        // Prevent undefined data errors
        savedData.people = savedData.people || [];
        savedData.checkins = savedData.checkins || [];
        savedData.alerts = savedData.alerts || [];

        people = savedData.people;

        renderDashboard();

    } catch (error) {
        container.innerHTML =
            `<p>Dashboard error: ${error.message}</p>`;
    }
}


// Render dashboard
function renderDashboard() {
    const container = document.getElementById("peopleContainer");

    container.innerHTML = people.map(person => {

        const latestCheckin = [...savedData.checkins]
            .reverse()
            .find(item => item.person_id === person.person_id);

        const analysis = latestCheckin?.analysis;

        return `
            <div class="person-card">

                <h3>${person.name}</h3>

                <p>Age: ${person.age ?? "Not provided"}</p>

                <p>Location: ${person.location ?? "Not provided"}</p>

                <p>
                    Latest check-in:
                    <strong>
                        ${latestCheckin?.status ?? "No records"}
                    </strong>
                </p>

                ${
                    analysis?.weather &&
                    analysis?.environmental_risk &&
                    analysis?.attention
                    ? `
                        <p>
                            Temperature:
                            ${analysis.weather.temperature}°C
                        </p>

                        <p>
                            Weather:
                            ${analysis.weather.weather}
                        </p>

                        <p>
                            Environmental attention:
                            ${analysis.environmental_risk.level}
                        </p>

                        <p>
                            Priority:
                            <span class="status ${priorityClass(analysis.attention.priority)}">
                                ${analysis.attention.priority}
                            </span>
                        </p>

                        <p>${analysis.attention.reason}</p>
                    `
                    : `
                        <p>
                            Priority:
                            ${analysis?.attention?.priority ?? "Not analyzed"}
                        </p>

                        <p>
                            No complete weather analysis available yet.
                        </p>
                    `
                }

                <!-- Analyze Button -->
                <button
                    class="analyze-btn"
                    data-id="${person.person_id}">
                    Analyze Again
                </button>

                <!-- NEW CHECK-IN BUTTONS -->
                <div class="checkin-actions">

                    <button
                        class="completed-btn"
                        data-id="${person.person_id}">
                        Completed
                    </button>

                    <button
                        class="missed-btn"
                        data-id="${person.person_id}">
                        Missed
                    </button>

                    <button
                        class="help-btn"
                        data-id="${person.person_id}">
                        Help
                    </button>

                </div>

                <p id="message-${person.person_id}"></p>

            </div>
        `;

    }).join("");


    // Analyze Again event listener
    container.querySelectorAll(".analyze-btn").forEach(button => {

        button.addEventListener("click", () => {
            analyzePerson(button.dataset.id);
        });

    });


    // Completed check-in event listener
    container.querySelectorAll(".completed-btn").forEach(button => {

        button.addEventListener("click", () => {
            recordCheckin(button.dataset.id, "completed");
        });

    });


    // Missed check-in event listener
    container.querySelectorAll(".missed-btn").forEach(button => {

        button.addEventListener("click", () => {
            recordCheckin(button.dataset.id, "missed");
        });

    });


    // Help check-in event listener
    container.querySelectorAll(".help-btn").forEach(button => {

        button.addEventListener("click", () => {
            recordCheckin(button.dataset.id, "help");
        });

    });


    updateStats();
    renderAlerts();
}


// Analyze person without recording a check-in
async function analyzePerson(personId) {

    const person = people.find(
        item => item.person_id === personId
    );

    const message = document.getElementById(`message-${personId}`);

    if (!person) return;

    message.textContent = "Analyzing...";

    try {

        const response = await fetch(`${API_BASE}/analyze`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                person_id: person.person_id,
                person_name: person.name,
                age: person.age,
                location: person.location,
                latitude: person.latitude,
                longitude: person.longitude,
                checkin_status: getLatestStatus(person.person_id),
                record_checkin: false
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed");
        }

        await loadDashboard();

    } catch (error) {

        message.textContent = "Error: " + error.message;

    }
}


// Get latest check-in status
function getLatestStatus(personId) {

    const latest = [...savedData.checkins]
        .reverse()
        .find(item => item.person_id === personId);

    return latest?.status || "pending";
}


// NEW: Record actual check-in
async function recordCheckin(personId, status) {

    const person = people.find(
        item => item.person_id === personId
    );

    if (!person) return;

    try {

        const response = await fetch(`${API_BASE}/checkin`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                person_id: person.person_id,
                person_name: person.name,
                age: person.age,
                location: person.location,
                latitude: person.latitude,
                longitude: person.longitude,
                checkin_status: status

            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Check-in failed");
        }

        alert(`${person.name}: ${status} recorded successfully`);

        await loadDashboard();

    } catch (error) {

        alert("Error: " + error.message);

    }
}


// Update dashboard statistics
function updateStats() {

    document.getElementById("totalPeople").textContent =
        people.length;

    document.getElementById("completedCheckins").textContent =
        savedData.checkins.filter(
            item => item.status === "completed"
        ).length;

    document.getElementById("missedCheckins").textContent =
        savedData.checkins.filter(
            item => item.status === "missed"
        ).length;

    document.getElementById("activeAlerts").textContent =
    savedData.alerts.filter(alert => alert.status === "Active").length;
}


// Render alerts

function renderAlerts() {

    const container = document.getElementById("alertsContainer");

    if (!container) return;

    if (savedData.alerts.length === 0) {
        container.innerHTML = "<p>No alerts available.</p>";
        return;
    }

    container.innerHTML = [...savedData.alerts]
        .reverse()
        .map(alert => {

            const person = people.find(
                item => item.person_id === alert.person_id
            );

            let actionButtons = "";

            if (alert.status === "Active") {
                actionButtons = `
                    <button class="acknowledge-btn"
                        data-id="${alert.alert_id}">
                        Acknowledge
                    </button>

                    <button class="resolve-btn"
                        data-id="${alert.alert_id}">
                        Resolve
                    </button>
                `;
            } 
            else if (alert.status === "Acknowledged") {
                actionButtons = `
                    <button class="resolve-btn"
                        data-id="${alert.alert_id}">
                        Resolve
                    </button>
                `;
            }

            return `
                <div class="alert-item urgent">

                    <strong>
                        ${person?.name ?? alert.person_id}
                    </strong>

                    <p>Priority: ${alert.priority}</p>

                    <p>${alert.reason ?? "No reason provided"}</p>

                    <p>Status: <strong>${alert.status}</strong></p>

                    <small>${alert.timestamp}</small>

                    <div class="alert-actions">
                        ${actionButtons}
                    </div>

                </div>
            `;

        }).join("");

    // Acknowledge buttons
    container.querySelectorAll(".acknowledge-btn").forEach(button => {

        button.addEventListener("click", () => {
            updateAlertStatus(button.dataset.id, "Acknowledged");
        });

    });

    // Resolve buttons
    container.querySelectorAll(".resolve-btn").forEach(button => {

        button.addEventListener("click", () => {
            updateAlertStatus(button.dataset.id, "Resolved");
        });

    });
}


// Update alert status through backend
async function updateAlertStatus(alertId, status) {

    try {

        const response = await fetch(`${API_BASE}/alert-status`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                alert_id: alertId,
                status: status
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to update alert");
        }

        alert(`Alert ${alertId} updated to ${status}`);

        await loadDashboard();

    } catch (error) {

        console.error("Alert update failed:", error);
        alert(error.message);

    }
}



// Initial dashboard loading
loadDashboard();
