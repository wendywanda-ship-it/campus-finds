from django.contrib import admin
from .models import ItemReport


from .models import ItemReport


@admin.register(ItemReport)
class ItemReportAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'report_type', 'category', 'location', 'user', 'status', 'date_reported')

    list_filter = ('report_type', 'category', 'status')
    search_fields = ('item_name', 'description', 'location', 'user__username')
    list_select_related = ('user',)
    readonly_fields = ('date_reported',)
