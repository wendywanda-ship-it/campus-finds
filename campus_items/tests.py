from datetime import date
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from .models import ItemReport

User = get_user_model()


class ItemReportTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='pass')
        self.other = User.objects.create_user(username='other', password='pass')

    def report_data(self, **overrides):
        data = {
            'item_name': 'Blue water bottle',
            'category': 'other',
            'description': 'A blue metal water bottle with a campus sticker.',
            'location': 'Main Library',
            'item_date': date.today().isoformat(),
        }
        data.update(overrides)
        return data

    def test_student_can_create_report_with_uploaded_image(self):
        image_buffer = BytesIO()
        Image.new('RGB', (1, 1), color='blue').save(image_buffer, format='PNG')
        image_bytes = image_buffer.getvalue()
        upload = SimpleUploadedFile('bottle.png', image_bytes, content_type='image/png')
        self.client.force_login(self.owner)

        response = self.client.post(
            '/items/report/lost/',
            self.report_data(image=upload),
        )

        self.assertEqual(response.status_code, 302)
        report = ItemReport.objects.get()
        self.assertEqual(report.user, self.owner)
        self.assertEqual(report.report_type, 'lost')
        self.assertTrue(report.image.name.startswith('item_photos/'))
        self.addCleanup(report.image.delete)

    def test_report_form_renders_upload_and_camera_controls(self):
        self.client.force_login(self.owner)

        response = self.client.get('/items/report/lost/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Use camera')
        self.assertContains(response, 'data-camera-form')

    def test_edit_and_delete_are_limited_to_report_owner(self):
        report = ItemReport.objects.create(
            user=self.owner,
            report_type='lost',
            **self.report_data(),
        )
        self.client.force_login(self.other)

        self.assertEqual(
            self.client.get(f'/items/{report.pk}/edit/').status_code,
            404,
        )
        self.assertEqual(
            self.client.post(f'/items/{report.pk}/delete/').status_code,
            404,
        )
        self.assertTrue(ItemReport.objects.filter(pk=report.pk).exists())

    def test_item_detail_renders_report_information(self):
        report = ItemReport.objects.create(
            user=self.owner,
            report_type='lost',
            **self.report_data(),
        )
        self.client.force_login(self.other)

        response = self.client.get(f'/items/{report.pk}/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Blue water bottle')
        self.assertContains(response, 'Main Library')

    def test_search_filters_by_keyword_category_type_and_location(self):
        ItemReport.objects.create(
            user=self.owner,
            report_type='lost',
            **self.report_data(),
        )
        ItemReport.objects.create(
            user=self.other,
            report_type='found',
            **self.report_data(
                item_name='Black umbrella',
                category='clothing',
                description='A folded umbrella.',
                location='Student Union',
            ),
        )
        self.client.force_login(self.owner)

        response = self.client.get('/items/', {
            'q': 'water bottle',
            'category': 'other',
            'type': 'lost',
            'location': 'library',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['reports']), 1)
        self.assertEqual(
            response.context['reports'][0].item_name,
            'Blue water bottle',
        )
