const timerDisplay = document.getElementById('timer-display');
const progressRing = document.getElementById('progress-ring');
const startBtn = document.getElementById('start-btn');
const resetBtn = document.getElementById('reset-btn');

const timer = new PomodoroTimer(1500);
let activeSessionId = null;

function render(seconds) {
  timerDisplay.textContent = timer.formatTime(seconds);
  const progress = Math.max(0, Math.min(100, (seconds / timer.initialDuration) * 100));
  progressRing.style.setProperty('--progress', progress.toString());
}

if (startBtn) {
  startBtn.addEventListener('click', async () => {
    if (!activeSessionId) {
      const session = await startTimerRequest(1500);
      activeSessionId = session.id;
    }
    startBtn.disabled = true;
    timer.start((seconds) => {
      render(seconds);
      if (seconds <= 0) {
        startBtn.disabled = false;
        activeSessionId = null;
      }
    });
  });
}

if (resetBtn) {
  resetBtn.addEventListener('click', async () => {
    if (activeSessionId) {
      await stopTimerRequest(activeSessionId);
      activeSessionId = null;
    }
    timer.stop();
    startBtn.disabled = false;
    render(timer.timeRemaining);
  });
}

render(timer.timeRemaining);
