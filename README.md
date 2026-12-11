# SecureNotes - veb-tizimlarda ma'lumotlar xavfsizligi (kurs loyihasi)

Django asosidagi namunaviy ilova: ro'yxatdan o'tish, kirish, shaxsiy yozuvlar.

## O'rnatish (Windows / Linux / macOS)

    python -m venv .venv
    # Windows:   .venv\Scripts\activate
    # Linux/Mac: source .venv/bin/activate
    pip install -r requirements.txt
    python manage.py makemigrations accounts notes
    python manage.py migrate
    python manage.py createsuperuser      # ixtiyoriy (admin panel uchun)
    python manage.py runserver

Brauzerda oching: http://127.0.0.1:8000/

## Testlarni ishga tushirish

    python manage.py test -v 2

## Ishlab chiqarish (HTTPS) rejimi

    DJANGO_DEBUG=0 DJANGO_SECRET_KEY="uzun-tasodifiy-kalit" DJANGO_ALLOWED_HOSTS="example.uz" python manage.py check --deploy
