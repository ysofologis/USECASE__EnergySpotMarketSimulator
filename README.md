# Django Energy Simulator

A sophisticated energy trading simulation platform that allows players to participate in virtual energy markets, submit bids for power plants, and compete on a live leaderboard. Built with Django and modern web technologies.

---

## Business Overview

### The Problem
Energy trading is a complex domain requiring deep understanding of market dynamics, plant economics, and bidding strategies. Training new traders and testing strategies in real markets is expensive and risky.

### The Solution
The Energy Simulator provides a realistic, risk-free environment where players can:
- **Learn energy market mechanics** through hands-on experience
- **Test bidding strategies** against simulated market conditions
- **Compete with others** on a global leaderboard
- **Analyze performance** with detailed session history and PnL tracking

### Target Users
- **Energy trading firms** — training new traders
- **Universities** — teaching energy economics and market design
- **Individual learners** — exploring energy trading concepts
- **Researchers** — experimenting with bidding algorithms

### Business Model
B2B SaaS platform with:
- Multi-tenant architecture for enterprise clients
- Demo player showcase for evaluation
- Scalable infrastructure for concurrent sessions
- Admin dashboard for user management and monitoring

---

## Technical Specifications

### Technology Stack

| Layer | Technology |
|-------|------------|
| **Backend** | Django 5.x, Python 3.14 |
| **Database** | PostgreSQL 17 (Docker) |
| **ORM** | Django ORM with Prisma-like patterns |
| **Frontend** | Django Templates + Bulma CSS |
| **Authentication** | Django Allauth (email-based) |
| **Admin** | Custom `EnergyAdminSite` with branding |
| **Static Files** | Local static directory + CDN-ready |
| **Containerization** | Docker (PostgreSQL) |

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Django Energy Simulator                 │
├─────────────────────────────────────────────────────────────┤
│  Frontend Layer                                            │
│  • Django Templates (Jinja2-like)                         │
│  • Bulma CSS (responsive design)                          │
│  • Custom base templates (profile_base.html, base.html)   │
├─────────────────────────────────────────────────────────────┤
│  Application Layer                                        │
│  • accounts — user profiles, leaderboard, session history │
│  • bids — bid submission and management                   │
│  • plants — power plant definitions                       │
│  • market — session orchestration, clearing               │
│  • analytics — performance metrics                        │
│  • clearing — market clearing calculations               │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                               │
│  • PostgreSQL (primary)                                   │
│  • SQLite (development fallback)                         │
│  • 13 models: User, PlayerProfile, Bid, MarketSession,   │
│    PowerPlant, ClearingResult, etc.                       │
├─────────────────────────────────────────────────────────────┤
│  External Services                                       │
│  • Email (allauth)                                        │
│  • Static file serving (WhiteNoise/Django)               │
└─────────────────────────────────────────────────────────────┘
```

### Key Features

#### Player Experience
- **Registration & Login** — Email-based auth with optional verification
- **Dashboard** — Overview of demo players and quick stats
- **Leaderboard** — Real-time rankings by total PnL
- **Profile Pages** — Detailed player statistics and verification status
- **Session History** — Per-session PnL, dispatched volume, bid counts

#### Admin Features
- **Custom Admin Site** — Branded interface with `EnergyAdminSite`
- **Demo Players Showcase** — Highlight top performers on admin index
- **Full CRUD** — Manage users, plants, bids, sessions, clearing results
- **Context Injection** — Consistent branding across all admin pages

#### Technical Highlights
- **Modular App Design** — Separated concerns: accounts, bids, plants, market, clearing, analytics
- **Efficient Queries** — `select_related` and `prefetch_related` for performance
- **Template Inheritance** — Base templates for consistent UI
- **Static Asset Management** — Bulma CSS from local `static/` directory
- **Development-Friendly** — SQLite fallback, easy Docker setup

### Database Schema (Key Models)

```python
User (django.contrib.auth)
├── email (unique)
├── is_active, is_staff, is_superuser
└── profile (OneToOne → PlayerProfile)

