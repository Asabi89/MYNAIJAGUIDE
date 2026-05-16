# MyNaijaGuide — Template-by-Template Breakdown

> This document lists every page (template) in the project and describes what each section on the page does.

---

## 📐 Base Templates (Shared Layouts)

### `base.html`
The main wrapper used by all public pages. Everything else is inserted inside it.

- **Head** — Page title, CSS files (Tailwind), favicon, meta tags.
- **Header** (from `partials/header.html`) — Logo, navigation links, login/signup buttons.
- **Content Block** — Where each page inserts its own content.
- **Footer** (from `partials/footer.html`) — Site description, navigation links, social icons, copyright.
- **Cookie Consent** (from `partials/cookie_consent.html`) — Bottom popup asking to accept cookies.

### `base_auth.html`
A simpler layout used for login/signup pages. Centered card with no header/footer distractions.

### `base_business.html`
Layout for the "For Business" marketing pages. Uses its own header and footer.

- **Header** (from `partials/business_header.html`) — Business-focused navigation with "Get Started" CTA.
- **Footer** (from `partials/business_footer.html`) — Business-focused footer links.

### `dashboard/base_dashboard.html`
Layout for all business dashboard pages. Has a sidebar and top bar.

- **Sidebar** — Navigation with links to Overview, Reviews, Get Reviews, Analytics, Profile, Settings, Verify Business, Widgets, Team, QR Code, Export, and Plan Management. Shows upgrade badges for Pro-only features.
- **Top Bar** — Business name, user avatar, mobile menu toggle.
- **Content Area** — Where each dashboard page inserts its content.

---

## 🏠 Public Pages

### `pages/home.html` — Homepage

| Section | What it shows |
|---|---|
| **Hero** (from `components/hero.html`) | Big headline ("Every Review Builds Trust"), search bar, and three stats counters (total reviews, total businesses, total cities) with animated counting. |
| **Explore Categories** (from `components/explore.html`) | Grid of category cards (e.g., Restaurants, Hotels, Tech). Each shows the category icon and number of businesses. Click to browse that category. |
| **Top Rated** (from `components/most-visited.html`) | Four cards showing the highest-rated businesses on the platform. Each card has a cover image, logo, name, category, star rating, and review count. |
| **Best In [Category]** (from `components/best-in.html`) | Three cards showing the best businesses in the most popular category. Personalises automatically — if a visitor frequently browses "Hotels", it switches from the default category to Hotels. |
| **Recent Reviews** (from `components/recent-reviews.html`) | Horizontal scrolling ticker of the 20 most recent reviews. Shows the reviewer's name, rating stars, review snippet, business name, and time ago. |
| **How It Works** (from `components/how-it-works.html`) | Three-step explainer: (1) Search for a business, (2) Read real reviews, (3) Share your experience. |
| **Browse by City** (from `components/browse-by-city.html`) | Grid of popular cities with business counts. Switches country based on a dropdown (defaults to Nigeria). |
| **Business CTA** (from `components/business-cta.html`) | Banner encouraging business owners to claim their listing. |
| **Newsletter** (from `components/newsletter.html`) | Email signup form for a newsletter (UI only). |

### `pages/browse.html` — Browse All Businesses

| Section | What it shows |
|---|---|
| **Header** | Title "Browse Businesses" with total count. |
| **Filters Bar** | Search box, category dropdown, minimum rating dropdown, sort dropdown (most-reviewed, highest-rated, newest, A-Z). |
| **Business Cards Grid** | Cards arranged in a 3-column grid. Each card has: cover image with rounded top corners, logo overlay, business name, category, star rating, review count, and city location. |
| **Pagination** | Page numbers at the bottom (12 businesses per page). Previous/Next navigation. |
| **Empty State** | Message shown when no businesses match the search/filter criteria. |

### `pages/categories.html` — All Categories

| Section | What it shows |
|---|---|
| **Header** | Title "Browse Categories" with total category and business counts. |
| **Category Grid** | Cards for each category showing: icon, name, description, business count, and a "Browse →" link. |

### `pages/about.html` — About Us

| Section | What it shows |
|---|---|
| **Hero** | "About MyNaijaGuide" heading with mission statement. |
| **Stats** | Total reviews, businesses, and cities. |
| **Story** | Description of the platform's purpose and values. |

