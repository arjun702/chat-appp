from django.contrib import admin
from .models import Room, Message, RoomMembership, RoomInvite

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'room_type', 'created_by', 'created_at', 'updated_at')
    list_filter = ('room_type', 'created_at')
    search_fields = ('name', 'description', 'created_by__username')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'content', 'timestamp')
    list_filter = ('room', 'timestamp', 'user')
    search_fields = ('content', 'user__username', 'room__name')
    readonly_fields = ('timestamp',)

@admin.register(RoomMembership)
class RoomMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'role', 'joined_at')
    list_filter = ('role', 'joined_at', 'room')
    search_fields = ('user__username', 'room__name')
    readonly_fields = ('joined_at',)

@admin.register(RoomInvite)
class RoomInviteAdmin(admin.ModelAdmin):
    list_display = ('room', 'invited_by', 'invited_user', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'room')
    search_fields = ('room__name', 'invited_by__username', 'invited_user__username')
    readonly_fields = ('created_at',)
