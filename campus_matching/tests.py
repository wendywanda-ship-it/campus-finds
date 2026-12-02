from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from campus_items.models import ItemReport
from .services import potential_matches, score_pair

User = get_user_model()


class MatchingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student', password='pass')

    def create_report(self, report_type, **overrides):
        values = {
            'user': self.user,
            'report_type': report_type,
            'item_name': 'Blue water bottle',
            'category': 'other',
            'description': 'Blue metal bottle with a white university sticker.',
            'location': 'Main Library',
            'item_date': date.today(),
        }
        values.update(overrides)
        return ItemReport.objects.create(**values)

    def test_score_uses_only_lost_and_found_pairs_and_includes_explanation(self):
        lost = self.create_report('lost')
        found = self.create_report('found')
        another_lost = self.create_report('lost', item_name='Unrelated wallet')

        result = score_pair(lost, found)

        self.assertIsNotNone(result)
        self.assertGreater(result['score_percent'], 80)
        self.assertIn('Same category', result['reasons'])
        self.assertIsNone(score_pair(lost, another_lost))

    def test_notebook_description_and_category_weights_are_preserved(self):
        lost = self.create_report(
            'lost',
            category='BAGS',
            description='A red bag with a small silver clasp.',
        )
        found = self.create_report(
            'found',
            category='books',
            description='A red bag with a small silver clasp.',
        )

        result = score_pair(lost, found)

        self.assertAlmostEqual(result['baseline_score'], 0.70)

    @override_settings(MATCH_MIN_SCORE=0.99)
    def test_threshold_excludes_lower_scoring_pairs(self):
        lost = self.create_report('lost')
        self.create_report(
            'found',
            item_name='Different item',
            category='books',
            description='A notebook.',
            location='Sports Centre',
            item_date=date(2020, 1, 1),
        )

        self.assertEqual(potential_matches(lost), [])

    def test_matches_page_displays_real_candidate_score_and_explanation(self):
        self.create_report('lost')
        self.create_report('found')
        self.client.force_login(self.user)

        response = self.client.get('/matches/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Blue water bottle')
        self.assertContains(response, '%')
        self.assertContains(response, 'Same category')
