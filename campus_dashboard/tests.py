from django.contrib.auth import get_user_model
from django.test import TestCase

from campus_items.models import ItemReport
from datetime import date

User = get_user_model()


class DashboardAccessTests(TestCase):
    def test_homepage_and_admin_login_are_available(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/admin/login/').status_code, 200)

    def test_homepage_statistics_come_from_saved_reports(self):
        student = User.objects.create_user(username='student', password='pass')
        for report_type in ('lost', 'found'):
            ItemReport.objects.create(
                user=student,
                report_type=report_type,
                item_name=f'{report_type.title()} item',
                category='other',
                description='A report from the campus community.',
                location='Library',
                item_date=date.today(),
            )

        response = self.client.get('/')

        self.assertEqual(response.context['total_reports'], 2)
        self.assertEqual(response.context['lost_reports'], 1)
        self.assertEqual(response.context['found_reports'], 1)

    def test_student_dashboard_requires_login(self):
        response = self.client.get('/dashboard/')
        self.assertRedirects(response, '/accounts/login/?next=/dashboard/')
        student = User.objects.create_user(username='student', password='pass')
        self.client.force_login(student)
        self.assertEqual(self.client.get('/dashboard/').status_code, 200)

    def test_regular_student_cannot_access_administrator_dashboard(self):
        student = User.objects.create_user(username='student', password='pass')
        self.client.force_login(student)

        response = self.client.get('/administrator/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_staff_can_access_administrator_dashboard(self):
        staff = User.objects.create_user(
            username='admin',
            password='pass',
            is_staff=True,
        )
        self.client.force_login(staff)

        response = self.client.get('/administrator/')

        self.assertEqual(response.status_code, 200)

    def test_staff_can_access_django_admin(self):
        staff = User.objects.create_user(
            username='admin',
            password='pass',
            is_staff=True,
        )
        self.client.force_login(staff)

        self.assertEqual(self.client.get('/admin/').status_code, 200)
