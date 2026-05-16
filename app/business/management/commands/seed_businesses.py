import os
import urllib.request

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from app.business.models import Business, Category


BUSINESSES = [
    {
        "name": "The Golden Fork",
        "category_name": "Restaurants & Food",
        "description": (
            "Award-winning farm-to-table restaurant in central London. The Golden Fork "
            "serves seasonal British cuisine with a modern twist — think slow-roasted "
            "lamb, hand-rolled pasta, and house-made sourdough. Voted one of Time Out's "
            "top 50 restaurants two years running."
        ),
        "address": "42 Great Marlborough Street, Soho",
        "city": "London",
        "state": "England",
        "country": "United Kingdom",
        "phone": "+44 20 7946 0123",
        "email": "hello@thegoldenfork.co.uk",
        "website": "https://thegoldenfork.co.uk",
        "cover_url": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1581349485608-9469926a8e5e?w=200&q=80",
        "avg_rating": 4.7,
        "review_count": 128,
    },
    {
        "name": "NovaTech Solutions",
        "category_name": "Technology & IT",
        "description": (
            "Leading software consultancy and co-working hub in downtown Toronto. "
            "NovaTech Solutions provides custom software development, cloud migration, "
            "and AI integration services for startups and enterprises. Our innovation "
            "lab hosts weekly meetups and quarterly hackathons."
        ),
        "address": "180 University Avenue, Suite 800",
        "city": "Toronto",
        "state": "Ontario",
        "country": "Canada",
        "phone": "+1 416 555 0199",
        "email": "info@novatech.ca",
        "website": "https://novatech.ca",
        "cover_url": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1535303311164-664fc9ec6532?w=200&q=80",
        "avg_rating": 4.5,
        "review_count": 87,
    },
    {
        "name": "Zen Garden Spa",
        "category_name": "Fashion & Beauty",
        "description": (
            "A tranquil oasis in the heart of Tokyo's Shibuya district. Zen Garden Spa "
            "blends traditional Japanese onsen culture with modern wellness treatments — "
            "hot-stone therapy, shiatsu massage, matcha facials, and aromatherapy baths. "
            "Open daily from 10 AM to 10 PM."
        ),
        "address": "3-21-5 Shibuya, Shibuya-ku",
        "city": "Tokyo",
        "state": "Tokyo",
        "country": "Japan",
        "phone": "+81 3 5468 0012",
        "email": "book@zengardenspa.jp",
        "website": "https://zengardenspa.jp",
        "cover_url": "https://images.unsplash.com/photo-1540555700478-4be289fbec6d?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1519823551278-64ac92734fb1?w=200&q=80",
        "avg_rating": 4.8,
        "review_count": 64,
    },
    {
        "name": "Bright Minds Academy",
        "category_name": "Education & Training",
        "description": (
            "International school offering the IB curriculum in Nairobi. Bright Minds "
            "Academy combines rigorous academics with creative arts and outdoor "
            "education. Small class sizes, state-of-the-art science labs, and a "
            "diverse student body from over 30 countries."
        ),
        "address": "Kileleshwa Ring Road, off Riverside Drive",
        "city": "Nairobi",
        "state": "Nairobi County",
        "country": "Kenya",
        "phone": "+254 720 123 456",
        "email": "admissions@brightminds.ac.ke",
        "website": "https://brightminds.ac.ke",
        "cover_url": "https://images.unsplash.com/photo-1580582932707-520aed937b7b?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?w=200&q=80",
        "avg_rating": 4.6,
        "review_count": 42,
    },
    {
        "name": "Casa Marina Resort",
        "category_name": "Hotels & Accommodation",
        "description": (
            "Luxury beachfront resort on the coast of Cancún. Casa Marina features "
            "120 ocean-view suites, an infinity pool, a world-class Mexican restaurant, "
            "a full-service spa, and direct beach access. Perfect for honeymoons, "
            "family holidays, and destination weddings."
        ),
        "address": "Boulevard Kukulcán Km 14.5, Zona Hotelera",
        "city": "Cancún",
        "state": "Quintana Roo",
        "country": "Mexico",
        "phone": "+52 998 881 2345",
        "email": "reservations@casamarina.mx",
        "website": "https://casamarina.mx",
        "cover_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=200&q=80",
        "avg_rating": 4.4,
        "review_count": 95,
    },
    # --- United States ---
    {
        "name": "Brooklyn Bites Diner",
        "category_name": "Restaurants & Food",
        "description": (
            "Classic American diner in the heart of Brooklyn serving all-day breakfast, "
            "hand-smashed burgers, thick milkshakes, and seasonal pies. A neighbourhood "
            "favourite since 2018 with a retro interior and outdoor patio seating."
        ),
        "address": "215 Bedford Avenue, Williamsburg",
        "city": "New York",
        "state": "New York",
        "country": "United States",
        "phone": "+1 718 555 0142",
        "email": "eat@brooklynbites.com",
        "website": "https://brooklynbites.com",
        "cover_url": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=200&q=80",
        "avg_rating": 4.6,
        "review_count": 203,
    },
    {
        "name": "Summit Health Clinic",
        "category_name": "Health & Medical",
        "description": (
            "Full-service family health clinic in downtown Chicago. Summit Health offers "
            "primary care, urgent care, dental, and mental health services under one roof. "
            "Accepts most insurance plans. Walk-ins welcome, telehealth available."
        ),
        "address": "401 N Michigan Avenue, Suite 1200",
        "city": "Chicago",
        "state": "Illinois",
        "country": "United States",
        "phone": "+1 312 555 0178",
        "email": "appointments@summithealth.us",
        "website": "https://summithealth.us",
        "cover_url": "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1505751172876-fa1923c5c528?w=200&q=80",
        "avg_rating": 4.3,
        "review_count": 156,
    },
    {
        "name": "Pacific Auto Works",
        "category_name": "Auto & Mechanics",
        "description": (
            "Trusted auto repair and detailing shop in Los Angeles. Pacific Auto Works "
            "specialises in European and Japanese vehicles — offering diagnostics, brake "
            "service, transmission repair, and full ceramic coating. ASE-certified techs."
        ),
        "address": "8350 Santa Monica Blvd",
        "city": "Los Angeles",
        "state": "California",
        "country": "United States",
        "phone": "+1 323 555 0193",
        "email": "service@pacificautoworks.com",
        "website": "https://pacificautoworks.com",
        "cover_url": "https://images.unsplash.com/photo-1486262715619-67b85e0b08d3?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=200&q=80",
        "avg_rating": 4.5,
        "review_count": 89,
    },
    # --- United Kingdom ---
    {
        "name": "Kensington Legal Partners",
        "category_name": "Legal Services",
        "description": (
            "Boutique law firm in central London specialising in commercial law, "
            "intellectual property, and immigration. Kensington Legal Partners provides "
            "clear, practical advice to individuals and SMEs. Free 30-minute initial "
            "consultation available."
        ),
        "address": "55 Kensington High Street",
        "city": "London",
        "state": "England",
        "country": "United Kingdom",
        "phone": "+44 20 7946 0456",
        "email": "enquiries@kensingtonlegal.co.uk",
        "website": "https://kensingtonlegal.co.uk",
        "cover_url": "https://images.unsplash.com/photo-1589829545856-d10d557cf95f?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1505664194779-8beaceb93744?w=200&q=80",
        "avg_rating": 4.7,
        "review_count": 72,
    },
    {
        "name": "Manchester Digital Academy",
        "category_name": "Education & Training",
        "description": (
            "Coding bootcamp and digital skills academy in Manchester offering 12-week "
            "immersive courses in web development, data science, and UX design. Industry "
            "partnerships with top UK tech employers. 92% graduate employment rate."
        ),
        "address": "76 Portland Street, Piccadilly",
        "city": "Manchester",
        "state": "England",
        "country": "United Kingdom",
        "phone": "+44 161 555 0234",
        "email": "hello@manchesterdigital.ac.uk",
        "website": "https://manchesterdigital.ac.uk",
        "cover_url": "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1501504905252-473c47e087f8?w=200&q=80",
        "avg_rating": 4.4,
        "review_count": 118,
    },
    {
        "name": "Edinburgh Castle Suites",
        "category_name": "Hotels & Accommodation",
        "description": (
            "Luxury boutique hotel just steps from Edinburgh Castle on the Royal Mile. "
            "Thirty beautifully appointed suites with original Georgian features, "
            "underfloor heating, and castle views. Award-winning Scottish breakfast "
            "included with every stay."
        ),
        "address": "12 Lawnmarket, Royal Mile",
        "city": "Edinburgh",
        "state": "Scotland",
        "country": "United Kingdom",
        "phone": "+44 131 555 0789",
        "email": "stay@edinburghcastlesuites.co.uk",
        "website": "https://edinburghcastlesuites.co.uk",
        "cover_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=1200&q=80",
        "logo_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=200&q=80",
        "avg_rating": 4.8,
        "review_count": 215,
    },
]


