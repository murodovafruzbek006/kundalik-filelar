import os
import zipfile

import bleach
from django import forms

from .models import UserFile

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_SIZE = 5 * 1024 * 1024            # 5 MB
MAX_UNZIPPED = 100 * 1024 * 1024      # zip-bomb himoyasi: ochilgan hajm 100 MB dan oshmasin


class UserFileForm(forms.ModelForm):
    class Meta:
        model = UserFile
        fields = ("title", "file")
        labels = {"title": "Sarlavha", "file": "Fayl (PDF yoki DOCX, 5 MB gacha)"}

    def clean_title(self):
        # Sarlavhadagi barcha HTML teglar olib tashlanadi (XSS himoyasi)
        return bleach.clean(self.cleaned_data["title"], tags=[], strip=True).strip()

    def clean_file(self):
        f = self.cleaned_data["file"]
        name = os.path.basename(f.name)
        ext = os.path.splitext(name)[1].lower()

        # 1) Kengaytma oq ro'yxati
        if ext not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError("Faqat PDF yoki DOCX fayllar yuklash mumkin.")

        # 2) Hajm cheklovi
        if f.size > MAX_SIZE:
            raise forms.ValidationError("Fayl hajmi 5 MB dan oshmasligi kerak.")
        if f.size == 0:
            raise forms.ValidationError("Fayl bo'sh.")

        # 3) Haqiqiy tur: kengaytmaga emas, fayl ichidagi "magic bytes" ga ishonamiz
        f.seek(0)
        head = f.read(8)
        f.seek(0)
        if ext == ".pdf":
            if not head.startswith(b"%PDF-"):
                raise forms.ValidationError("Fayl mazmuni PDF formatiga mos emas.")
        else:  # .docx - ZIP arxiv, ichida word/document.xml bo'lishi shart
            ok = False
            if head.startswith(b"PK\x03\x04") and zipfile.is_zipfile(f):
                f.seek(0)
                try:
                    with zipfile.ZipFile(f) as z:
                        names = set(z.namelist())
                        total = sum(i.file_size for i in z.infolist())
                        ok = ("word/document.xml" in names
                              and "[Content_Types].xml" in names
                              and total <= MAX_UNZIPPED)
                except zipfile.BadZipFile:
                    ok = False
            f.seek(0)
            if not ok:
                raise forms.ValidationError("Fayl mazmuni DOCX formatiga mos emas.")
        return f
