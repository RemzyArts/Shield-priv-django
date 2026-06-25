from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseBadRequest
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import PrivacySettings

def register_view(request):
    if request.user.is_authenticated:
        return redirect('privacy_settings')
        
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully! Default privacy settings have been applied.")
            return redirect('privacy_settings')
    else:
        form = UserCreationForm()
    return render(request, 'privacy/register.html', {'form': form})

@login_required
def privacy_settings_view(request):
    # Retrieve or create privacy settings for the current user
    settings, created = PrivacySettings.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # Check if the user requested to reset settings to defaults
        if 'reset' in request.POST:
            settings.public_profile = True
            settings.show_email = False
            settings.show_org = True
            settings.online_status = True
            settings.activity_feed = True
            settings.read_receipts = True
            settings.analytics = True
            settings.data_export = True
            settings.third_party_read = False
            settings.ghost_mode = False
            settings.who_can_message = 'members'
            settings.data_retention = '90'
            settings.save()
            messages.success(request, "Privacy settings successfully reset to defaults.")
            return redirect('privacy_settings')

        # Otherwise, process the standard settings updates
        who_can_message = request.POST.get('who_can_message')
        data_retention = request.POST.get('data_retention')

        # Validate choice fields (enums)
        valid_message_choices = [choice[0] for choice in PrivacySettings.MESSAGE_CHOICES]
        valid_retention_choices = [choice[0] for choice in PrivacySettings.RETENTION_CHOICES]

        if who_can_message not in valid_message_choices:
            return HttpResponseBadRequest("Invalid value for who_can_message.")
        if data_retention not in valid_retention_choices:
            return HttpResponseBadRequest("Invalid value for data_retention.")

        # Update boolean fields (checkboxes are absent from POST if unchecked)
        settings.public_profile = 'public_profile' in request.POST
        settings.show_email = 'show_email' in request.POST
        settings.show_org = 'show_org' in request.POST
        settings.online_status = 'online_status' in request.POST
        settings.activity_feed = 'activity_feed' in request.POST
        settings.read_receipts = 'read_receipts' in request.POST
        settings.analytics = 'analytics' in request.POST
        settings.data_export = 'data_export' in request.POST
        settings.third_party_read = 'third_party_read' in request.POST
        settings.ghost_mode = 'ghost_mode' in request.POST

        # Update choice fields
        settings.who_can_message = who_can_message
        settings.data_retention = data_retention

        settings.save()
        messages.success(request, "Privacy settings updated successfully.")
        return redirect('privacy_settings')

    # GET request
    return render(request, 'privacy/privacy_settings.html', {'settings': settings})
