# MyNaijaGuide — Complete Feature List

> **What is MyNaijaGuide?**
> A website where people can find businesses, read reviews from other customers, and write their own reviews. Business owners can claim their listing, manage reviews, and grow their reputation. Think of it like "Yelp" or "Trustpilot" but built for a global audience with Nigerian roots.

---

## 🟢 Features for Regular Users (Consumers)

These are features available to anyone who signs up as a customer/consumer.

### Account & Identity

| Feature | What it does |
|---|---|
| **Sign Up** | Create a free account with email, first name, last name, and password. |
| **Email Verification (OTP)** | After signing up, you get a 6-digit code sent to your email to prove you own that email address. The code expires after 10 minutes. |
| **Login** | Log in with your email and password. |
| **Profile Page** | View and edit your name, phone number, and avatar (profile photo). Also shows your recent reviews. |
| **Settings Page** | Change your name, phone, country, language, avatar, password, or delete your account entirely. |
| **Identity Verification** | Upload a government ID and a selfie photo. The admin reviews it within 1–2 days. Once approved, your reviews get a "Verified" badge — this tells other people that a real human wrote the review. |
| **Password Change** | Change your password from the Settings page. |
| **Force Password Change** | If your account was created by an admin (e.g., as a team member), you'll be asked to set a new password on first login. |

### Discovering Businesses

| Feature | What it does |
|---|---|
| **Homepage** | The main page showing top-rated businesses, best in a category, recent reviews, popular categories, and city browsing. |
| **Browse Page** | Search all businesses by name, city, or description. Filter by category and minimum rating. Sort by most-reviewed, highest-rated, newest, or alphabetically. Results are paginated (12 per page). |
| **Categories Page** | See all business categories (like "Restaurants & Food", "Hotels & Accommodation", etc.) with a count of how many businesses are in each one. |
| **Business Detail Page** | View a single business's full profile — cover image, logo, description, address, phone, email, website, map, opening hours, rating breakdown (bar chart showing how many 1-star, 2-star, etc.), all reviews, and similar businesses in the same category. |
| **Search (Hero)** | A search bar on the homepage that lets you quickly search for businesses. |
| **Browse by City** | See which cities have the most businesses and jump directly to browse businesses in that city. |

### Writing & Managing Reviews

| Feature | What it does |
|---|---|
| **Write a Review** | Search for a business, give it 1–5 stars, write a title and description, and optionally upload up to 5 photos. You must be logged in. You can only review a business once. |
| **My Reviews** | See all the reviews you've written, with stats (total count, average rating). Paginated, 10 per page. |
| **Edit a Review** | Change the rating, title, or content of a review you wrote. |
| **Delete a Review** | Permanently remove a review you wrote. |
| **Mark Review as Helpful** | Click "Helpful" on someone else's review. Click again to undo. Works without page reload (AJAX). |
| **Report a Review** | Flag a review as spam, offensive, wrong business, conflict of interest, or other. Each user can only report a review once. |
| **Review via Invitation** | If a business sends you an email invitation, click the link to write a review directly. If you're not logged in yet, the review is saved while you sign up, then submitted automatically. |
| **Review via Link** | Businesses can share a custom review link (e.g., `/r/my-business/`). Anyone with the link can write a review. Visit counts and reviews-from-link counts are tracked. |

### Other User Features

| Feature | What it does |
|---|---|
| **Photo Lightbox** | On the business detail page, click any review photo to view it in a full-screen overlay. Navigate between photos with arrows. |
| **Cookie Consent Banner** | A small popup at the bottom asking you to accept cookies. Remembers your choice. |

---

## 🔵 Features for Business Owners

These are features for users who sign up as a "Business" account. They get access to a full dashboard to manage their business listing.

### Getting Started

| Feature | What it does |
|---|---|
| **Business Sign Up** | Create a business account (separate from consumer signup). Creates a user plus a Business Profile record. |
| **Business Login** | A dedicated login page for business users. After login, redirects to the dashboard. Prompts verification if business is not yet verified. |
| **Business Landing Page** | A marketing page at `/for-business/` that shows features, pricing plans, how it works, partner logos, testimonials, and stats (total businesses, reviews, claimed businesses, satisfaction rate). |

### Dashboard

| Feature | What it does |
|---|---|
| **Dashboard Overview** | The main dashboard screen showing: a greeting (good morning/afternoon/evening), total reviews, average rating, reviews this month, unreplied review count, invite stats, rating distribution, a bar chart of monthly reviews (last 6 months), a sentiment donut chart (positive/neutral/negative), and the 5 most recent reviews. |
| **Dashboard Reviews** | See all reviews for your business. Filter by star rating or status (replied, unreplied, pending approval, rejected). Reply to reviews individually. Approve or reject reviews (if moderation is on). Shows example reviews if your business has none yet. Reply count is limited by your subscription plan. |
| **Get Reviews** | Two ways to collect reviews: (1) Send email invitations by pasting customer emails (up to 50 at a time, limited by plan). (2) Share a custom review link that anyone can use. Shows history of sent invitations and remaining invite quota. |
| **Analytics** | (Pro plan only) Deep performance insights: review volume trends (monthly and weekly charts), rating trends over time, response rate percentage, sentiment breakdown (positive/neutral/negative), rating distribution bar chart, invitation funnel (sent → opened → completed), 30-day comparison (reviews this month vs. last month, rating change), and top keywords found in reviews. |
| **Business Profile** | Edit your business name, description, category, address, city, state, phone, email, website, logo, and cover image. Changes to the name automatically generate a new URL slug. |
| **Business Settings** | Configure notification preferences (new review alerts, invitation alerts, weekly digest) and set up auto-reply (automatically reply to every new review with a preset message). |
| **Verify Business** | Get a "Verified" badge by proving you own a professional business email (not Gmail, Yahoo, etc.). The system sends an OTP code to your business email, and you enter it to verify. |
| **Team Management** | Invite team members by email with roles: Admin (full access), Manager (can manage reviews and invites), or Viewer (read-only). Each invite creates a user account with a temporary password and sends a link. Owners can remove members, change roles, or resend invitations. Team size is limited by the subscription plan. |
| **Manage Plan** | View available subscription plans (Free, Pro, Enterprise), compare features, and upgrade or downgrade. Shows current plan and billing cycle (monthly/yearly). |
| **Review Widgets** | (Pro plan only) Get embeddable HTML/JS code to show your reviews on your own website. Live preview available. Shows review count, average rating, and latest reviews in a widget format. |
| **QR Code** | (Pro plan only) Generate a custom QR code that links to your review page. Customize colors, size, and border. Download as PNG. |
| **Export** | (Pro plan only) Export all your reviews as a CSV or PDF file for offline analysis or reporting. PDF includes a formatted table with date, author, rating, and title. |

