const nameForm = document.getElementById('name-form');
const nameInput = document.getElementById('name');
const formError = document.getElementById('form-error');
const notice = document.getElementById('notice');
const saveButton = nameForm.querySelector('button');

// Semua data pengguna dipasang lewat textContent dan value, bukan innerHTML.
function showProfile(user) {
  document.getElementById('user-email').textContent = user.email;
  document.getElementById('user-role').textContent = user.role;
  document.getElementById('user-name').textContent = user.name;
  nameInput.value = user.name;
}

async function loadProfile() {
  const result = await Api.request('/auth/profile/');
  if (result.ok) {
    Auth.setUser(result.data);
    showProfile(result.data);
  } else {
    formError.textContent = Api.firstMessage(result.data);
  }
}

if (Auth.requireLogin()) {
  // Data dari login tampil lebih dulu, lalu diganti data terbaru dari server.
  const saved = Auth.getUser();
  if (saved) {
    showProfile(saved);
  }
  loadProfile();
}

nameForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  formError.textContent = '';
  notice.textContent = '';
  saveButton.disabled = true;

  const result = await Api.request('/auth/profile/', {
    method: 'PATCH',
    body: { name: nameInput.value },
  });

  if (result.ok) {
    Auth.setUser(result.data);
    showProfile(result.data);
    notice.textContent = 'Nama berhasil diperbarui.';
  } else {
    formError.textContent = Api.firstMessage(result.data);
  }
  saveButton.disabled = false;
});

document.getElementById('logout-button').addEventListener('click', async (event) => {
  event.target.disabled = true;
  // Cabut refresh token di server, lalu hapus sesi di browser. Sesi di
  // browser tetap dihapus walau permintaan gagal, supaya pengguna benar-benar
  // keluar dari sisi frontend.
  await Api.request('/auth/logout/', {
    method: 'POST',
    body: { refresh: Auth.getRefresh() },
  });
  Auth.clear();
  Auth.redirectToLogin();
});