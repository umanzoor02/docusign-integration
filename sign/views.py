from django.shortcuts import redirect,render
import os
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.http import HttpResponse
from .docusign_service import create_envelope_and_signing_url
from . forms import CustomUserForm,DocumentForm
from . models import Document

from django.http import FileResponse, HttpResponseNotFound
from .docusign_service import download_signed_document

def home(request):
    return render(request,'sign/base.html')


    
def register(request): 
    if request.method=='POST':
        form=CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form=CustomUserForm()
    return render(request,'sign/register.html',{'form':form})
        
def upload_document(request):
    user=request.user
    if request.method=='POST':
        form=DocumentForm(request.POST,request.FILES)
        if form.is_valid():
            doc=form.save(commit=False)
            doc.uploaded_by=user
            doc.save()
            return redirect('home')
    else:
        form=DocumentForm()
    return render(request,'sign/add_document.html',{'form':form})
    

def all_document(request):
    docs=Document.objects.all()
    return render(request,'sign/all.html',{'docs':docs})



def start_signing(request, document_id):
    user = request.user
    signer_name = user.username
    signer_email = user.email  

    # get document from DB
    document = Document.objects.get(id=document_id)
    file_path = document.file.path   

    # Now returns both url + envelope_id
    result = create_envelope_and_signing_url(document, signer_name, signer_email)

    # save envelope_id in DB
    document.envelope_id = result["envelope_id"]
    document.save()

    return redirect(result["url"])




def signing_return(request):
    envelope_id = request.GET.get("envelope_id")
    if not envelope_id:
        return HttpResponse("No envelope ID found.", status=400)

    # find document linked to this envelope
    document = get_object_or_404(Document, envelope_id=envelope_id)

    # define save path inside MEDIA_ROOT/signed_docs/
    signed_dir = os.path.join(settings.MEDIA_ROOT, "signed_docs")
    os.makedirs(signed_dir, exist_ok=True)

    file_path = os.path.join(signed_dir, f"signed_{envelope_id}.pdf")

    # download from DocuSign API
    saved_path = download_signed_document(envelope_id)

    # update document model
    document.signed_file.name = f"signed_docs/signed_{envelope_id}.pdf"
    document.is_signed = True
    document.save()

    # ✅ Render a success page instead of forcing file download
    return render(request, "sign/download_ready.html", {"document": document})



def download_signed(request, envelope_id):
    try:
        document = get_object_or_404(Document, envelope_id=envelope_id)

        signed_dir = os.path.join(settings.MEDIA_ROOT, "signed_docs")
        os.makedirs(signed_dir, exist_ok=True)

        file_path = os.path.join(signed_dir, f"signed_{envelope_id}.pdf")

        # fetch from DocuSign API
        saved_path = download_signed_document(envelope_id)


        # update DB if not already set
        if not document.signed_file:
            document.signed_file.name = f"signed_docs/signed_{envelope_id}.pdf"
            document.is_signed = True
            document.save()

        return FileResponse(open(saved_path, "rb"), as_attachment=True, filename="signed_document.pdf")

    except Exception as e:
        return HttpResponseNotFound(f"Error downloading document: {str(e)}")
