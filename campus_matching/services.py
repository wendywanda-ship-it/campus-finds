from difflib import SequenceMatcher

from django.conf import settings

from campus_items.models import ItemReport


def _ratio(first, second):
    return SequenceMatcher(None, first.casefold(), second.casefold()).ratio()


def score_pair(first, second):
    if first.report_type == second.report_type:
        return None

    name_score = _ratio(first.item_name, second.item_name)
    description_score = _ratio(first.description, second.description)
    category_score = float(first.category.casefold() == second.category.casefold())
    location_score = _ratio(first.location, second.location)
    days_apart = abs((first.item_date - second.item_date).days)
    date_score = max(0.0, 1.0 - days_apart / 120)

    baseline_score = 0.70 * description_score + 0.30 * category_score
    contextual_score = (
        0.75 * name_score
        + 0.175 * location_score
        + 0.075 * date_score
    )
    score = 0.60 * baseline_score + 0.40 * contextual_score
    reasons = []
    if name_score >= 0.55:
        reasons.append('Similar item names')
    if description_score >= 0.45:
        reasons.append('Similar descriptions')
    if category_score:
        reasons.append('Same category')
    if location_score >= 0.45:
        reasons.append('Similar locations')
    if days_apart <= 14:
        reasons.append('Reported within two weeks of each other')

    return {
        'report': second,
        'score': score,
        'score_percent': round(score * 100),
        'baseline_score': baseline_score,
        'reasons': reasons,
    }


def potential_matches(report, threshold=None, candidates=None):
    if report.status == 'resolved':
        return []
    if threshold is None:
        threshold = settings.MATCH_MIN_SCORE
    if candidates is None:
        candidates = ItemReport.objects.exclude(status='resolved').exclude(
            pk=report.pk
        ).select_related('user')
    matches = []
    for candidate in candidates:
        result = score_pair(report, candidate)
        if result is not None and result['score'] >= threshold:
            matches.append(result)
    return sorted(matches, key=lambda match: match['score'], reverse=True)


def user_potential_matches(user, threshold=None):
    matches = []
    reports = list(ItemReport.objects.filter(user=user).exclude(status='resolved'))
    candidates = list(
        ItemReport.objects.exclude(status='resolved').select_related('user')
    )
    for report in reports:
        matches.extend(
            {'source': report, **match}
            for match in potential_matches(
                report,
                threshold=threshold,
                candidates=candidates,
            )
        )
    return sorted(matches, key=lambda match: match['score'], reverse=True)