PlayerProfile
├── user (FK → User)
├── total_pnl (Decimal)
├── sessions_played (Integer)
├── preferred_display_name (CharField, optional)
├── timezone (CharField)
└── is_verified (Boolean)

MarketSession
├── date (DateField, unique)
├── is_active (Boolean)
├── clearing_price (Decimal)
└── total_demand (Decimal)

PowerPlant
├── owner (FK → User)
├── name (CharField)
├── capacity_mw (Decimal)
├── marginal_cost (Decimal)
└── availability (Decimal)

Bid
├── session (FK → MarketSession)
├── plant (FK → PowerPlant)
├── bid_price (Decimal)
├── bid_volume (Decimal)
├── clearing_price (Decimal, nullable)
├── dispatched_volume (Decimal, nullable)
└── pnl (Decimal, calculated)
```

### Development Setup

#### Prerequisites
- Python 3.14+
- PostgreSQL 17 (or Docker)
- Django 5.x

#### Quick Start

1. **Clone and install dependencies**
   ```bash
   cd DjangoEnergySimulator
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database settings
   ```

3. **Run with Docker (PostgreSQL)**
   ```bash
   docker-compose up -d postgres
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

4. **Access the app**
   - Dashboard: http://localhost:8000/accounts/
   - Admin: http://localhost:8000/admin/
   - Login: http://localhost:8000/accounts/login/

#### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/rewear
# or for SQLite: DATABASE_URL=sqlite:///db.sqlite3

# Django
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Email (development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@energy-simulator.local
```

### Project Structure

```
DjangoEnergySimulator/
├── accounts/              # User profiles, leaderboard, session history
│   ├── migrations/
│   ├── templates/
│   │   ├── accounts/
│   │   │   ├── base.html          # Public/auth base template
│   │   │   ├── index.html         # Dashboard
│   │   │   ├── leaderboard.html   # Player rankings
│   │   │   ├── profile_detail.html
│   │   │   ├── profile_base.html  # Authenticated base (admin-styled)
│   │   │   └── session_history.html
│   │   └── account/               # Allauth overrides
│   │       ├── login.html
│   │       ├── signup.html
│   │       └── password_reset*.html
│   ├── admin.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── bids/                  # Bid submission and management
├── plants/                # Power plant definitions
├── market/                # Session orchestration
├── clearing/              # Market clearing calculations
├── analytics/             # Performance metrics
├── energysimulator/       # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── static/                # Static assets
│   ├── admin/
│   │   └── bulma/
│   │       └── css/bulma.min.css
│   └── ... (other static files)
├── templates/             # Project-level templates
│   └── account/           # Allauth template overrides (copied)
├── db.sqlite3             # SQLite fallback
├── manage.py
└── docker-compose.yml     # PostgreSQL service
```

### API & Integration Points

- **Allauth Integration** — Seamless email/password auth with social login support
- **Admin Customization** — `EnergyAdminSite` for branded admin interface
- **Static File Pipeline** — Local Bulma CSS, ready for CDN deployment
- **Template Context** — `energy_admin_site.each_context()` injects branding into all views

### Performance Considerations

- **Query Optimization** — `select_related` for foreign keys, avoiding N+1 queries
- **Pagination** — Leaderboard uses slicing (`[:5]`) for demo; full leaderboard paginated
- **Caching** — Not yet implemented; potential for Redis/Memcached
- **Static Files** — Bulma minified, served via Django in dev, CDN in prod

### Future Enhancements

- [ ] Real-time updates via WebSockets (live bidding)
- [ ] REST API for external integrations
- [ ] Advanced analytics dashboard (charts, trends)
- [ ] Multi-currency support
- [ ] Role-based permissions (trader, admin, viewer)
- [ ] Email notifications for session results
- [ ] Export to CSV/Excel for session history
- [ ] Dockerized full stack (PostgreSQL + Django + Nginx)

---

## Contributing

This is an internal ModelGrok project. For questions or enhancements, contact the engineering team.

---

**Built with ❤️ using Django and Bulma**
