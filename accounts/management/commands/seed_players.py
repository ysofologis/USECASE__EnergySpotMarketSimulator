# accounts/management/commands/seed_players.py
"""
Seed 5 demo players for development & portfolio demos.

Re-runnable: uses update_or_create on User and get_or_create on PlayerProfile.
Password is reset to "demo1234" on every run so the demo creds stay stable.

Usage:
    python manage.py seed_players
    python manage.py seed_players --password somethingelse
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from accounts.models import User, UserType, PlayerProfile


DEMO_PLAYERS = [
    {
        "email": "eleni.volts@energysim.example.com",
        "display_name": "Eleni_V",
        "bio": "Veteran day-ahead trader. Specialises in baseload nuclear & hydro arbitrage.",
        "total_pnl": 48250.75,
        "sessions_played": 87,
        "is_verified": True,
    },
    {
        "email": "dimitris.kwh@energysim.example.com",
        "display_name": "Dimitris_KWH",
        "bio": "Mid-merit player running a mixed gas/coal portfolio. Risk-averse, sticks to spreads.",
        "total_pnl": 12480.20,
        "sessions_played": 42,
        "is_verified": True,
    },
    {
        "email": "kostas.solar@energysim.example.com",
        "display_name": "Kostas_Solar",
        "bio": "New to the market. Running a small solar farm in Crete. Still learning the clearing rules.",
        "total_pnl": 2150.00,
        "sessions_played": 8,
        "is_verified": False,
    },
    {
        "email": "maria.wind@energysim.example.com",
        "display_name": "Maria_Wind",
        "bio": "Wind farm operator from the Aegean. Loves volatile hours, hates calm mornings.",
        "total_pnl": 28900.45,
        "sessions_played": 61,
        "is_verified": True,
    },
    {
        "email": "nikos.lignite@energysim.example.com",
        "display_name": "Nikos_Lignite",
        "bio": "Old-school lignite plant owner. Currently in a losing streak — needs a rebound session.",
        "total_pnl": -6320.10,
        "sessions_played": 34,
        "is_verified": True,
    },
]


class Command(BaseCommand):
    help = "Seed 5 demo player accounts with PlayerProfile data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default="demo1234",
            help="Password to set for all demo players (default: demo1234).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]
        created_count = 0
        updated_count = 0

        for spec in DEMO_PLAYERS:
            user, created = User.objects.update_or_create(
                email=spec["email"],
                defaults={
                    "user_type": UserType.PLAYER,
                    "is_verified": spec["is_verified"],
                    "is_active": True,
                },
            )
            user.set_password(password)
            user.save(update_fields=["password"])
            if created:
                created_count += 1
            else:
                updated_count += 1

            # Profile is auto-created by the post_save signal on User creation.
            # For re-runs, the signal won't fire, so we update the profile here.
            PlayerProfile.objects.update_or_create(
                user=user,
                defaults={
                    "preferred_display_name": spec["display_name"],
                    "bio": spec["bio"],
                    "timezone": "Europe/Athens",
                    "total_pnl": spec["total_pnl"],
                    "sessions_played": spec["sessions_played"],
                },
            )

            self.stdout.write(
                f"  {'+' if created else '~'} {spec['email']:<40} "
                f"display={spec['display_name']:<15} "
                f"PnL={spec['total_pnl']:>+10.2f}"
            )

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {created_count} created, {updated_count} updated. "
            f"Password for all demo players: {password}"
        ))
        self.stdout.write(
            "Login at /admin/ with any of the above emails + the password above."
        )