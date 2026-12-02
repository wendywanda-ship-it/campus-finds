from django.urls import path

from . import views

urlpatterns = [
    path('', views.search_items, name='item_search'),
    path('report/<str:report_type>/', views.create_report, name='report_create'),
    path('<int:pk>/', views.item_detail, name='item_detail'),
    path('<int:pk>/edit/', views.edit_report, name='report_edit'),
    path('<int:pk>/delete/', views.delete_report, name='report_delete'),
]
