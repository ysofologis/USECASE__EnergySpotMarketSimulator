# clearing/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class ClearingResult(models.Model):
    session = models.ForeignKey(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="clearing_results",
    )
    hour = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(23)]
    )
    demand_mw = models.DecimalField(max_digits=10, decimal_places=2)
    supply_mw = models.DecimalField(max_digits=10, decimal_places=2)
    clearing_price = models.DecimalField(max_digits=10, decimal_places=2)
    marginal_plant = models.ForeignKey(
        "plants.PowerPlant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="marginal_clearing",
    )
    is_supply_shortage = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session", "hour"]
        unique_together = ("session", "hour")
        indexes = [
            models.Index(fields=["session", "hour"]),
        ]

    def __str__(self):
        return f"{self.session.title} H{self.hour:02d} — {self.clearing_price} €/MWh"


class PlayerPortfolio(models.Model):
    player = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="portfolios",
    )
    session = models.ForeignKey(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="portfolios",
    )
    total_revenue = models.DecimalField(
        max_digits=12, decimal_places=2, default=0.0
    )
    total_generation_mwh = models.DecimalField(
        max_digits=12, decimal_places=2, default=0.0
    )
    pnl = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    rank = models.PositiveIntegerField(null=True, blank=True)
    cleared = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["session", "rank"]
        unique_together = ("player", "session")
        indexes = [
            models.Index(fields=["session", "cleared"]),
        ]

    def __str__(self):
        return f"{self.player.email} — {self.session.title} (P&L: {self.pnl})"


class Settlement(models.Model):
    class SettlementMethod(models.TextChoices):
        MANUAL = "MANUAL", _("Manual")
        AUTOMATIC = "AUTOMATIC", _("Automatic")

    session = models.OneToOneField(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="settlement",
    )
    settled_at = models.DateTimeField(auto_now_add=True)
    settlement_method = models.CharField(
        max_length=20,
        choices=SettlementMethod.choices,
        default=SettlementMethod.AUTOMATIC,
    )
    total_pnl = models.DecimalField(
        max_digits=12, decimal_places=2, default=0.0
    )
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Settlement: {self.session.title} ({self.settled_at.date()})"