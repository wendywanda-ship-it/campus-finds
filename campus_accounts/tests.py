from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import StudentProfile

User = get_user_model()


class StudentAuthenticationTests(TestCase):
    def registration_data(self, **overrides):
        data = {
            'full_name': 'Taylor Student',
            'username': 'taylor',
            'email': 'taylor@example.edu',
            'student_registration_number': 'STU-001',
            'department': 'Computer Science',
            'password1': 'CampusPass!94720',
            'password2': 'CampusPass!94720',
        }
        data.update(overrides)
        return data

    def test_login_page_renders_without_a_next_parameter(self):
        response = self.client.get('/accounts/login/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="next" value=""')

    def test_registration_creates_profile_and_logs_student_in(self):
        response = self.client.post(
            '/accounts/register/',
            self.registration_data(),
        )

        self.assertRedirects(response, '/dashboard/')
        user = User.objects.get(username='taylor')
        self.assertTrue(user.check_password('CampusPass!94720'))
        self.assertEqual(user.first_name, 'Taylor Student')
        self.assertEqual(user.student_profile.department, 'Computer Science')
        self.assertEqual(
            user.student_profile.student_registration_number,
            'stu-001',
        )

    def test_duplicate_email_and_registration_number_are_rejected(self):
        user = User.objects.create_user(
            username='existing',
            email='taylor@example.edu',
            password='AnotherPass!94720',
        )
        StudentProfile.objects.create(
            user=user,
            student_registration_number='stu-001',
            department='Science',
        )

        response = self.client.post(
            '/accounts/register/',
            self.registration_data(
                username='another',
                email='TAYLOR@example.edu',
                student_registration_number='STU-001',
            ),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)
        self.assertContains(response, 'already exists')
        self.assertContains(response, 'already registered')

    def test_login_and_post_logout(self):
        User.objects.create_user(
            username='taylor',
            password='CampusPass!94720',
        )
        response = self.client.post('/accounts/login/', {
            'username': 'taylor',
            'password': 'CampusPass!94720',
        })
        self.assertRedirects(response, '/dashboard/')
        self.assertIn('_auth_user_id', self.client.session)

        response = self.client.post('/accounts/logout/')
        self.assertRedirects(response, '/')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_only_redirects_to_same_host_destinations(self):
        User.objects.create_user(
            username='taylor',
            password='CampusPass!94720',
        )

        response = self.client.post('/accounts/login/', {
            'username': 'taylor',
            'password': 'CampusPass!94720',
            'next': 'https://outside.example/',
        })

        self.assertRedirects(response, '/dashboard/')
