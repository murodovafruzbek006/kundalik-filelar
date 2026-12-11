import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import get_valid_filename
from django.views.decorators.http import require_POST

from .forms import UserFileForm
from .models import UserFile


@login_required
def file_list(request):
    """
    Fayllar ro'yxati va qidiruv (sarlavha yoki fayl nomi bo'yicha).
    SQL Injection himoyasi: ORM so'rovni parametrlaydi.
    Avtorizatsiya: faqat joriy foydalanuvchining fayllari (owner=request.user).
    """
    q = request.GET.get("q", "").strip()[:100]
    files = UserFile.objects.filter(owner=request.user)
    if q:
        files = files.filter(Q(title__icontains=q) | Q(original_name__icontains=q))
    return render(request, "notes/file_list.html", {"files": files, "q": q})


@login_required
def file_upload(request):
    form = UserFileForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.owner = request.user  # egasi klientdan emas, sessiyadan olinadi
        uploaded = form.cleaned_data["file"]
        obj.original_name = get_valid_filename(os.path.basename(uploaded.name))[:200]
        obj.size = uploaded.size
        obj.save()
        messages.success(request, "Fayl yuklandi.")
        return redirect("notes:list")
    return render(request, "notes/file_form.html", {"form": form})


@login_required
def file_download(request, pk):
    """
    Fayl to'g'ridan-to'g'ri URL orqali berilmaydi (MEDIA_URL yo'q).
    Faqat egasi, shu view orqali, 'attachment' sifatida yuklab oladi:
    brauzer faylni sahifada ochib, ichidagi kodni bajarmaydi.
    """
    obj = get_object_or_404(UserFile, pk=pk, owner=request.user)  # IDOR himoyasi
    return FileResponse(obj.file.open("rb"), as_attachment=True, filename=obj.original_name)


@login_required
@require_POST
def file_delete(request, pk):
    obj = get_object_or_404(UserFile, pk=pk, owner=request.user)
    obj.file.delete(save=False)  # diskdagi faylni ham o'chiramiz
    obj.delete()
    messages.info(request, "Fayl o'chirildi.")
    return redirect("notes:list")
