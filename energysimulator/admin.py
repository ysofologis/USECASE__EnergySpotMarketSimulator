# energysimulator/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse


class EnergyAdminSite(admin.AdminSite):
    site_header = "Energy Simulator — Trading Dashboard"
    site_title = "Energy Simulator"
    index_title = "Welcome to the Energy Trading Dashboard"

    def each_context(self, request):
        context = super().each_context(request)
        context["branding"] = {
            "site_name": "Energy Simulator",
            "welcome": "Demo player accounts are ready — use the links below.",
            "demo_players": [
                {"email": "eleni.volts@energysim.example.com", "display": "Eleni_V", "pnl": "+48,250.75"},
                {"email": "maria.wind@energysim.example.com", "display": "Maria_Wind", "pnl": "+28,900.45"},
                {"email": "dimitris.kwh@energysim.example.com", "display": "Dimitris_KWH", "pnl": "+12,480.20"},
                {"email": "kostas.solar@energysim.example.com", "display": "Kostas_Solar", "pnl": "+2,150.00"},
                {"email": "nikos.lignite@energysim.example.com", "display": "Nikos_Lignite", "pnl": "−6,320.10"},
            ],
        }
        return context


energy_admin_site = EnergyAdminSite(name="energy")