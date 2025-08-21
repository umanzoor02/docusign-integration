from django.contrib import admin

from . models import CustomUser,Document

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display=('email','username','role','password')
    search_fields=('email','username')
    list_filter=('role','is_staff','is_active')
    
    fieldsets=(
        (None,{'fields':('email','username','role','password')}),
    )

admin.site.register(Document)