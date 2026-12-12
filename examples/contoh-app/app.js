// Aplikasi contoh yang memakai Auth Service (T8.4).
// Pola yang sama dengan docs/panduan-integrasi.md.

const BASE_URL = 'https://auth-service-auth21.vercel.app/api/v1';
const ACCESS_KEY = 'contoh.access';
const REFRESH_KEY = 'contoh.refresh';

const loginSection = document.getElementById('login-section');
const welcomeSection = document.getElementById('welcome-section');
const loginForm = document.getElementById('login-form');
const formError = document.getElementById('form-error');
const status = document.getElementById('status');
const loginButton = loginForm.querySelector('button');
const logoutButton = document.getElementById('logout-button');

async function readBody(response) {
  const text = await response.text();
  if (!text) {
    return null;
  }
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

function firstMessage(data) {
  if (data && data.detail) {
    return data.detail;
  }
  const messages = data ? Object.values(data).flat() : [];
  return messages.length ? String(messages[0]) : 'Terjadi kesalahan. Coba lagi.';
}

// Tukar refresh token dengan access token baru.
async function renewAccess() {
  const refresh = localStorage.getItem(REFRESH_KEY);
  if (!refresh) {
    return false;
  }
  const response = await fetch(`${BASE_URL}/auth/token/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });
  if (!response.ok) {
    return false;
  }
  const data = await readBody(response);
  localStorage.setItem(ACCESS_KEY, data.access);
  return true;
}

// Panggil endpoint yang butuh login. Bila 401, tukar token sekali lalu ulangi.
async function callApi(path, options = {}) {
  const send = () =>
    fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${localStorage.getItem(ACCESS_KEY)}`,
      },
    });
  let response = await send();
  if (response.status === 401 && (await renewAccess())) {
    response = await send();
  }
  return response;
}

function clearSession() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

function showLogin() {
  welcomeSection.hidden = true;
  loginSection.hidden = false;
}

function showWelcome(user) {
  document.getElementById('user-email').textContent = user.email;
  document.getElementById('user-name').textContent = user.name;
  document.getElementById('user-role').textContent = user.role;
  status.textContent = 'Anda masuk lewat Auth Service.';
  loginSection.hidden = true;
  welcomeSection.hidden = false;
}

// Ambil data pengguna dari Auth Service. Bila token tidak sah, kembali ke Masuk.
async function loadProfile() {
  try {
    const response = await callApi('/auth/profile/');
    if (response.ok) {
      showWelcome(await readBody(response));
      return;
    }
  } catch {
    formError.textContent = 'Tidak bisa terhubung ke server.';
  }
  clearSession();
  showLogin();
}

loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  formError.textContent = '';
  loginButton.disabled = true;

  try {
    const response = await fetch(`${BASE_URL}/auth/login/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: loginForm.elements.email.value,
        password: loginForm.elements.password.value,
      }),
    });
    const data = await readBody(response);
    if (response.ok) {
      localStorage.setItem(ACCESS_KEY, data.access);
      localStorage.setItem(REFRESH_KEY, data.refresh);
      loginForm.reset();
      showWelcome(data.user);
    } else {
      formError.textContent = firstMessage(data);
    }
  } catch {
    formError.textContent = 'Tidak bisa terhubung ke server.';
  }
  loginButton.disabled = false;
});

// Keluar: cabut refresh token di server, lalu hapus token di browser.
logoutButton.addEventListener('click', async () => {
  logoutButton.disabled = true;
  try {
    await callApi('/auth/logout/', {
      method: 'POST',
      body: JSON.stringify({ refresh: localStorage.getItem(REFRESH_KEY) }),
    });
  } catch {
    // Token di browser tetap dihapus walau permintaan gagal.
  }
  clearSession();
  logoutButton.disabled = false;
  showLogin();
});

if (localStorage.getItem(REFRESH_KEY)) {
  loadProfile();
}