# apps/academics/forms.py
from django import forms
from .models import Note, Subject

class NoteUploadForm(forms.ModelForm):
    subject_name = forms.CharField(
        required=True,
        max_length=100,
        label='Subject Name',
        help_text='Enter the subject name',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Example: Programming in C, Mathematics, English'
        })
    )
    
    class Meta:
        model = Note
        fields = ['title', 'description', 'file', 'category', 'semester', 'year']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'year': forms.NumberInput(attrs={'min': 2000, 'max': 2100}),
        }
        labels = {
            'title': 'Note Title',
            'description': 'Description',
            'file': 'Upload File',
            'category': 'Category',
            'semester': 'Semester',
            'year': 'Academic Year',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        for field_name, field in self.fields.items():
            if field_name != 'file':
                field.widget.attrs.update({'class': 'form-control'})
        
        self.fields['file'].widget.attrs.update({'class': 'form-control-file'})
        self.fields['file'].help_text = 'Allowed formats: PDF, DOC, DOCX, PPT, PPTX, TXT (Max: 10MB)'
    
    def clean(self):
        cleaned_data = super().clean()
        subject_name = cleaned_data.get('subject_name', '').strip()
        
        if not subject_name:
            self.add_error('subject_name', 'Subject name is required.')
        
        return cleaned_data
    
    def save(self, commit=True):
        note = super().save(commit=False)
        
        subject_name = self.cleaned_data.get('subject_name', '').strip()
        
        subject_code = subject_name.upper().replace(' ', '_')[:20]
        
        subject, created = Subject.objects.get_or_create(
            name=subject_name,
            defaults={
                'code': subject_code,
                'semester': note.semester
            }
        )
        note.subject = subject
        
        if commit:
            note.save()
        
        return note
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError("File size must be under 10MB.")
            
            allowed_extensions = ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.txt']
            import os
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in allowed_extensions:
                raise forms.ValidationError(
                    f"Unsupported file format. Allowed formats: {', '.join(allowed_extensions)}"
                )
        
        return file