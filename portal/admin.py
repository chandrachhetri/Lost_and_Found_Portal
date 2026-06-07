from django.contrib import admin
from .models import LostItem, FoundItem, ClaimRequest


@admin.register(LostItem)
class LostItemAdmin(admin.ModelAdmin):
    list_display  = ['title', 'user', 'category', 'location', 'status', 'created_at']
    list_filter   = ['status', 'category']
    search_fields = ['title', 'description', 'location']
    list_editable = ['status']
    ordering      = ['-created_at']


@admin.register(FoundItem)
class FoundItemAdmin(admin.ModelAdmin):
    list_display  = ['title', 'user', 'category', 'location', 'status', 'created_at']
    list_filter   = ['status', 'category']
    search_fields = ['title', 'description', 'location']
    list_editable = ['status']
    ordering      = ['-created_at']


@admin.register(ClaimRequest)
class ClaimRequestAdmin(admin.ModelAdmin):
    list_display  = ['claimant', 'lost_item', 'found_item', 'status', 'created_at']
    list_filter   = ['status']
    list_editable = ['status']
    ordering      = ['-created_at']