### `pages/help.html` — Help Centre

| Section | What it shows |
|---|---|
| **Topics** | Common help topics: how to write a review, how to claim a business, how ratings work, etc. |

### `pages/faq.html` — FAQ

| Section | What it shows |
|---|---|
| **Accordion** | Frequently asked questions with expandable answers. |

### `pages/terms.html` — Terms of Service

| Section | What it shows |
|---|---|
| **Legal Text** | Full terms and conditions for using the platform. |

### `pages/cookies.html` — Cookie Policy

| Section | What it shows |
|---|---|
| **Policy Text** | Details about what cookies the site uses and why. |

---

## 👤 Account Pages

### `accounts/consumer_signup.html` — Consumer Sign Up

| Section | What it shows |
|---|---|
| **Form** | Fields for first name, last name, email, password, and confirm password. |
| **Links** | Link to login if already have an account. Link to business signup. |

### `accounts/business_signup.html` — Business Sign Up

| Section | What it shows |
|---|---|
| **Form** | Fields for company name, contact name, email, password. Creates both a user account and a business profile. |
| **Links** | Link to login. Link to consumer signup. |

### `accounts/login.html` — Consumer Login

| Section | What it shows |
|---|---|
| **Form** | Email and password fields. |
| **Links** | Link to signup. Link to business login. |

### `accounts/business_login.html` — Business Login

| Section | What it shows |
|---|---|
| **Form** | Email and password fields, styled for business users. |
| **Links** | Link to business signup. |

### `accounts/verify_email.html` — Email Verification

| Section | What it shows |
|---|---|
| **OTP Input** | Six-digit code input field. Shows the email the code was sent to. |
| **Resend** | Button to resend the verification code. |
| **Error** | Message shown if the code is wrong or expired. |

### `accounts/force_change_password.html` — Forced Password Reset

| Section | What it shows |
|---|---|
| **Form** | New password and confirm password fields. Shown when an admin-created account logs in for the first time. |

### `accounts/profile.html` — User Profile

| Section | What it shows |
|---|---|
| **Profile Card** | Avatar, name, email, phone. Edit button to update details. |
| **Avatar Upload** | Change your profile picture. |
| **Recent Reviews** | The last 5 reviews you've written. |
| **Stats** | Total number of reviews you've written. |

### `accounts/settings.html` — User Settings

| Section | What it shows |
|---|---|
| **Profile Section** | Edit name, phone, country, language, avatar. |
| **Security Section** | Change password (requires current password). |
| **Identity Verification** | Status of your ID verification (not submitted / pending / approved / rejected). Link to submit. |
| **Danger Zone** | Delete account button (requires password confirmation). |

### `accounts/verify_identity.html` — Identity Verification

| Section | What it shows |
|---|---|
| **Upload Form** | Two file upload fields: government ID document and a selfie photo. |
| **Status** | Shows current verification status if already submitted. |

---

## ⭐ Review Pages

### `reviews/write-review.html` — Write a Review

| Section | What it shows |
|---|---|
| **Business Search** | Live search-as-you-type to find the business you want to review. Shows business name, logo, and category in dropdown results. |
| **Rating** | Five clickable stars to set your rating (1–5). |
| **Title** | Optional text field for a review headline. |
| **Content** | Text area for the full review body. |
| **Photos** | Upload up to 5 images with your review. |
| **Submit** | Button to post the review. Shows errors inline if validation fails. |

### `reviews/my-reviews.html` — My Reviews

| Section | What it shows |
|---|---|
| **Stats Bar** | Total reviews written and average rating given. |
| **Review List** | Each review shows: business name, rating stars, title, content snippet, date, and whether the business replied. |
| **Actions** | Edit or delete buttons on each review. |
| **Pagination** | 10 reviews per page. |

### `reviews/edit-review.html` — Edit a Review

| Section | What it shows |
|---|---|
| **Form** | Pre-filled rating, title, and content from the existing review. Same layout as write-review but for editing. |

### `reviews/report.html` — Report a Review

| Section | What it shows |
|---|---|
| **Reason Dropdown** | Choose why you're reporting: spam, offensive, conflict of interest, wrong business, or other. |
| **Details** | Optional text area for additional explanation. |