def _download_image(url):
    """Download an image from a URL and return (filename, ContentFile)."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        # Extract a filename from the URL
        path = url.split("?")[0]
        ext = os.path.splitext(path)[1] or ".jpg"
        filename = os.path.basename(path)
        if not filename or len(filename) > 80:
            import hashlib
            filename = hashlib.md5(url.encode()).hexdigest()[:12] + ext
        return filename, ContentFile(data)
    except Exception as e:
        return None, str(e)


class Command(BaseCommand):
    help = "Seed 11 sample businesses with Unsplash cover images and logos"

    def handle(self, *args, **options):
        created = 0

        for biz in BUSINESSES:
            if Business.objects.filter(name=biz["name"]).exists():
                self.stdout.write(f"  Skipped (already exists): {biz['name']}")
                continue

            category = Category.objects.filter(name=biz["category_name"]).first()
            if not category:
                self.stdout.write(self.style.WARNING(
                    f"  Category '{biz['category_name']}' not found — run seed_categories first."
                ))
                continue

            business = Business(
                name=biz["name"],
                category=category,
                description=biz["description"],
                address=biz["address"],
                city=biz["city"],
                state=biz["state"],
                country=biz.get("country", "Nigeria"),
                phone=biz["phone"],
                email=biz["email"],
                website=biz["website"],
                avg_rating=biz["avg_rating"],
                review_count=biz["review_count"],
            )

            # Download cover image
            self.stdout.write(f"  Downloading cover for {biz['name']}...")
            fname, content = _download_image(biz["cover_url"])
            if fname and not isinstance(content, str):
                business.cover_image.save(fname, content, save=False)
            else:
                self.stdout.write(self.style.WARNING(f"    Cover download failed: {content}"))

            # Download logo
            self.stdout.write(f"  Downloading logo for {biz['name']}...")
            fname, content = _download_image(biz["logo_url"])
            if fname and not isinstance(content, str):
                business.logo.save(fname, content, save=False)
            else:
                self.stdout.write(self.style.WARNING(f"    Logo download failed: {content}"))

            business.save()
            created += 1
            self.stdout.write(self.style.SUCCESS(f"  ✓ Created: {biz['name']}"))

        self.stdout.write(self.style.SUCCESS(
            f"\nDone — {created} businesses created, {len(BUSINESSES) - created} skipped."
        ))

