import os
import urllib.request

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from app.business.models import Business


# Unsplash images mapped by business name for the businesses missing images
BUSINESS_IMAGES = {
    "Asitech solution": {
        "logo_url": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=1200&q=80",
    },
    "Mama Nkechi Kitchen": {
        "logo_url": "https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=1200&q=80",
    },
    "Royal Crest Hotel & Suites": {
        "logo_url": "https://images.unsplash.com/photo-1564501049412-61c2a3083791?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=1200&q=80",
    },
    "MedPlus Health Clinic": {
        "logo_url": "https://images.unsplash.com/photo-1538108149393-fbbd81895907?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1504439468489-c8920d796a29?w=1200&q=80",
    },
    "BrightPath Academy": {
        "logo_url": "https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1509062522246-3755977927d7?w=1200&q=80",
    },
    "NaijaCode Labs": {
        "logo_url": "https://images.unsplash.com/photo-1461749280684-dccba630e2f6?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=1200&q=80",
    },
    "Elegance Couture & Beauty": {
        "logo_url": "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1560066984-138dadb4c035?w=1200&q=80",
    },
    "GreenField Properties": {
        "logo_url": "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200&q=80",
    },
    "TrustBank Microfinance": {
        "logo_url": "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1541354329998-f4d9a9f9297f?w=1200&q=80",
    },
    "SwiftMove Logistics": {
        "logo_url": "https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1601584115197-04ecc0da31d7?w=1200&q=80",
    },
    "Vibes Entertainment Hub": {
        "logo_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=200&q=80",
        "cover_url": "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=1200&q=80",
    },
    "Zen Garden Spa": {
        "logo_url": "",
        "cover_url": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=1200&q=80",
    },
}


def _download_image(url):
    """Download an image from a URL and return (filename, ContentFile)."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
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
    help = "Add Unsplash logo and cover images to businesses that are missing them"

    def handle(self, *args, **options):
        updated = 0

        for biz_name, urls in BUSINESS_IMAGES.items():
            biz = Business.objects.filter(name=biz_name).first()
            if not biz:
                self.stdout.write(self.style.WARNING(f"  Not found: {biz_name}"))
                continue

            changed = False

            if not biz.logo:
                self.stdout.write(f"  Downloading logo for {biz_name}...")
                fname, content = _download_image(urls["logo_url"])
                if fname and not isinstance(content, str):
                    biz.logo.save(fname, content, save=False)
                    changed = True
                else:
                    self.stdout.write(self.style.WARNING(f"    Logo failed: {content}"))

            if not biz.cover_image:
                self.stdout.write(f"  Downloading cover for {biz_name}...")
                fname, content = _download_image(urls["cover_url"])
                if fname and not isinstance(content, str):
                    biz.cover_image.save(fname, content, save=False)
                    changed = True
                else:
                    self.stdout.write(self.style.WARNING(f"    Cover failed: {content}"))

            if changed:
                biz.save(update_fields=["logo", "cover_image"])
                updated += 1
                self.stdout.write(self.style.SUCCESS(f"  ✓ Updated: {biz_name}"))
            else:
                self.stdout.write(f"  Already has images: {biz_name}")

        self.stdout.write(self.style.SUCCESS(f"\nDone — {updated} businesses updated."))

