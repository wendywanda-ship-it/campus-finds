from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .services import user_potential_matches


@login_required
def matches(request):
    return render(request, 'matches.html', {
        'matches': user_potential_matches(request.user),
    })
