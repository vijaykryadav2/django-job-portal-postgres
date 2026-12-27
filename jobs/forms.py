from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Application, Job, UserProfile


class RegisterForm(UserCreationForm):
    """Registration form supporting both Candidate and Employer accounts."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=False)
    last_name = forms.CharField(max_length=100, required=False)
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        initial=UserProfile.ROLE_CANDIDATE,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_role"}),
    )
    company_name = forms.CharField(
        max_length=150,
        required=False,
        help_text="Required if registering as an employer.",
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "company_name",
            "password1",
            "password2",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != "role":
                field.widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        company = cleaned_data.get("company_name", "").strip()
        if role == UserProfile.ROLE_EMPLOYER and not company:
            self.add_error("company_name", "Company name is required for employers.")
        return cleaned_data


class JobForm(forms.ModelForm):
    """Form for posting or updating a job/internship."""

    class Meta:
        model = Job
        fields = [
            "title",
            "company_name",
            "location",
            "job_type",
            "work_mode",
            "salary_or_stipend",
            "skills_required",
            "deadline",
            "description",
            "is_active",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. Python Django Intern"}
            ),
            "company_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Company or startup name"}
            ),
            "location": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. Bengaluru / Remote"}
            ),
            "job_type": forms.Select(attrs={"class": "form-select"}),
            "work_mode": forms.Select(attrs={"class": "form-select"}),
            "salary_or_stipend": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. ₹15,000/month"}
            ),
            "skills_required": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Python, Django, PostgreSQL, REST API",
                }
            ),
            "deadline": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 7}
            ),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class ApplicationForm(forms.ModelForm):
    """Form for candidates applying to a job."""

    class Meta:
        model = Application
        fields = ["resume_url", "cover_note"]
        widgets = {
            "resume_url": forms.URLInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "https://github.com/your-username or portfolio link",
                }
            ),
            "cover_note": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Briefly describe why you are a strong fit for this role...",
                }
            ),
        }

    def clean_cover_note(self):
        note = self.cleaned_data.get("cover_note", "").strip()
        if len(note) < 10:
            raise forms.ValidationError(
                "Please write at least 10 characters in your cover note."
            )
        return note
