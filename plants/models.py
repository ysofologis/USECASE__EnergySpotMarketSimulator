# plants/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class PlantType(models.TextChoices):
    GAS = "GAS", _("Gas")
    COAL = "COAL", _("Coal")
    NUCLEAR = "NUCLEAR", _("Nuclear")
    WIND = "WIND", _("Wind")
    SOLAR = "SOLAR", _("Solar")
    HYDRO = "HYDRO", _("Hydro")
    BATTERY = "BATTERY", _("Battery Storage")


class PowerPlant(models.Model):
    name = models.CharField(max_length=200)
    owner = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="plants",
    )
    plant_type = models.CharField(max_length=20, choices=PlantType.choices)
    capacity_mw = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    marginal_cost = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    is_active = models.BooleanField(default=True)
    avg_bid_price_historical = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["owner"]),
            models.Index(fields=["plant_type"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_plant_type_display()})"


class CapacityFactorCurve(models.Model):
    plant = models.ForeignKey(
        PowerPlant, on_delete=models.CASCADE, related_name="capacity_factors"
    )
    hour = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(23)]
    )
    factor = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Capacity factor as a decimal (0.0–1.0).",
    )

    class Meta:
        unique_together = ("plant", "hour")
        ordering = ["hour"]

    def __str__(self):
        return f"{self.plant.name} H{self.hour:02d}: {self.factor:.2f}"