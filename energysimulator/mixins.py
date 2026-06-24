# energysimulator/mixins.py
import csv
import json
from django.http import HttpResponse
from django.utils.translation import gettext_lazy as _


class ExportAdminMixin:
    """Reusable export actions for any ModelAdmin."""
    export_formats = ["csv", "json"]

    def get_actions(self, request):
        actions = super().get_actions(request)
        if not self.has_export_permission(request):
            return actions
        for fmt in self.export_formats:
            fn = getattr(self, f"export_{fmt}", None)
            if fn:
                actions[f"export_{fmt}"] = (
                    fn,
                    f"export_{fmt}",
                    f"Export selected as {fmt.upper()}",
                )
        return actions

    def has_export_permission(self, request):
        return request.user.has_perm(
            f"{self.opts.app_label}.view_{self.opts.model_name}"
        )

    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        filename = f"{self.opts.verbose_name_plural}.csv"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        writer = csv.writer(response)
        fields = [f.name for f in self.model._meta.fields]
        writer.writerow(fields)
        for obj in queryset:
            writer.writerow([getattr(obj, f, "") for f in fields])
        return response

    export_csv.short_description = _("Export selected as CSV")

    def export_json(self, request, queryset):
        data = list(queryset.values())
        for item in data:
            for k, v in list(item.items()):
                if hasattr(v, "isoformat"):
                    item[k] = v.isoformat()
        response = HttpResponse(
            json.dumps(data, indent=2),
            content_type="application/json",
        )
        filename = f"{self.opts.verbose_name_plural}.json"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    export_json.short_description = _("Export selected as JSON")