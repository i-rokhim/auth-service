// Yang sudah login langsung diarahkan ke profil.
Auth.redirectIfLoggedIn();

const form = document.getElementById('register-form');
const formError = document.getElementById('form-error');
const button = form.querySelector('button');
const fields = ['name', 'email', 'password'];

function clearErrors() {
  formError.textContent = '';
  fields.forEach((field) => {
    document.getElementById(`error-${field}`).textContent = '';
  });
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  clearErrors();
  button.disabled = true;

  const result = await Api.request('/auth/register/', {
    method: 'POST',
    body: {
      name: form.elements.name.value,
      email: form.elements.email.value,
      password: form.elements.password.value,
    },
    auth: false,
  });

  if (result.ok) {
    window.location.replace('index.html?registered=1');
    return;
  }

  // 400: pesan ditampilkan di bawah field yang salah. Selain itu (misalnya
  // 429 atau gangguan jaringan), pesan ditampilkan di atas tombol.
  const data = result.data || {};
  let shownUnderField = false;
  fields.forEach((field) => {
    if (Array.isArray(data[field])) {
      document.getElementById(`error-${field}`).textContent = data[field].join(' ');
      shownUnderField = true;
    }
  });
  if (!shownUnderField) {
    formError.textContent = data.detail || 'Terjadi kesalahan. Coba lagi.';
  }
  button.disabled = false;
});