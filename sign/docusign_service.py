import base64
from docusign_esign import ApiClient, EnvelopesApi, EnvelopeDefinition, Document, Signer, SignHere, Tabs, Recipients, RecipientViewRequest
from django.conf import settings
import os
# 1. Get JWT Access Token
def get_api_client():
    api_client = ApiClient()
    api_client.host = settings.DOCUSIGN["base_path"]

    with open(settings.DOCUSIGN["private_key_path"], "rb") as key_file:
        private_key_bytes = key_file.read()

    integration_key = settings.DOCUSIGN["integration_key"]
    user_id = settings.DOCUSIGN["user_id"]
    oauth_host_name = "account-d.docusign.com"

    # Correct function signature
    results = api_client.request_jwt_user_token(
        integration_key,
        user_id,
        oauth_host_name,
        private_key_bytes,
        3600,
        ["signature", "impersonation"]
    )

    access_token = results.access_token
    api_client.set_default_header("Authorization", f"Bearer {access_token}")
    return api_client



# 2. Create Envelope + Signing URL
def create_envelope_and_signing_url(document, signer_name, signer_email):
    api_client = get_api_client()
    account_id = settings.DOCUSIGN["account_id"]

    # Document setup (read the uploaded file from MEDIA_ROOT)
    file_path = document.file.path
    with open(file_path, "rb") as f:
        doc_base64 = base64.b64encode(f.read()).decode("utf-8")

    docusign_doc = Document(
        document_base64=doc_base64,
        name="Uploaded Document",
        file_extension="pdf",
        document_id="1"
    )

    # 👇 Use the "sign_at" field from your Document model
    sign_here = SignHere(
        anchor_string=document.sign_at or "/sign_here/",  # fallback if empty
        anchor_units="pixels",
        anchor_x_offset="10",
        anchor_y_offset="20"
    )

    signer = Signer(
        email=signer_email,
        name=signer_name,
        recipient_id="1",
        client_user_id="1234"   # must match RecipientViewRequest
    )
    signer.tabs = Tabs(sign_here_tabs=[sign_here])

    envelope_definition = EnvelopeDefinition(
        email_subject="Please Sign this Document",
        documents=[docusign_doc],
        recipients=Recipients(signers=[signer]),
        status="sent"
    )

    envelopes_api = EnvelopesApi(api_client)
    envelope = envelopes_api.create_envelope(account_id, envelope_definition=envelope_definition)

    # 🔑 Save envelope_id into our Document model
    document.envelope_id = envelope.envelope_id
    document.save()

    # Return URL with envelope_id appended
    return_url = f"{settings.DOCUSIGN['return_url']}?envelope_id={envelope.envelope_id}"

    view_request = RecipientViewRequest(
        authentication_method="none",
        client_user_id="1234",
        recipient_id="1",
        return_url=return_url,
        user_name=signer_name,
        email=signer_email
    )
    print("Created Envelope ID:", envelope.envelope_id)

    results = envelopes_api.create_recipient_view(
        account_id, envelope.envelope_id, recipient_view_request=view_request
    )

    return {
        "url": results.url,
        "envelope_id": envelope.envelope_id
    }


def download_signed_document(envelope_id):
    from .models import Document  # import here to avoid circular import

    api_client = get_api_client()
    account_id = settings.DOCUSIGN["account_id"]
    envelopes_api = EnvelopesApi(api_client)

    # Fetch signed file from DocuSign
    doc_bytes = envelopes_api.get_document(account_id, "1", envelope_id)

    # Ensure folder exists
    folder_path = os.path.join(settings.MEDIA_ROOT, "signed_docs")
    os.makedirs(folder_path, exist_ok=True)

    # Local path for saving
    file_path = os.path.join(folder_path, f"signed_{envelope_id}.pdf")

    # Write to file
    with open(file_path, "wb") as f:
        f.write(doc_bytes)

    # 🔑 Update model
    try:
        document = Document.objects.get(envelope_id=envelope_id)
        document.signed_file.name = f"signed_docs/signed_{envelope_id}.pdf"
        document.is_signed = True
        document.save()
    except Document.DoesNotExist:
        print(f"No Document found for envelope_id={envelope_id}")

    return file_path
