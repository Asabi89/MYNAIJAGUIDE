# 06 — Landing Page Content Inventory

> Complete listing of **every text string** on both landing pages.
> Use this document to review, translate, or rebrand copy in one place.
> Status: ✅ = dynamic (changeable via Django Admin) | ✏️ = hardcoded (requires template edit)

---

## Table of Contents

1. [Consumer Home Page (`/`)](#1-consumer-home-page-)
2. [Business Landing Page (`/for-business/`)](#2-business-landing-page-for-business)
3. [Admin-Editable Models Reference](#3-admin-editable-models-reference)

---

## 1. Consumer Home Page (`/`)

**Template:** `templates/pages/home.html`
**View:** `pages.views.home`

### 1.1 Hero Section ✅
**Template:** `templates/components/hero.html`
**Model:** `HeroContent` (singleton — Admin → Hero Content)

| Field | Current Default Value | Admin Field |
|---|---|---|
| Heading Line 1 | `Every Review Builds` | `heading_line1` |
| Heading Highlight | `Trust.` | `heading_highlight` |
| Subheading | `Read honest reviews, discover top-rated businesses, and share your experience with a global community.` | `subheading` |
| Search Placeholder | `Search businesses, services...` | `search_placeholder` |
| Stat 1 Value | `50K+` (default) — **overridden by live `total_reviews` count** | `stat1_value` (not used, live data shown instead) |
| Stat 1 Label | `Reviews` | `stat1_label` |
| Stat 2 Value | `10K+` (default) — **overridden by live `total_businesses` count** | `stat2_value` (not used, live data shown instead) |
| Stat 2 Label | `Businesses` | `stat2_label` |
| Stat 3 Value | `500+` (default) — **overridden by live `total_cities` count** | `stat3_value` (not used, live data shown instead) |
| Stat 3 Label | `Cities` | `stat3_label` |

### 1.2 Explore Businesses ✏️
**Template:** `templates/components/explore.html`

| Element | Current Text |
|---|---|
| Section Heading | `Explore Businesses` |
| Section Subtitle | `Browse top-rated businesses across popular categories.` |
| Empty State | `Categories coming soon.` |
| Link Text | `View all categories` |

> Categories themselves are ✅ dynamic (from `Category` model).

### 1.3 Top Rated ✏️
**Template:** `templates/components/most-visited.html`

| Element | Current Text |
|---|---|
| Section Heading | `Top Rated` |
| Section Subtitle | `Highest-rated businesses loved by customers.` |
| Link Text | `View all` / `View all businesses` (mobile) |
| Empty State | `No businesses listed yet.` |

> Business cards are ✅ dynamic.

### 1.4 Browse by City ✏️
**Template:** `templates/components/browse-by-city.html`

| Element | Current Text |
|---|---|
| Section Heading | `Browse by City` |
| Section Subtitle | `Discover top businesses in cities across Nigeria.` |
| Near-you Banner Title | `Businesses near you` |
| Near-you Banner Subtitle | `Browse businesses in [City]` |
| Geo-detected Subtitle | `Showing popular cities in [Country] — we detected you're nearby.` |
| Empty State | `Cities will appear as businesses are added.` |
| Non-Nigeria Empty State | `No businesses listed in [Country] yet.` |

> Cities are ✅ dynamic (from `Business` model city field).

### 1.5 Best In [Category] ✏️
**Template:** `templates/components/best-in.html`

| Element | Current Text |
|---|---|
| Section Heading | `Best in [Category Name]` (dynamic category, hardcoded pattern) |
| Section Subtitle | `The highest-rated [category] businesses.` |
| Link Text | `See all` / `See all [category]` (mobile) |
| Empty State | `No top-rated businesses yet.` |

> Businesses are ✅ dynamic. Category name is ✅ dynamic.

### 1.6 Recent Reviews ✏️
**Template:** `templates/components/recent-reviews.html`

| Element | Current Text |
|---|---|
| Section Heading | `Recent Reviews` |
| Section Subtitle | `See what people are saying right now.` |
| Empty State | `No reviews yet. Be the first to leave one!` |

> Review cards are ✅ dynamic.

### 1.7 How It Works (Consumer) ✏️
**Template:** `templates/components/how-it-works.html`

| Element | Current Text |
|---|---|
| Section Label | `How It Works` |
| Section Heading | `Three simple steps to better decisions` |
| Step 1 Title | `Search` |
| Step 1 Description | `Find any business by name, category, or location across Nigeria.` |
| Step 2 Title | `Read & Compare` |
| Step 2 Description | `See real ratings and reviews from verified customers before you decide.` |
| Step 3 Title | `Leave a Review` |
| Step 3 Description | `Share your experience and help others make better choices.` |

### 1.8 Business CTA Banner ✏️
**Template:** `templates/components/business-cta.html`

| Element | Current Text |
|---|---|
| Heading | `Own a business?` |
| Heading Highlight | `Get discovered.` |
| Description | `Claim your free profile, respond to reviews, and reach thousands of new customers across Nigeria.` |
| Primary Button | `Claim Your Business` |
| Secondary Link | `Learn more →` |

### 1.9 Newsletter ✏️
**Template:** `templates/components/newsletter.html`

| Element | Current Text |
|---|---|
| Section Heading | `Stay in the loop` |
| Section Subtitle | `Get the latest reviews, top businesses, and tips delivered to your inbox.` |
| Input Placeholder | `Your email address` |
| Button Text | `Subscribe` |
| Disclaimer | `No spam, ever. Unsubscribe anytime.` |

---

## 2. Business Landing Page (`/for-business/`)

**Template:** `templates/business/landing.html`
**View:** `business.views.landing`

### 2.1 Hero Section ✏️
**Template:** `templates/business/components/hero.html`

| Element | Current Text |
|---|---|
| Headline | `Take control of your` |
| Headline Highlight | `online reputation` |
| Subtitle | `Manage reviews, engage customers, and unlock powerful analytics. All from one platform built for modern businesses.` |
| Primary CTA | `Start Free Trial` |
| Secondary CTA | `See How It Works` |
| Trust Signal 1 | `Free forever plan` |
| Trust Signal 2 | `No credit card needed` |
| Trust Signal 3 | `Setup in 2 minutes` |
| Image Alt | `Business analytics dashboard` |
| Image File | `static/images/undraw_analytics-setup_ptrz.svg` |

### 2.2 Stats Bar ✅ (FIXED — now uses live data)
**Template:** `templates/business/components/stats-bar.html`

| Field | Source | Label |
|---|---|---|
| Stat 1 | `{{ total_businesses }}` from view | `Businesses Registered` |
| Stat 2 | `{{ total_reviews }}` from view | `Reviews Published` |
| Stat 3 | `{{ claimed_businesses }}` from view | `Claimed Businesses` |
| Stat 4 | `{{ satisfaction_pct }}` from view | `Customer Satisfaction` |

> Previously hardcoded as `10K+`, `2M+`, `5M+`, `98%`. Now shows real data.

### 2.3 Features Grid ✏️
**Template:** `templates/business/components/features.html`

| Element | Current Text |
|---|---|
| Section Label | `Features` |
| Section Heading | `Everything you need to grow` |
| Section Subtitle | `Powerful tools to manage your online presence, engage with customers, and gain actionable insights.` |

**Feature Cards:**

| # | Title | Description |
|---|---|---|
| 1 | `Respond to Reviews` | `Reply to customer feedback directly from your dashboard. Build trust by showing you care.` |
| 2 | `Analytics Dashboard` | `Track views, clicks, reviews, and sentiment over time with real-time analytics.` |
| 3 | `Verified Badge` | `Earn a verified badge that boosts credibility and increases customer trust.` |
| 4 | `Claim Your Page` | `Take ownership of your business listing. Update info, hours, photos, and more.` |
| 5 | `Customer Insights` | `Understand what customers love and where to improve with AI-powered sentiment analysis.` |
| 6 | `Competitor Benchmarking` | `See how you stack up against competitors with side-by-side performance metrics.` |

### 2.4 How It Works (Business) ✏️
**Template:** `templates/business/components/how-it-works.html`

| Element | Current Text |
|---|---|
| Section Label | `How It Works` |
| Section Heading | `Get started in minutes` |
| Section Subtitle | `Three simple steps to take full control of your business presence and reputation.` |
| Image Alt | `Managing reviews and feedback` |
| Image File | `static/images/undraw_decide_g91m.svg` |

**Steps:**

| # | Title | Description |
|---|---|---|
| 1 | `Claim Your Business` | `Search for your business and verify ownership. It only takes a few clicks to get started.` |
| 2 | `Engage Customers` | `Respond to reviews, answer questions, and show customers you value their feedback.` |
| 3 | `Grow Your Reputation` | `Watch your ratings climb and attract more customers with a stellar online presence.` |

### 2.5 Why Choose Us ✏️
**Template:** `templates/business/components/dashboard-preview.html`

| Element | Current Text |
|---|---|
| Section Heading | `Why Choose Us` |
| Section Subtitle | `Everything you need at a glance. Reviews, analytics, customer insights, and more. All in one powerful dashboard.` |
| Image Alt | `Analytics dashboard with data charts` |
| Image File | `static/images/undraw_financial-data_lbci.svg` |

**Benefit Items:**

| # | Title | Description |
|---|---|---|
| 1 | `Track every view and click` | `See exactly how customers find you and what actions they take on your listing.` |
| 2 | `Sentiment at a glance` | `AI-powered breakdown of what customers love and where you can improve.` |
| 3 | `Real-time notifications` | `Get instant alerts when new reviews come in so you can respond while it matters.` |

### 2.6 Pricing ✅
**Template:** `templates/business/components/pricing.html`
**Model:** `Plan` (Admin → Plans)

| Element | Current Text |
|---|---|
| Section Label | `Pricing` |
| Section Heading | `Simple, transparent pricing` |
| Section Subtitle | `Start free and upgrade as you grow. No hidden fees, cancel anytime.` |
| Plan Descriptions | `For businesses just getting started` / `For growing businesses` / `For large organizations` |
| Most Popular Badge | `Most Popular` (shown on PRO plan) |
| Free CTA | `Get Started` |
| Pro CTA | `Start Free Trial` |
| Enterprise CTA | `Contact Sales` |

> Plan name, price, feature limits are ✅ dynamic from `Plan` model.
> Plan description text and CTA labels are ✏️ hardcoded.

### 2.7 Partners ✅ (FIXED — now uses Partner model)
**Template:** `templates/business/components/partners.html`
**Model:** `Partner` (Admin → Partners)

| Element | Current Text |
|---|---|
| Section Label | `Our Partners` |
| Section Heading | `Trusted by industry leaders` |
| Section Subtitle | `We work with leading companies and organizations to deliver the best experience for businesses everywhere.` |
| Trust Footer | `Integrating with the tools you already use to grow your business` |
| Empty State | `Partners coming soon.` |

> Previously hardcoded SVG logos for Google, Stripe, Shopify, HubSpot, Slack, Mailchimp.
> Now loops through `Partner` objects from database.
>
> **To populate:** Admin → Partners → Add Partner with:
> - `name`: e.g. "Google"
> - `logo_svg`: Paste inline SVG markup (preferred for crisp rendering)
> - OR `logo`: Upload a PNG/SVG image file
> - `website`: Optional URL
> - `is_active`: ✓
> - `sort_order`: Controls display order

### 2.8 Testimonials ✅ (FIXED — now uses Testimonial model)
**Template:** `templates/business/components/testimonials.html`
**Model:** `Testimonial` (Admin → Testimonials)

| Element | Current Text |
|---|---|
| Section Label | `Testimonials` |
| Section Heading | `Loved by business owners` |
| Section Subtitle | `See what businesses are saying about their experience with our platform.` |
| Empty State | `Testimonials coming soon.` |

> Previously hardcoded 3 testimonials. Now loops through `Testimonial` objects.
>
> **To populate:** Admin → Testimonials → Add with:
> - `author_name`: e.g. "Amara O."
> - `author_title`: e.g. "CEO, Bloom Restaurants"
> - `content`: The quote text
> - `rating`: 1–5 stars
> - `avatar_color_from`: Tailwind color e.g. "primary"
> - `avatar_color_to`: Tailwind color e.g. "green-600"
> - `is_active`: ✓
> - `sort_order`: Controls display order
>
> **Sample data (from previous hardcoded version):**
>
> | Author | Title | Quote | Rating | Colors |
> |---|---|---|---|---|
> | Amara O. | CEO, Bloom Restaurants | Since joining the platform, our customer inquiries have increased by 40%. The dashboard makes it so easy to track everything. | 5 | primary → green-600 |
> | Kevin T. | Founder, TechSpot Solutions | The verified badge gave us instant credibility. Customers trust us more, and we've seen a 25% boost in conversions. | 5 | blue-400 → blue-600 |
> | Lisa M. | Director, GreenLeaf Wellness | Responding to reviews directly has transformed how we handle customer relationships. The analytics are incredibly insightful. | 5 | purple-400 → purple-600 |

### 2.9 CTA / Get Started ✏️
**Template:** `templates/business/components/cta.html`

| Element | Current Text |
|---|---|
| Section Heading | `Ready to grow your business?` |
| Section Subtitle | `Join thousands of businesses already using our platform to build trust and attract more customers.` |
| Input Placeholder | `Enter your work email` |
| Button Text | `Start Free Trial` |
| Trust Badge 1 | `No credit card required` |
| Trust Badge 2 | `Cancel anytime` |
| Trust Badge 3 | `Free forever plan` |

---

## 3. Admin-Editable Models Reference

### SiteSettings (singleton — injected into every page via context processor)

| Field | Default | Used In |
|---|---|---|
| `site_name` | `MyNaijaGuide` | Base template, page titles |
| `site_tagline` | `Trusted Business Reviews` | Meta tags |
| `logo` | — | Header/footer |
| `logo_alt` | `MyNaijaGuide` | Image alt text |
| `footer_description` | `Your trusted business review platform. Discover, review, and connect with businesses worldwide.` | Footer |
| `copyright_text` | `MyNaijaGuide. All rights reserved.` | Footer |
| `twitter_url` | — | Footer social links |
| `facebook_url` | — | Footer social links |
| `instagram_url` | — | Footer social links |
| `linkedin_url` | — | Footer social links |
| `footer_email` | — | Footer contact |
| `review_moderation_enabled` | `False` | Controls review visibility |

### HeroContent (singleton)

| Field | Default |
|---|---|
| `heading_line1` | `Every Review Builds` |
| `heading_highlight` | `Trust.` |
| `subheading` | `Read honest reviews, discover top-rated businesses, and share your experience with a global community.` |
| `search_placeholder` | `Search businesses, services...` |
| `stat1_value` | `50K+` |
| `stat1_label` | `Reviews` |
| `stat2_value` | `10K+` |
| `stat2_label` | `Businesses` |
| `stat3_value` | `500+` |
| `stat3_label` | `Cities` |

### Partner

| Field | Notes |
|---|---|
| `name` | Display name |
| `logo` | Image upload |
| `logo_svg` | Inline SVG markup (preferred) |
| `website` | Optional link |
| `is_active` | Show/hide |
| `sort_order` | Display order |

### Testimonial

| Field | Notes |
|---|---|
| `author_name` | e.g. "Amara O." |
| `author_title` | e.g. "CEO, Bloom Restaurants" |
| `content` | Quote text |
| `rating` | 1–5 stars |
| `avatar_color_from` | Tailwind gradient start color |
| `avatar_color_to` | Tailwind gradient end color |
| `is_active` | Show/hide |
| `sort_order` | Display order |

### Plan

| Field | Notes |
|---|---|
| `name` | Plan name (Free, Pro, Enterprise) |
| `tier` | FREE / PRO / ENTERPRISE |
| `price_monthly` | Monthly price |
| `review_replies_per_month` | -1 = unlimited |
| `email_invites_per_month` | 0 = disabled |
| `team_members` | Max team members |
| `has_analytics` | Boolean |
| `has_verified_badge` | Boolean |
| `has_competitor_benchmarking` | Boolean |
| `has_api_access` | Boolean |
| `has_export` | Boolean |
| `has_qr_code` | Boolean |
| `is_active` | Show/hide |
| `sort_order` | Display order |

---

## Quick Checklist — What to Review

### Consumer Home Page (`/`)
- [ ] "Explore Businesses" — heading & subtitle
- [ ] "Top Rated" — heading & subtitle
- [ ] "Browse by City" — heading & subtitle
- [ ] "Recent Reviews" — heading & subtitle
- [ ] "Three simple steps to better decisions" — heading
- [ ] Step titles: "Search", "Read & Compare", "Leave a Review"
- [ ] Step descriptions (3)
- [ ] "Own a business? Get discovered." — CTA copy
- [ ] "Stay in the loop" — newsletter heading & subtitle
- [ ] "No spam, ever. Unsubscribe anytime." — disclaimer

### Business Landing Page (`/for-business/`)
- [ ] "Take control of your online reputation" — hero headline
- [ ] Hero subtitle
- [ ] "Start Free Trial" / "See How It Works" — CTA buttons
- [ ] Trust signals (3): "Free forever plan", "No credit card needed", "Setup in 2 minutes"
- [ ] "Everything you need to grow" — features heading
- [ ] Feature cards (6 titles + 6 descriptions)
- [ ] "Get started in minutes" — how it works heading
- [ ] How it works steps (3 titles + 3 descriptions)
- [ ] "Why Choose Us" — heading & subtitle
- [ ] Benefit items (3 titles + 3 descriptions)
- [ ] "Simple, transparent pricing" — heading & subtitle
- [ ] Plan descriptions (3)
- [ ] "Our Partners" / "Trusted by industry leaders" — heading
- [ ] "Loved by business owners" — testimonials heading
- [ ] "Ready to grow your business?" — CTA heading & subtitle
- [ ] Trust badges (3): "No credit card required", "Cancel anytime", "Free forever plan"
