from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Workplace(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Доступно"
        BOOKED = "booked", "Занято"
        UNAVAILABLE = "unavailable", "Недоступно"

    zone = models.CharField(max_length=100, verbose_name="Зона")
    number = models.PositiveIntegerField(verbose_name="Номер")
    place_type = models.CharField(max_length=100, verbose_name="Тип места")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        verbose_name="Статус",
    )

    class Meta:
        ordering = ["zone", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["zone", "number"],
                name="unique_workplace_in_zone",
            )
        ]
        verbose_name = "Рабочее место"
        verbose_name_plural = "Рабочие места"

    def __str__(self):
        return f"{self.zone} #{self.number}"


class Booking(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        APPROVED = "approved", "Подтверждена"
        REJECTED = "rejected", "Отклонена"
        COMPLETED = "completed", "Завершена"

    workplace = models.ForeignKey(
        Workplace,
        on_delete=models.CASCADE,
        related_name="bookings",
        verbose_name="Рабочее место",
    )
    booking_date = models.DateField(verbose_name="Дата")
    booking_time = models.TimeField(verbose_name="Время")
    activity_start = models.TimeField(verbose_name="Начало деятельности")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
        verbose_name="Пользователь",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-booking_date", "-booking_time", "-created_at"]
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def clean(self):
        active_statuses = [self.Status.NEW, self.Status.APPROVED]

        if self._state.adding:
            if self.workplace.status == Workplace.Status.UNAVAILABLE:
                raise ValidationError("Нельзя забронировать недоступное место.")

            if self.workplace.status == Workplace.Status.BOOKED:
                raise ValidationError("Это место уже занято.")

        duplicate_exists = (
            Booking.objects.filter(
                workplace=self.workplace,
                booking_date=self.booking_date,
                booking_time=self.booking_time,
                status__in=active_statuses,
            )
            .exclude(pk=self.pk)
            .exists()
        )

        if duplicate_exists:
            raise ValidationError("На это время место уже забронировано.")

    def save(self, *args, **kwargs):
        self.full_clean()
        previous_status = None

        if self.pk:
            previous_status = (
                Booking.objects.filter(pk=self.pk)
                .values_list("status", flat=True)
                .first()
            )

        super().save(*args, **kwargs)

        if self.status in {self.Status.NEW, self.Status.APPROVED}:
            if self.workplace.status != Workplace.Status.UNAVAILABLE:
                Workplace.objects.filter(pk=self.workplace_id).update(
                    status=Workplace.Status.BOOKED
                )
                self.workplace.status = Workplace.Status.BOOKED
        elif previous_status in {self.Status.NEW, self.Status.APPROVED}:
            current_workplace_status = (
                Workplace.objects.filter(pk=self.workplace_id)
                .values_list("status", flat=True)
                .first()
            )
            if current_workplace_status == Workplace.Status.BOOKED:
                Workplace.objects.filter(pk=self.workplace_id).update(
                    status=Workplace.Status.AVAILABLE
                )
                self.workplace.status = Workplace.Status.AVAILABLE

    def __str__(self):
        return f"{self.workplace} {self.booking_date} {self.booking_time}"
