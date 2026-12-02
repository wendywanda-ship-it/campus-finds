from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ItemReportForm
from .models import ItemReport


@login_required
def search_items(request):
    reports = ItemReport.objects.exclude(status='resolved')
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    report_type = request.GET.get('type', '')
    location = request.GET.get('location', '').strip()

    if query:
        reports = reports.filter(
            Q(item_name__icontains=query) | Q(description__icontains=query)
        )
    if category in dict(ItemReport.CATEGORY_CHOICES):
        reports = reports.filter(category=category)
    if report_type in dict(ItemReport.REPORT_TYPES):
        reports = reports.filter(report_type=report_type)
    if location:
        reports = reports.filter(location__icontains=location)

    return render(request, 'item_search.html', {
        'reports': reports.order_by('-date_reported'),
        'categories': ItemReport.CATEGORY_CHOICES,
        'query': query,
        'selected_category': category,
        'selected_type': report_type,
        'location': location,
    })


@login_required
def create_report(request, report_type):
    if report_type not in dict(ItemReport.REPORT_TYPES):
        raise Http404('Unknown report type.')
    form = ItemReportForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        report = form.save(commit=False)
        report.report_type = report_type
        report.user = request.user
        report.save()
        messages.success(request, 'Your item report has been submitted.')
        return redirect('item_detail', pk=report.pk)
    return render(request, 'report_form.html', {
        'form': form,
        'report_type': report_type,
        'heading': 'Report a lost item' if report_type == 'lost' else 'Report a found item',
    })


@login_required
def item_detail(request, pk):
    report = get_object_or_404(ItemReport.objects.select_related('user'), pk=pk)
    return render(request, 'item_detail.html', {'report': report})


@login_required
def edit_report(request, pk):
    report = get_object_or_404(ItemReport, pk=pk, user=request.user)
    form = ItemReportForm(
        request.POST or None,
        request.FILES or None,
        instance=report,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Your report has been updated.')
        return redirect('item_detail', pk=report.pk)
    return render(request, 'report_form.html', {
        'form': form,
        'report_type': report.report_type,
        'heading': 'Edit item report',
        'report': report,
    })


@login_required
def delete_report(request, pk):
    report = get_object_or_404(ItemReport, pk=pk, user=request.user)
    if request.method == 'POST':
        report.delete()
        messages.success(request, 'Your report has been deleted.')
        return redirect('dashboard')
    return render(request, 'confirm_delete.html', {'report': report})
