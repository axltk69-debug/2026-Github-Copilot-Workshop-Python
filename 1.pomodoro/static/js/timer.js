class PomodoroTimer {
  constructor(duration = 1500) {
    this.initialDuration = duration;
    this.timeRemaining = duration;
    this.intervalId = null;
  }

  start(onTick) {
    this.stop();
    this.intervalId = setInterval(() => {
      this.timeRemaining -= 1;
      if (typeof onTick === 'function') {
        onTick(this.timeRemaining);
      }
      if (this.timeRemaining <= 0) {
        this.stop();
      }
    }, 1000);
  }

  pause() {
    if (this.intervalId) {
      clearInterval(this.intervalId);
      this.intervalId = null;
    }
  }

  stop() {
    if (this.intervalId) {
      clearInterval(this.intervalId);
      this.intervalId = null;
    }
    this.timeRemaining = this.initialDuration;
  }

  formatTime(seconds) {
    const min = Math.floor(seconds / 60);
    const sec = seconds % 60;
    return `${String(min).padStart(2, '0')}:${String(sec).padStart(2, '0')}`;
  }
}