### `reviews/invitation-review.html` — Review from Email Invitation

| Section | What it shows |
|---|---|
| **Business Info** | Shows which business invited you to review, with their logo and name. |
| **Review Form** | Same as write-review (stars, title, content). |
| **Auth Prompt** | If not logged in, shows login/signup buttons after filling the form. Your review is saved and auto-submitted after you sign up. |

### `reviews/review-link.html` — Review from Shared Link

| Section | What it shows |
|---|---|
| **Business Info** | Shows the business profile (name, logo, rating). |
| **Review Form** | Stars, title, content — same as write-review. |
| **Auth Prompt** | Same as invitation-review: login/signup prompt if not authenticated. |

---

## 📊 Business Dashboard Pages

### `dashboard/overview.html` — Dashboard Home

| Section | What it shows |
|---|---|
| **Greeting** | "Good morning/afternoon/evening, [Name]" |
| **Stat Cards** | Four cards: Total Reviews, Average Rating, Reviews This Month, Unreplied Reviews. |
| **Monthly Bar Chart** | Bar chart showing review volume for the last 6 months. |
| **Sentiment Donut** | Pie/donut chart: positive (4-5 stars), neutral (3 stars), negative (1-2 stars). |
| **Recent Reviews** | The 5 most recent reviews with rating, title, snippet, and reply status. |
| **Invite Stats** | Number of invitations sent and completed. |

### `dashboard/reviews.html` — Manage Reviews

| Section | What it shows |
|---|---|
| **Stats Header** | Total reviews, average rating, replied count, unreplied count, pending approval count. |
| **Filter Bar** | Filter by star rating (1-5) or status (replied/unreplied/pending/rejected). |
| **Review Cards** | Each review shows: author name, verified badge (if applicable), rating stars, date, title, content, photos, and helpful vote count. |
| **Reply Box** | Text area to write a reply (shown per review). |
| **Moderation** | Approve/Reject buttons if review moderation is turned on. |
| **Example Reviews** | If you have no real reviews yet, shows 5 example reviews to demonstrate how the page will look. |

### `dashboard/get_reviews.html` — Get More Reviews

| Section | What it shows |
|---|---|
| **Email Invitations** | Text area to paste customer email addresses (one per line). Sends review invitation emails. Shows remaining invite quota. |
| **Review Link** | Your custom shareable link (e.g., `mynaijaguide.com/r/your-business/`). Copy button. |
| **Invitation History** | Table of all sent invitations with customer email, status (sent/opened/completed), and date. |

### `dashboard/analytics.html` — Performance Analytics

| Section | What it shows |
|---|---|
| **KPI Cards** | Total reviews, average rating, response rate, reviews this month (with 30-day comparison arrows showing increase/decrease). |
| **Review Volume Chart** | Line/bar chart of monthly review volume over 12 months. Toggle between monthly and weekly view. |
| **Rating Trend** | Line chart showing average rating per month over 12 months. |
| **Rating Distribution** | Horizontal bar chart: how many 5-star, 4-star, 3-star, 2-star, 1-star reviews. |
| **Sentiment Breakdown** | Donut chart: positive, neutral, negative percentages. |
| **Response Stats** | Replied vs. unreplied count and response rate percentage. |
| **Invitation Funnel** | Funnel chart: invitations sent → opened → completed. |
| **Top Keywords** | Most frequently used words in your reviews (excluding common words like "the", "and", etc.). |

### `dashboard/profile.html` — Edit Business Profile

| Section | What it shows |
|---|---|
| **View Mode** | Displays all business details (name, category, description, address, contact info, logo, cover image) in a read-only card. |
| **Edit Mode** | Same fields as a form, with category dropdown, file upload for logo and cover image. |

### `dashboard/settings.html` — Business Settings

| Section | What it shows |
|---|---|
| **Notifications** | Checkboxes to toggle: new review alerts, new invitation alerts, weekly digest emails. |
| **Auto-Reply** | Toggle switch to enable/disable auto-reply. Text area for the auto-reply message template. |

### `dashboard/verify_business.html` — Business Verification

| Section | What it shows |
|---|---|
| **Step 1** | Enter your professional business email (Gmail/Yahoo not allowed). |
| **Step 2** | Enter the 6-digit verification code sent to that email. |
| **Success** | Shows "Verified" badge once complete. |
| **Info** | Explains why verification matters (builds trust, gets a badge). |

