// Timer logic implemented with guidance from ChatGPT and GitHub Copilot autocomplete

// State variables
let isRunning = false;
let hasStarted = false;
let isFinished = false;
let isPaused = false;

// Main variables
let interval = null;
let sessionDuration = 25 * 60;
let timeLeft = sessionDuration;
let timerDisplay = document.getElementById('timer-display');
let startBtn = document.getElementById('start-button');
let pauseBtn = document.getElementById('pause-button');
let resetBtn = document.getElementById('reset-button');

// Start timer with specified minutes and seconds
function startTimer(minutes, seconds) {

    // Avoid starting if timer is already running
    if (isRunning) return;

    // If timer was paused, resume from where it left off
   
    isRunning = true;

    // Disable start button and enable pause/reset buttons
    startBtn.disabled = true;
    pauseBtn.disabled = false;
    resetBtn.disabled = false;

    // Calculate total session duration in seconds if starting fresh, otherwise use remaining time from pause
    if (!hasStarted) {
        minutes = Number(minutes.split(":")[0]);
        sessionDuration = minutes * 60 + seconds;
        timeLeft = sessionDuration;
    }
    interval = setInterval(() => {

        // When time runs out, stop the timer and reset state variables
        if (timeLeft <= 0) {
            clearInterval(interval);
            isRunning = false;
            timerDisplay.textContent = "00:00";
            isFinished = true;
            saveSessions();
            updateDailyCount();
            document.body.classList.remove("focus-mode");
            return;

        } 

        // Update timer display
        timeLeft--;
        const mins = Math.floor(timeLeft / 60);
        const secs = timeLeft % 60;
        timerDisplay.textContent = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }, 1000);

    // Hide start button and show resume button and add focus mode class to body
    startBtn.hidden = true;
    document.getElementById("resume-button").hidden = false;
    document.getElementById("resume-button").disabled = true;
    document.body.classList.add("focus-mode");

    hasStarted = true;
}

function pause() {

    // Avoid pausing if timer isn't running
    if (isRunning == false) return;

    // Clear interval and update state
    isPaused = true;
    startBtn.disabled = false;
    pauseBtn.disabled = true;
    if (interval !== null) {
        clearInterval(interval);
        console.log("Timer paused with", timeLeft, "seconds left");
        interval = timeLeft;
        console.log("Interval set to", interval);
    }
    isRunning = false;

    document.getElementById("resume-button").disabled = false;

    
    // Remove focus mode class from body
    document.body.classList.remove("focus-mode");
}

// Resume timer when resume button is clicked
function resume(e) {

    if (!isPaused) return;

    console.log(interval);

    startTimer(0, interval);
    console.log("Resuming timer with", interval, "seconds left");

    isPaused = false;

}

function reset() {
    clearInterval(interval);

    // Reset display and remove focus mode class from body
    startBtn.hidden = false;
    startBtn.value = "25";
    timerDisplay.textContent = "25:00";
    document.getElementById("resume-button").hidden = true;
    pauseBtn.disabled = true;
    resetBtn.disabled = true;
    document.body.classList.remove("focus-mode");

    // Change the state back to initial values
    isRunning = false;
    isPaused = false;
    hasStarted = false;
    isFinished = false;
}

// Set timer to preset value when preset button is clicked
function setTimer(preset) {
    if (isRunning) return;

    timerDisplay.textContent = preset;
    startBtn.value = preset;
}

function saveSessions() {
    const sessions = JSON.parse(localStorage.getItem("focusSessions")) || [];
    sessions.push(new Date().toISOString());
    localStorage.setItem("focusSessions", JSON.stringify(sessions));
}

function getDailyCount() {
    const sessions = JSON.parse(localStorage.getItem("focusSessions")) || [];
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    return sessions.filter(date => {
        const d = new Date(date);
        return d >= today && d < new Date(today.getTime() + 24 * 60 * 60 * 1000);
    })
}

function updateDailyCount() {
    const count = getDailyCount();
    if (count.length === 0) {
        document.getElementById("dailyCount").textContent = "No sessions completed";
        return;
    }

    document.getElementById("dailyCount").textContent = count.length;
}

document.addEventListener("DOMContentLoaded", async function (e) {
    updateDailyCount();
})