#!/usr/bin/env python
import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot_backend.settings')
django.setup()

from chatbot_app.models import UploadedPDF
from chatbot_app.utils import extract_text_from_pdf, train_with_pdf

def setup_pdf_knowledge_base():
    # Path to the existing PDF
    pdf_filename = "Kushal Goyal.pdf"
    pdf_path = os.path.join("media", pdf_filename)
    full_pdf_path = os.path.join(settings.BASE_DIR, pdf_path)
    
    print(f"Looking for PDF at: {full_pdf_path}")
    
    if not os.path.exists(full_pdf_path):
        print(f"❌ PDF file not found at {full_pdf_path}")
        return False
    
    # Check if PDF is already in database
    existing_pdf = UploadedPDF.objects.filter(filename=pdf_filename).first()
    
    if existing_pdf:
        print(f"📄 PDF '{pdf_filename}' already exists in database")
    else:
        # Create new PDF record
        pdf_record = UploadedPDF.objects.create(
            pdf_file=pdf_path,
            filename=pdf_filename
        )
        print(f"📄 PDF '{pdf_filename}' added to database")
    
    # Extract text and train
    try:
        print("🔍 Extracting text from PDF...")
        text_content = extract_text_from_pdf(full_pdf_path)
        
        if text_content and len(text_content.strip()) > 0:
            print(f"✅ Extracted {len(text_content)} characters from PDF")
            print("🤖 Training chatbot with PDF content...")
            
            # Train the chatbot
            train_with_pdf(full_pdf_path)
            print("✅ Chatbot training completed successfully!")
            
            # Show a sample of the content
            sample = text_content[:200] + "..." if len(text_content) > 200 else text_content
            print(f"📖 Sample content: {sample}")
            
            return True
        else:
            print("❌ No text content extracted from PDF")
            return False
            
    except Exception as e:
        print(f"❌ Error processing PDF: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Setting up PDF knowledge base...")
    success = setup_pdf_knowledge_base()
    
    if success:
        print("\n🎉 Setup complete! The chatbot can now answer questions about the PDF content.")
    else:
        print("\n❌ Setup failed. Please check the PDF file and try again.")