### `dashboard/team.html` — Team Management

| Section | What it shows |
|---|---|
| **Invite Form** | Email, name, and role dropdown (Admin/Manager/Viewer). |
| **Team Table** | List of all team members with name, email, role, status (pending/active/revoked), and join date. |
| **Actions** | Remove member, change role (owner only), resend invite (for pending members). |
| **Limit Notice** | Shows current count vs. plan limit (e.g., "2 of 5 team members"). |

### `dashboard/manage_plan.html` — Subscription Plans

| Section | What it shows |
|---|---|
| **Plan Cards** | Three cards (Free, Pro, Enterprise) showing price, features included/excluded, and current plan indicator. |
| **Billing Toggle** | Switch between monthly and yearly pricing. |
| **Action Buttons** | "Current Plan" badge, "Upgrade" or "Downgrade" buttons. |

### `dashboard/widgets.html` — Embeddable Widgets

| Section | What it shows |
|---|---|
| **Live Preview** | A mock-up of what the review widget looks like when embedded on an external website. |
| **Embed Code** | Copy-paste HTML/JS snippet to add to your website. |
| **Customisation** | Options for widget style and which reviews to show. |

### `dashboard/qr_code.html` — QR Code Generator

| Section | What it shows |
|---|---|
| **Preview** | Live preview of the QR code linking to your review page. |
| **Customisation** | Color pickers for foreground and background, size slider, border slider. |
| **Download** | Button to download the QR code as a PNG image. |

### `dashboard/export.html` — Export Reviews

| Section | What it shows |
|---|---|
| **Summary** | Total reviews, average rating, date range. |
| **Download Buttons** | "Download CSV" and "Download PDF" buttons. |

---

## 🏢 Business Landing Page

### `business/landing.html` — "For Business" Marketing Page

| Section (Component) | What it shows |
|---|---|
| **Hero** (`components/hero.html`) | Big headline for business owners, CTA button to sign up, preview images. |
| **Stats Bar** (`components/stats-bar.html`) | Total businesses, total reviews, claimed businesses, customer satisfaction percentage. |
| **Features** (`components/features.html`) | Grid of feature highlights: review management, analytics, verified badge, team collaboration, etc. |
| **How It Works** (`components/how-it-works.html`) | Step-by-step: Claim your business → Manage reviews → Grow your reputation. |
| **Dashboard Preview** (`components/dashboard-preview.html`) | Screenshot/mockup of what the dashboard looks like. |
| **Pricing** (`components/pricing.html`) | Three plan cards with pricing and feature comparison. |
| **Partners** (`components/partners.html`) | Logos of partner companies. |
| **Testimonials** (`components/testimonials.html`) | Quotes from happy business customers with ratings. |
| **CTA** (`components/cta.html`) | Final call-to-action banner to sign up. |

---

## 📧 Email Templates

### `accounts/emails/otp_email.html`
The email containing the 6-digit verification code. Branded design with the code prominently displayed.

### `accounts/emails/team_invite.html`
Email sent to invited team members with their temporary login credentials and an "Accept Invitation" link.

### `reviews/emails/new_review.html`
Notification email to the business owner when they receive a new review. Shows the rating, reviewer name, and a link to the dashboard.

### `reviews/emails/reply_received.html`
Email to the review author when the business replies. Shows the reply content and a link to view it.

### `reviews/emails/invitation.html`
Email sent to customers inviting them to leave a review. Contains a direct link to the review form.

### `reviews/emails/invitation_reminder.html`
Follow-up email for customers who haven't completed their review invitation.

---

## 🔧 Shared Partials

| Partial | What it does |
|---|---|
| `partials/header.html` | Site navigation bar for public pages. Logo, nav links, login/signup buttons. Mobile hamburger menu. |
| `partials/footer.html` | Site footer with about text, quick links, legal links, social media icons, copyright. |
| `partials/business_header.html` | Navigation bar for the "For Business" pages. Different styling and links than the public header. |
| `partials/business_footer.html` | Footer for business marketing pages. |
| `partials/cookie_consent.html` | Small popup at the bottom of the page asking visitors to accept cookies. |
