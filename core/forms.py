from django import forms

from .models import Message


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["name", "email", "message"]
