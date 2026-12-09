// Halaman ini butuh login.
Auth.requireLogin();

const form = document.getElementById('change-form');
const notice = document.getElementById('notice');
const formError = document.getElementById('form-error');
const repeatError = document.getElementById('repeat-password-error');
const button = form.querySelector('button');
const fieldErrors = {
  old_password: document.getElementById('old-password-error'),
  new_password: document.getElementById('new-password-error'),
};

function clearMessages() {
  notice.textContent = '';
  formError.textContent = '';
  repeatError.textContent = '';
  Object.values(fieldErrors).forEach((element) => {
    element.textContent = '';
  });
}

// Pesan dari server ditampilkan apa adanya: yang menyangkut satu kolom
// di bawah kolomnya, selebihnya di atas tombol.
function showErrors(data) {
  let shown = false;
  Object.entries(fieldErrors).forEach(([name, element]) => {
    if (data && Array.isArray(data[name])) {
      element.textContent = data[name].join(' ');
      shown = true;
    }
  });
  if (!shown) {
    formError.textContent = Api.firstMessage(data);
  }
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
  const result = await Api.request('/auth/password/change/', {
    method: 'POST',
    body: {
      old_password: form.elements.old_password.value,
      new_password: newPassword,
    },
  });

  if (result.ok) {
    // Semua sesi lama sudah dicabut di server. Hapus sesi di browser,
    // lalu arahkan ke Masuk untuk login dengan password baru.
    Auth.clear();
    window.location.replace('index.html?changed=1');
    return;
  }
  showErrors(result.data);
  button.disabled = false;
});