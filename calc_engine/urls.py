from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('download/<uuid:job_id>/<str:file_type>/', views.download_file, name='download_file'),
]
