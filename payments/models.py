from decimal import Decimal
from django.db import models
from uuid import uuid4

from payments.money import minor_to_major


class Transactions(models.Model):
    """
    Holds Transactions Information
    """

    trans_types = (("MPESASTKPUSH", "MPESASTKPUSH"),)

    statuses = (
        ("pending", "pending"),
        ("success", "success"),
        ("failure", "failure"),
    )

    request_id = models.CharField(
        max_length=350,
        primary_key=True,
        editable=False,
    )
    # Caller-owned reference, opaque to Veribroke -- never read by our
    # own logic. Optional; see ADR 0003.
    target_user_id = models.CharField(
        max_length=350,
        null=True,
        blank=True,
    )
    trans_amount_minor = models.PositiveBigIntegerField(
        help_text="Amount in minor units (cents). 15000 = KES 150.00",
        default=0,
    )
    currency = models.CharField(max_length=3, default="KES")
    trans_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=False,
    )
    sender = models.CharField(max_length=255, null=False)
    reference_id = models.CharField(
        max_length=350,
        unique=True,
        null=True,
    )
    trans_code = models.CharField(max_length=350, unique=True, null=True)
    status = models.CharField(
        max_length=9,
        choices=statuses,
        default="pending",
        null=False,
    )
    message = models.TextField(
        null=True,
    )
    trans_desc = models.TextField(
        null=True,
    )
    trans_type = models.CharField(
        max_length=12,
        choices=trans_types,
        null=False,
    )
    service_name = models.CharField(
        max_length=50,
        null=False,
    )
    reply_to = models.CharField(
        max_length=255,
        null=False,
    )
    split = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True, null=False)
    updated = models.DateTimeField(auto_now=True, null=False)

    @property
    def amount(self) -> Decimal:
        """The amount property."""
        return minor_to_major(self.trans_amount_minor, self.currency)

    def save(
        self,
        *args,
        force_insert=False,
        force_update=False,
        using=None,
        update_fields=None
    ):
        self.trans_amount = minor_to_major(self.trans_amount_minor, self.currency)
        return super().save(
            *args,
            force_insert=force_insert,
            force_update=force_update,
            using=using,
            update_fields=update_fields
        )


class SplitTransactions(models.Model):
    """
    Holds Transactions Information
    """

    originator_types = (("MPESASTKPUSH", "MPESASTKPUSH"),)

    statuses = (
        ("pending", "pending"),
        ("processed", "proccessed"),
        ("failedprocessing", "failedprocessing"),
        ("success", "success"),
        ("failure", "failure"),
    )

    trans_id = models.UUIDField(
        default=uuid4,
        primary_key=True,
        editable=False,
    )
    split_id = models.OneToOneField(
        Transactions,
        on_delete=models.DO_NOTHING,
        null=True,
        blank=False,
    )
    trans_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=False,
    )
    trans_fee = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=False,
        default=0.0,
    )
    originator = models.CharField(
        max_length=50,
        choices=originator_types,
        null=False,
    )
    trans_type = models.CharField(
        max_length=50,
        null=False,
    )
    recipient = models.CharField(
        max_length=255,
        null=False,
    )
    account_reference = models.CharField(
        max_length=255,
        null=False,
    )
    reference_id = models.CharField(
        max_length=350,
        unique=True,
        null=True,
    )
    trans_code = models.CharField(
        max_length=350,
        unique=True,
        null=True,
    )
    status = models.CharField(
        max_length=20,
        choices=statuses,
        default="pending",
        null=False,
    )
    occassion = models.TextField(null=False)
    message = models.TextField(
        null=True,
    )
    created = models.DateTimeField(auto_now_add=True, null=False)
    updated = models.DateTimeField(auto_now=True, null=False)
