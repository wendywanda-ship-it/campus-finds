from datetime import date

from django import forms

from .models import ItemReport


class ItemReportForm(forms.ModelForm):
    class Meta:
        model = ItemReport
        fields = ('item_name', 'category', 'description', 'location', 'item_date', 'image')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'item_date': forms.DateInput(attrs={'type': 'date'}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
        }

    def clean_item_date(self):
        item_date = self.cleaned_data['item_date']
        if item_date > date.today():
            raise forms.ValidationError('The item date cannot be in the future.')
        return item_date

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Images must be 5 MB or smaller.')
        return image
