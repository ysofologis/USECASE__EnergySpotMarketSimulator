# bids/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class BidStatus(models.TextChoices):
    PENDING = "PENDING", _("Pending")
    ACCEPTED = "ACCEPTED", _("Accepted")
    REJECTED = "REJECTED", _("Rejected")
    WITHDRAWN = "WITHDRAWN", _("Withdrawn")


class Bid(models.Model):
    plant = models.ForeignKey(
        "plants.PowerPlant",
        on_delete=models.CASCADE,
        related_name="bids",
    )
    session = models.ForeignKey(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="bids",
    )
    hour = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(23)]
    )
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    volume = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    is_current = models.BooleanField(default=True)
    is_dispatched = models.BooleanField(default=False)
    dispatched_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    dispatched_volume = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    clearing_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=BidStatus.choices,
        default=BidStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["session", "hour", "plant"]
        indexes = [
            models.Index(fields=["session", "hour", "is_current"]),
            models.Index(fields=["plant"]),
            models.Index(fields=["status"]),
        ]
        unique_together = ("plant", "session", "hour", "is_current")

    def __str__(self):
        return f"{self.plant.name} @ {self.session.title} H{self.hour:02d}"


class BidRevision(models.Model):
    bid = models.ForeignKey(
        Bid, on_delete=models.CASCADE, related_name="revisions"
    )
    revision_number = models.PositiveIntegerField()
    previous_price = models.DecimalField(max_digits=10, decimal_places=2)
    new_price = models.DecimalField(max_digits=10, decimal_places=2)
    previous_volume = models.DecimalField(max_digits=10, decimal_places=2)
    new_volume = models.DecimalField(max_digits=10, decimal_places=2)
    revised_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="bid_revisions",
    )
    revised_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-revised_at"]
        unique_together = ("bid", "revision_number")

    def __str__(self):
        return f"Rev {self.revision_number} for Bid {self.bid_id}"


class BlockBid(models.Model):
    plant = models.ForeignKey(
        "plants.PowerPlant",
        on_delete=models.CASCADE,
        related_name="block_bids",
    )
    session = models.ForeignKey(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="block_bids",
    )
    start_hour = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(23)]
    )
    end_hour = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(23)]
    )
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    volume = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    is_accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session", "start_hour"]
        indexes = [
            models.Index(fields=["session", "plant"]),
        ]

    def __str__(self):
        return f"Block {self.start_hour:02d}-{self.end_hour:02d} | {self.plant.name}"