### Subscription & Payments

| Feature | What it does |
|---|---|
| **Three Plans** | **Free**: 5 review replies/month, 1 team member, basic features. **Pro**: More replies, email invites, analytics, widgets, QR codes, export, verified badge. **Enterprise**: Unlimited everything, API access, competitor benchmarking, sentiment analysis. |
| **Paystack Payments** | When upgrading to a paid plan, you're redirected to Paystack (a Nigerian payment gateway like Stripe) to pay with card. After payment, your subscription is activated automatically. |
| **Monthly/Yearly Billing** | Choose to pay monthly or yearly (yearly is cheaper). |
| **Downgrade to Free** | Switch back to the Free plan at any time without payment. |
| **Webhook** | Paystack can notify the system about payment events (placeholder, ready for production). |

---

## 🔴 Features for Super Admin (Site Administrator)

The super admin manages the entire platform through Django's built-in admin panel at `/admin/`, enhanced with the Jazzmin theme for a modern look.

### Content Management

| Feature | What it does |
|---|---|
| **Manage Businesses** | Create, edit, or delete any business listing. View all fields including ratings, review counts, verification status, and ownership. |
| **Manage Categories** | Create, edit, or delete business categories. Set icons, descriptions, sort order, and active/inactive status. |
| **Manage Reviews** | View, approve, reject, or delete any review. See the author, rating, content, verification status, and attached images. |
| **Manage Review Reports** | Review flagged reports from users. Mark as reviewed, resolved, or dismissed. |
| **Manage Review Invitations** | See all email invitations sent by businesses. Track status (pending, sent, opened, completed, failed). |
| **Manage Review Links** | See all custom review links, their visit counts, and reviews generated from each link. |

### User Management

| Feature | What it does |
|---|---|
| **Manage Users** | View all user accounts. See user type (consumer/business), verification status, email verified status. Create, edit, or delete accounts. |
| **Identity Verifications** | Review submitted ID documents and selfies. Approve or reject identity verification requests. |
| **Team Members** | View all team member invitations across all businesses. |

### Platform Settings

| Feature | What it does |
|---|---|
| **Site Settings** | Change the site name, tagline, logo, footer text, social media links, contact email, and toggle review moderation (when on, all new reviews need admin approval before appearing publicly). |
| **Hero Content** | Edit the homepage hero section text, search placeholder, and stat labels/values. |
| **Partners** | Add, edit, or remove partner logos shown on the business landing page. |
| **Testimonials** | Add, edit, or remove customer testimonials shown on the business landing page. |
| **Subscription Plans** | Create or edit pricing plans. Set prices, limits (replies, invites, team members), and toggle feature flags (analytics, widgets, export, etc.). |
| **Subscriptions** | View all active subscriptions. See which user is on which plan, billing cycle, and status. |

### SEO & Technical

| Feature | What it does |
|---|---|
| **Sitemap** | Auto-generated `sitemap.xml` listing all businesses, categories, and static pages for search engines like Google. |
| **Robots.txt** | Tells search engine crawlers which pages to index. |
| **Admin Search** | Quickly search across users, businesses, and reviews from the admin dashboard. |

---

## 🟡 API (For Developers)

The platform also has a REST API for mobile apps or third-party integrations.

| Endpoint Group | What it does |
|---|---|
| **Auth API** (`/api/v1/auth/`) | Register, login, refresh JWT tokens. |
| **Reviews API** (`/api/v1/reviews/`) | List, create, and manage reviews programmatically. |
| **Businesses API** (`/api/v1/businesses/`) | List, search, and view business details via API. |
| **Subscriptions API** (`/api/v1/subscriptions/`) | Manage subscription status via API. |
| **Pages API** (`/api/v1/pages/`) | Fetch homepage content, categories, and settings via API. |
| **Business Search** (`/reviews/api/business-search/`) | Live search-as-you-type API for business names (used in the "Write a Review" page). |
| **Best In Category** (`/api/best-in/`) | Get top-rated businesses for a specific category (used by homepage JS). |
| **Cities by Country** (`/api/cities/`) | Get popular cities with business counts for a given country. |

---

## 📧 Email Notifications

The platform sends the following emails automatically:

| Email | When it's sent | Who receives it |
|---|---|---|
| **OTP Verification Code** | After signup or business email verification | The user/business |
| **New Review Alert** | When a new review is posted | The business owner (if notifications are on) |
| **Reply Notification** | When a business replies to your review | The review author |
| **Review Invitation** | When a business invites a customer to review | The customer |
| **Invitation Reminder** | Follow-up for pending invitations | The customer |
| **Team Invite** | When a business owner invites a team member | The invited person |
