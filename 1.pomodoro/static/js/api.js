async function startTimerRequest(duration = 1500) {
  const response = await fetch('/api/timer/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ user_id: 'default-user', duration }),
  });
  return response.json();
}

async function pauseTimerRequest(sessionId) {
  const response = await fetch('/api/timer/pause', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId }),
  });
  return response.json();
}

async function stopTimerRequest(sessionId) {
  const response = await fetch('/api/timer/stop', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId }),
  });
  return response.json();
}
