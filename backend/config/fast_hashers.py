from django.contrib.auth.hashers import PBKDF2PasswordHasher


class FastPBKDF2PasswordHasher(PBKDF2PasswordHasher):
    """Hasher cepat khusus tes. JANGAN dipakai di production.

    Sama dengan hasher bawaan Django, tetapi hanya 1 putaran, sehingga membuat
    dan memeriksa password di tes hampir seketika. Dipasang oleh base.py hanya
    saat "manage.py test" berjalan.
    """

    iterations = 1
