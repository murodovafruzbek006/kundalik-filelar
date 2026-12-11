from django.urls import path
from . import views

app_name = "notes"

urlpatterns = [
    path("", views.file_list, name="list"),
    path("files/upload/", views.file_upload, name="upload"),
    path("files/<int:pk>/download/", views.file_download, name="download"),
    path("files/<int:pk>/delete/", views.file_delete, name="delete"),
]
