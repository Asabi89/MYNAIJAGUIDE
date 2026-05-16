from django.core.management.base import BaseCommand

from app.business.models import Category


CATEGORIES = [
    {"name": "Restaurants & Food", "icon": "🍽️", "description": "Restaurants, fast food, catering, bakeries"},
    {"name": "Hotels & Accommodation", "icon": "🏨", "description": "Hotels, guest houses, Airbnb, lodges"},
    {"name": "Health & Medical", "icon": "🏥", "description": "Hospitals, clinics, pharmacies, dental care"},
    {"name": "Education & Training", "icon": "🎓", "description": "Schools, universities, tutoring, online courses"},
    {"name": "Technology & IT", "icon": "💻", "description": "Software companies, IT services, tech startups"},
    {"name": "Fashion & Beauty", "icon": "👗", "description": "Clothing stores, salons, spas, beauty products"},
    {"name": "Real Estate", "icon": "🏠", "description": "Property agents, developers, rentals"},
    {"name": "Banking & Finance", "icon": "🏦", "description": "Banks, insurance, fintech, microfinance"},
    {"name": "Transportation & Logistics", "icon": "🚚", "description": "Delivery services, ride-hailing, freight"},
    {"name": "Entertainment & Events", "icon": "🎭", "description": "Event planning, cinemas, nightlife, DJ services"},
    {"name": "Auto & Mechanics", "icon": "🔧", "description": "Car dealers, mechanics, auto parts, car wash"},
    {"name": "Legal Services", "icon": "⚖️", "description": "Law firms, notaries, legal consulting"},
    {"name": "Home & Garden", "icon": "🏡", "description": "Interior design, cleaning, plumbing, electrical"},
    {"name": "Supermarkets & Retail", "icon": "🛒", "description": "Supermarkets, mini-marts, wholesale"},
    {"name": "Agriculture & Farming", "icon": "🌾", "description": "Farm produce, agritech, livestock"},
    {"name": "Telecom & Internet", "icon": "📱", "description": "ISPs, mobile networks, phone repairs"},
    {"name": "Construction & Building", "icon": "🏗️", "description": "Contractors, architects, building materials"},
    {"name": "Religious & Spiritual", "icon": "⛪", "description": "Churches, mosques, spiritual centers"},
    {"name": "Government & Public", "icon": "🏛️", "description": "Government agencies, embassies, public services"},
    {"name": "Other", "icon": "📦", "description": "Businesses that don't fit other categories"},
]


class Command(BaseCommand):
    help = "Seed initial business categories"

    def handle(self, *args, **options):
        created = 0
        for i, cat_data in enumerate(CATEGORIES):
            _, was_created = Category.objects.get_or_create(
                name=cat_data["name"],
                defaults={
                    "icon": cat_data["icon"],
                    "description": cat_data["description"],
                    "sort_order": i,
                },
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Done — {created} categories created, {len(CATEGORIES) - created} already existed."))

