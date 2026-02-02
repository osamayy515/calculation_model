from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponse, Http404
import os
from .models import CalculationJob
from .forms import UploadForm
from .logic import process_calculation

def home(request):
    jobs = CalculationJob.objects.all().order_by('-created_at')
    
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            job = form.save()
            # Trigger calculation synchronously for PoC
            # In production, use Celery
            process_calculation(job.id)
            return redirect('home')
    else:
        form = UploadForm()

    return render(request, 'home.html', {'jobs': jobs, 'form': form})

def download_file(request, job_id, file_type):
    try:
        job = CalculationJob.objects.get(id=job_id)
        if file_type == 'input':
            file_path = job.input_file.path
            filename = os.path.basename(file_path)
        elif file_type == 'output':
            if job.output_file:
                file_path = job.output_file.path
                filename = os.path.basename(file_path)
            else:
                raise Http404("Output file not found")
        else:
             raise Http404("Invalid file type")

        if os.path.exists(file_path):
            with open(file_path, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline; filename=' + filename
                return response
        raise Http404
    except CalculationJob.DoesNotExist:
        raise Http404
