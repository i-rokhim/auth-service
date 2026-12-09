const form = document.getElementById('forgot-form');
const notice = document.getElementById('notice');
const formError = document.getElementById('form-error');
const button = form.querySelector('button');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  notice.textContent = '';
  formError.textContent = '';
  button.disabled = true;

  const result = await Api.request('/auth/password/reset/request/', {
    method: 'POST',
    body: { email: form.elements.email.value },
    auth: false,
  });

  if (result.ok) {
    form.reset();
    // Pesan yang sama untuk email terdaftar maupun tidak, seperti respons server.
    notice.textContent = 'Jika email terdaftar, tautan untuk mengatur ulang password sudah dikirim. Silakan periksa kotak masuk Anda.';
  } else {
    formError.textContent = Api.firstMessage(result.data);
  }
  button.disabled = false;
});