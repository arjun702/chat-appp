from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.room_list, name='room_list'),
    path('register/', views.register, name='register'),
    path('room/<int:room_id>/', views.room_detail, name='room_detail'),
    path('create-room/', views.create_room, name='create_room'),
    path('room/<int:room_id>/send/', views.send_message, name='send_message'),
    path('search-users/', views.search_users, name='search_users'),
    path('room/<int:room_id>/invite/', views.invite_user, name='invite_user'),
    path('invite/<int:invite_id>/accept/', views.accept_invite, name='accept_invite'),
    path('invite/<int:invite_id>/decline/', views.decline_invite, name='decline_invite'),
    path('room/<int:room_id>/messages/', views.get_new_messages, name='get_new_messages'),
]
