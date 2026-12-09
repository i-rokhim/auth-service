// Yang sudah login langsung diarahkan ke profil.
Auth.redirectIfLoggedIn();

const form = document.getElementById('login-form');
const formError = document.getElementById('form-error');
const notice = document.getElementById('notice');
const button = form.querySelector('button');

// Pesan dari halaman Daftar dan halaman Ganti password.
const query = new URLSearchParams(window.location.search);
if (query.get('registered')) {
  notice.textContent = 'Akun berhasil dibuat. Silakan masuk.';
} else if (query.get('changed')) {
  notice.textContent = 'Password berhasil diganti. Silakan masuk dengan password baru.';
}

function firstMessage(data) {
  if (data && data.detail) {
    return data.detail;
  }
  const messages = data ? Object.values(data).flat() : [];
  return messages.length ? String(messages[0]) : 'Terjadi kesalahan. Coba lagi.';
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  formError.textContent = '';
  button.disabled = true;

  const result = await Api.request('/auth/login/', {
    method: 'POST',
    body: {
      email: form.elements.email.value,
      password: form.elements.password.value,
    },
    auth: false,
  });

  if (result.ok) {
    Auth.saveSession(result.data);
    Auth.redirectToHome();
    return;
  }

  formError.textContent = firstMessage(result.data);
  button.disabled = false;
});