from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.shortcuts import render

from campus_items.models import ItemReport
from campus_matching.services import user_potential_matches


def home(request):
    report_counts = ItemReport.objects.aggregate(
        total=Count('pk'),
        lost=Count('pk', filter=Q(report_type='lost')),
        found=Count('pk', filter=Q(report_type='found')),
    )
    return render(request, 'home.html', {
        'total_reports': report_counts['total'],
        'lost_reports': report_counts['lost'],
        'found_reports': report_counts['found'],
    })


@login_required
def dashboard(request):
    reports = ItemReport.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {
        'total_reports': reports.count(),
        'lost_reports': reports.filter(report_type='lost').count(),
        'found_reports': reports.filter(report_type='found').count(),
        'potential_matches': len(user_potential_matches(request.user)),
        'recent_reports': reports.order_by('-date_reported')[:5],
    })


@login_required
@user_passes_test(lambda user: user.is_staff)
def administrator_dashboard(request):
    reports = ItemReport.objects.all()
    return render(request, 'administrator_dashboard.html', {
        'student_count': get_user_model().objects.filter(
            is_staff=False,
            is_superuser=False,
        ).count(),
        'lost_count': reports.filter(report_type='lost').count(),
        'found_count': reports.filter(report_type='found').count(),
        'open_count': reports.filter(status='open').count(),
        'matched_count': reports.filter(status='matched').count(),
        'resolved_count': reports.filter(status='resolved').count(),
        'recent_activity': reports.select_related('user').order_by('-date_reported')[:8],
    })