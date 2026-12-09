// uid dan token berasal dari tautan di email.
const params = new URLSearchParams(window.location.search);
const uid = params.get('uid');
const token = params.get('token');

const form = document.getElementById('reset-form');
const notice = document.getElementById('notice');
const linkError = document.getElementById('link-error');
const newError = document.getElementById('new-password-error');
const repeatError = document.getElementById('repeat-password-error');
const button = form.querySelector('button');

function clearMessages() {
  notice.textContent = '';
  linkError.textContent = '';
  newError.textContent = '';
  repeatError.textContent = '';
}

if (!uid || !token) {
  form.hidden = true;
  linkError.textContent = 'Tautan tidak lengkap. Minta tautan baru di bawah.';
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  clearMessages();

  // Pengecekan "ulangi password" hanya di frontend, tidak dikirim ke server.
  const newPassword = form.elements.new_password.value;
  if (newPassword !== form.elements.repeat_password.value) {
    repeatError.textContent = 'Password baru dan ulangannya tidak sama.';
    return;
  }

  button.disabled = true;
  const result = await Api.request('/auth/password/reset/confirm/', {
    method: 'POST',
    body: { uid, token, new_password: newPassword },
    auth: false,
  });

  if (result.ok) {
    // Semua sesi lama sudah dicabut di server. Sisa sesi di browser ini
    // dihapus juga, supaya halaman Masuk tidak mengira pengguna masih masuk.
    Auth.clear();
    form.hidden = true;
    notice.textContent = 'Password berhasil diatur ulang. Silakan masuk dengan password baru.';
    return;
  }

  // Pesan dari server ditampilkan apa adanya.
  if (result.data && Array.isArray(result.data.new_password)) {
    newError.textContent = result.data.new_password.join(' ');
  } else {
    linkError.textContent = Api.firstMessage(result.data);
  }
  button.disabled = false;
});