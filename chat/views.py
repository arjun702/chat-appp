from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import Room, Message, RoomMembership, RoomInvite
from django.views.decorators.csrf import csrf_exempt
import json

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('chat:room_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserCreationForm()
    
    return render(request, 'chat/register.html', {'form': form})

@login_required
def room_list(request):
    # Get rooms user can access
    accessible_rooms = Room.objects.filter(
        Q(room_type='public') | 
        Q(members=request.user)
    ).distinct()
    
    # Get user's created rooms
    created_rooms = request.user.created_rooms.all()
    
    # Get pending invites
    pending_invites = RoomInvite.objects.filter(
        invited_user=request.user,
        status='pending'
    )
    
    return render(request, 'chat/room_list.html', {
        'rooms': accessible_rooms,
        'created_rooms': created_rooms,
        'pending_invites': pending_invites
    })

@login_required
def room_detail(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    
    # Check if user can access this room
    if not room.can_join(request.user):
        messages.error(request, 'You do not have access to this room.')
        return redirect('chat:room_list')
    
    # Add user to room if not already a member
    if not room.is_member(request.user):
        RoomMembership.objects.create(user=request.user, room=room)
    
    messages_list = room.get_messages()
    members = room.members.all()
    
    return render(request, 'chat/room_detail.html', {
        'room': room,
        'chat_messages': messages_list,
        'members': members
    })

@login_required
def create_room(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        room_type = request.POST.get('room_type', 'public')
        
        if name:
            room = Room.objects.create(
                name=name, 
                description=description,
                room_type=room_type,
                created_by=request.user
            )
            # Add creator as admin member
            RoomMembership.objects.create(
                user=request.user, 
                room=room, 
                role='admin'
            )
            messages.success(request, f'Room "{name}" created successfully!')
            return redirect('chat:room_detail', room_id=room.id)
        else:
            messages.error(request, 'Room name is required.')
    
    return render(request, 'chat/create_room.html')

@login_required
@csrf_exempt
def send_message(request, room_id):
    """Fallback view for sending messages when WebSockets aren't working"""
    if request.method == 'POST':
        try:
            room = get_object_or_404(Room, id=room_id)
            content = request.POST.get('message', '').strip()
            
            if content:
                message = Message.objects.create(
                    user=request.user,
                    room=room,
                    content=content
                )
                return JsonResponse({
                    'success': True,
                    'message': {
                        'id': message.id,
                        'content': message.content,
                        'username': message.user.username,
                        'timestamp': message.timestamp.isoformat()
                    }
                })
            else:
                return JsonResponse({'success': False, 'error': 'Message cannot be empty'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def get_new_messages(request, room_id):
    """Get new messages since the last message ID"""
    if request.method == 'GET':
        try:
            room = get_object_or_404(Room, id=room_id)
            last_id = request.GET.get('last_id', 0)
            
            # Get messages newer than the last message ID
            new_messages = room.messages.filter(id__gt=last_id).order_by('timestamp')
            
            messages_data = []
            for message in new_messages:
                messages_data.append({
                    'id': message.id,
                    'content': message.content,
                    'username': message.user.username,
                    'timestamp': message.timestamp.isoformat()
                })
            
            return JsonResponse({
                'success': True,
                'messages': messages_data
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def search_users(request):
    query = request.GET.get('q', '')
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)[:10]
    else:
        users = []
    
    return JsonResponse({
        'users': [{'id': user.id, 'username': user.username} for user in users]
    })

@login_required
def invite_user(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    
    # Check if user has permission to invite
    membership = RoomMembership.objects.filter(user=request.user, room=room).first()
    if not membership or membership.role == 'member':
        messages.error(request, 'You do not have permission to invite users to this room.')
        return redirect('chat:room_detail', room_id=room_id)
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        message = request.POST.get('message', '')
        
        if user_id:
            invited_user = get_object_or_404(User, id=user_id)
            
            # Check if already invited
            if RoomInvite.objects.filter(room=room, invited_user=invited_user, status='pending').exists():
                messages.error(request, f'{invited_user.username} has already been invited to this room.')
            else:
                RoomInvite.objects.create(
                    room=room,
                    invited_by=request.user,
                    invited_user=invited_user,
                    message=message
                )
                messages.success(request, f'{invited_user.username} has been invited to "{room.name}"!')
        
        return redirect('chat:room_detail', room_id=room_id)
    
    return render(request, 'chat/invite_user.html', {'room': room})

@login_required
def accept_invite(request, invite_id):
    invite = get_object_or_404(RoomInvite, id=invite_id, invited_user=request.user)
    
    if invite.status == 'pending':
        invite.status = 'accepted'
        invite.save()
        
        # Add user to room
        RoomMembership.objects.create(user=request.user, room=invite.room)
        messages.success(request, f'You have joined "{invite.room.name}"!')
    
    return redirect('chat:room_list')

@login_required
def decline_invite(request, invite_id):
    invite = get_object_or_404(RoomInvite, id=invite_id, invited_user=request.user)
    
    if invite.status == 'pending':
        invite.status = 'declined'
        invite.save()
        messages.info(request, f'You declined the invitation to "{invite.room.name}".')
    
    return redirect('chat:room_list')
