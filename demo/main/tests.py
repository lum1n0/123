from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Booking, Workplace


class BookingTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="user",
            password="password123",
        )
        self.client.login(username="user", password="password123")

    def test_anonymous_user_redirects_to_custom_login(self):
        self.client.logout()

        response = self.client.get(reverse("index"))

        self.assertRedirects(response, "/login/?next=/")

    def test_user_can_register(self):
        self.client.logout()

        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "password1": "StrongPass12345",
                "password2": "StrongPass12345",
            },
        )

        self.assertRedirects(response, "/")
        self.assertTrue(get_user_model().objects.filter(username="newuser").exists())

    def test_cannot_book_unavailable_workplace(self):
        workplace = Workplace.objects.create(
            zone="A",
            number=1,
            place_type="desk",
            status=Workplace.Status.UNAVAILABLE,
        )

        response = self.client.post(
            reverse("booking_create", args=[workplace.id]),
            {
                "booking_date": "2026-04-12",
                "booking_time": "09:00",
                "activity_start": "09:30",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

    def test_ajax_booking_updates_workplace_status(self):
        workplace = Workplace.objects.create(
            zone="A",
            number=2,
            place_type="desk",
            status=Workplace.Status.AVAILABLE,
        )

        response = self.client.post(
            reverse("booking_create", args=[workplace.id]),
            {
                "booking_date": "2026-04-12",
                "booking_time": "10:00",
                "activity_start": "10:15",
            },
        )

        workplace.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(workplace.status, Workplace.Status.BOOKED)
        self.assertEqual(Booking.objects.count(), 1)

    def test_admin_can_change_booking_status(self):
        workplace = Workplace.objects.create(
            zone="B",
            number=3,
            place_type="quiet",
            status=Workplace.Status.AVAILABLE,
        )
        booking = Booking.objects.create(
            workplace=workplace,
            booking_date=date(2026, 4, 12),
            booking_time=time(11, 0),
            activity_start=time(11, 30),
            user=self.user,
        )

        booking.status = Booking.Status.COMPLETED
        booking.save()
        workplace.refresh_from_db()

        self.assertEqual(workplace.status, Workplace.Status.AVAILABLE)
