from django.contrib import admin
from .models import UploadedPDF

@admin.register(UploadedPDF)
class UploadedPDFAdmin(admin.ModelAdmin):
    list_display = ['filename', 'uploaded_at', 'get_file_size']
    list_filter = ['uploaded_at']
    search_fields = ['filename']
    readonly_fields = ['uploaded_at']
    
    def get_file_size(self, obj):
        """Display file size in admin"""
        try:
            if obj.pdf_file:
                size_bytes = obj.pdf_file.size
                if size_bytes < 1024:
                    return f"{size_bytes} B"
                elif size_bytes < 1024*1024:
                    return f"{size_bytes/1024:.1f} KB"
                else:
                    return f"{size_bytes/(1024*1024):.1f} MB"
        except:
            pass
        return "Unknown"
    
    get_file_size.short_description = "File Size"
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        
        # Show a success message
        if not change:  # New upload
            self.message_user(
                request, 
                f"PDF '{obj.filename}' has been uploaded successfully! The chatbot can now answer questions about this document.",
                level='SUCCESS'
            )
