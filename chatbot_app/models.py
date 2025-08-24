from django.db import models

class UploadedPDF(models.Model):
    pdf_file = models.FileField(upload_to="uploads/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    filename = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.filename} - {self.uploaded_at}"
