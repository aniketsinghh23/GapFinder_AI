const API_BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '');
const TOKEN_STORAGE_KEY = 'gf_auth_token';

function getStoredToken() {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY) || '';
  } catch {
    return '';
  }
}

function setStoredToken(token) {
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      window.localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage errors in restricted browser contexts
  }
}

function getHeaders(extra = {}) {
  const token = getStoredToken();
  return token
    ? { Authorization: `Bearer ${token}`, ...extra }
    : { ...extra };
}

async function requestJson(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: getHeaders(options.headers || {}),
    credentials: 'include',
  });
  if (!res.ok) {
    if (res.status === 401 && path === '/auth/me') {
      setStoredToken('');
    }
    throw new Error(await res.text());
  }
  const data = await res.json();
  if (path === '/auth/logout') {
    setStoredToken('');
  } else if (data && typeof data.token === 'string') {
    setStoredToken(data.token);
  }
  return data;
}

export function apiGet(path) {
  return requestJson(path, { method: 'GET' });
}

export function apiPost(path, body = {}) {
  return requestJson(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export function apiPatch(path, body = {}) {
  return requestJson(path, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export function apiDelete(path) {
  return requestJson(path, { method: 'DELETE' });
}

export function apiUpload(path, formData) {
  return requestJson(path, {
    method: 'POST',
    body: formData,
  });
}

export async function streamExplain(query, subject, onChunk) {
  const res = await fetch(`${API_BASE}/study/explain`, {
    method: 'POST',
    headers: getHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ query, subject }),
    credentials: 'include',
  });
  if (!res.ok || !res.body) throw new Error('Streaming failed');

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let full = '';
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    const chunk = decoder.decode(value, { stream: true });
    full += chunk;
    onChunk(full);
  }
  return full;
}
