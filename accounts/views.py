from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .utils import is_locked, record_attempt


def register_view(request):
    if request.user.is_authenticated:
        return redirect("notes:list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)  # login() sessiya identifikatorini yangilaydi (session fixation himoyasi)
        messages.success(request, "Ro'yxatdan muvaffaqiyatli o'tdingiz!")
        return redirect("notes:list")
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("notes:list")

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == "POST":
        username = request.POST.get("username", "").strip()[:150]

        # 1) Brute-force himoyasi: bloklangan bo'lsa parol tekshirilmaydi ham
        if is_locked(username):
            messages.error(
                request, "Juda ko'p xato urinish. Iltimos, 15 daqiqadan so'ng qayta urinib ko'ring."
            )
            return render(request, "accounts/login.html", {"form": AuthenticationForm(request)})

        # 2) Parolni tekshirish (Argon2 xeshi bilan solishtiriladi)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            record_attempt(request, username, successful=True)

            # 3) Open Redirect himoyasi: faqat o'z saytimizga yo'naltiramiz
            next_url = request.POST.get("next") or request.GET.get("next", "")
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect("notes:list")

        # Xato: foydalanuvchi yoki parol qaysi biri noto'g'riligini ochib bermaymiz
        record_attempt(request, username, successful=False)

    return render(request, "accounts/login.html", {"form": form})


@require_POST  # logout faqat POST (CSRF tokeni bilan) orqali bajariladi
def logout_view(request):
    logout(request)  # sessiya ma'lumotlari serverda ham o'chiriladi
    messages.info(request, "Tizimdan chiqdingiz.")
    return redirect("accounts:login")
