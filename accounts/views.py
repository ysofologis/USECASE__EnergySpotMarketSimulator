# accounts/views.py
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import PlayerProfile
from market.models import MarketSession
from plants.models import PowerPlant
from bids.models import Bid
from energysimulator.admin import energy_admin_site

User = get_user_model()


@login_required
def profile_detail(request, user_id=None):
    # If user_id not provided (e.g. when called via URL without param in tests),
    # fall back to the logged-in user.
    if user_id is None:
        user = request.user
    else:
        user = User.objects.get(pk=user_id)
    profile = user.profile
    context = energy_admin_site.each_context(request)
    context['profile'] = profile
    return render(request, "accounts/profile_detail.html", context)


@login_required
def leaderboard(request):
    players = PlayerProfile.objects.select_related("user").order_by("-total_pnl")
    context = energy_admin_site.each_context(request)
    context['players'] = players
    return render(request, "accounts/leaderboard.html", context)


@login_required
def session_history(request):
    # Get all sessions where the user submitted bids
    user_bids = Bid.objects.filter(plant__owner=request.user).select_related(
        "session", "plant"
    )

    # Group by session and calculate session PnL
    sessions = {}
    for bid in user_bids:
        session_id = bid.session_id
        if session_id not in sessions:
            sessions[session_id] = {
                "session": bid.session,
                "total_pnl": 0,
                "bid_count": 0,
                "dispatched_mw": 0,
            }

        sessions[session_id]["bid_count"] += 1

        # Calculate PnL for this bid if it was dispatched
        if bid.dispatched_volume and bid.dispatched_volume > 0:
            # Use clearing_price as market price, plant's marginal_cost as cost
            # PnL = (clearing_price - marginal_cost) * dispatched_volume
            clearing_price = float(bid.clearing_price) if bid.clearing_price else 0
            marginal_cost = float(bid.plant.marginal_cost) if bid.plant.marginal_cost else 0
            pnl = (clearing_price - marginal_cost) * float(bid.dispatched_volume)
            sessions[session_id]["total_pnl"] += pnl
            sessions[session_id]["dispatched_mw"] += float(bid.dispatched_volume)

    # Convert to list and sort by date descending
    session_list = sorted(
        sessions.values(),
        key=lambda x: x["session"].date,
        reverse=True
    )

    context = energy_admin_site.each_context(request)
    context['sessions'] = session_list
    return render(request, "accounts/session_history.html", context)


# Default index for accounts app — passes demo player list to template
@login_required
def index(request):
    context = energy_admin_site.each_context(request)
    demo_players = PlayerProfile.objects.select_related("user").order_by("-total_pnl")[:5]
    context['demo_players'] = demo_players
    return render(request, "accounts/index.html", context)
