# MyNaijaGuide — How Everything Works (Plain English)

> This explains how the main features work under the hood, written for someone who is **not** a programmer.

---

## 🔐 How Accounts Work

### Signing Up
When someone clicks "Sign Up", the website saves their name, email, and password into the database (like a digital filing cabinet). Passwords are never stored as plain text — they are scrambled using a one-way encryption so even the site owner cannot read them.

After signing up, the system creates a random 6-digit code (like **482917**) and sends it to the person's email. This code expires after **10 minutes**. The user enters this code on the verification page to prove they actually own that email address. Once verified, they are automatically logged in.

There are two types of accounts:
- **Consumer**: Regular users who browse and write reviews.
- **Business**: Business owners who manage a business listing and get a dashboard.

### Logging In
The website checks if the email exists and if the scrambled version of the password matches. If yes, it creates a "session" — think of it like a wristband at a concert that lets the bouncer know you've already been checked in. This session stays active until you log out or close the browser.

### Identity Verification
Users can upload a government ID and a selfie. The admin manually reviews these documents (this is not automatic). Once approved, the user's reviews show a "Verified" badge, which tells other users "this review was written by a real person whose identity was checked."

---

## 🏢 How Businesses Work

### Creating a Business Listing
When someone signs up as a business, the system creates:
1. A **User account** (email + password)
2. A **Business Profile** (company name, website, job title)
3. A **Business listing** (the public page that customers see)

The business listing gets a unique URL based on its name. For example, "The Golden Fork" becomes `/business/the-golden-fork/`. If that URL is already taken, the system adds a number (like `/business/the-golden-fork-2/`).

### Business Verification
Businesses can earn a green "Verified" badge. Here's how:
1. The owner enters their **professional** business email (must be something like `you@yourbusiness.com`, not Gmail or Yahoo).
2. The system sends a 6-digit code to that email.
3. The owner enters the code.
4. If correct, the business is marked as verified, and a badge appears on their public profile.

This prevents anyone from falsely claiming to own a business.

### Categories
Every business belongs to a category (Restaurants, Hotels, Tech, etc.). Categories are created by the admin and have icons. When you browse businesses, you can filter by category. "Similar Businesses" on a business detail page shows other businesses in the same category.

### Business Hours & Location
Businesses can set their address, city, state, and country. If the address is provided, the detail page shows a Google Maps embed of the location. If exact GPS coordinates (latitude/longitude) are available, the map uses those for a more precise pin.

---

## ⭐ How Reviews Work

### Writing a Review
1. The user searches for a business using a live search (as you type, results appear).
2. They select the business, choose 1-5 stars, write a title and description.
3. Optionally, they upload up to 5 photos.
4. When they click "Submit", the system:
   - Saves the review to the database.
   - Checks if the user has a verified identity (if yes, the review gets a "Verified" badge).
   - Checks if review moderation is turned on (if yes, the review is hidden until an admin approves it).
   - Sends an email to the business owner notifying them of the new review.
   - If the business has auto-reply turned on, automatically posts a reply.
   - Updates the business's average rating and review count.

### Preventing Fake Reviews
- Each user can only review a business **once** (no duplicate reviews).
- Only logged-in users can write reviews.
- Identity-verified users get a badge, helping others judge credibility.
- Users can report suspicious reviews, and admins can reject them.
- When moderation is enabled, reviews must be approved before they appear publicly.

### Rating System
Each review has a rating from 1 to 5 stars. The system automatically calculates:
- **Average rating**: The mean of all star ratings.
- **Rating distribution**: How many 5-star, 4-star, 3-star, etc. reviews exist. This is shown as a horizontal bar chart on the business page.
- **Review count**: Total number of reviews.

These numbers are recalculated every time a review is added or deleted.

### Helpful Votes
Users can mark a review as "Helpful" (like a thumbs-up). Click once to vote, click again to undo. The total helpful count appears on the review. This happens without reloading the page (the website sends the vote in the background).

### Review Invitations
Businesses on paid plans can invite customers to leave reviews:
1. The business pastes email addresses (up to 50 at a time).
2. The system sends each person an email with a unique link.
3. When the customer clicks the link, they see the review form already connected to the business.
4. If they're not logged in, the system saves their review, asks them to sign up/login, and then automatically submits the review.

The system tracks the invitation status: Pending → Sent → Opened → Completed.

### Review Links
Businesses also get a permanent review link (like `mynaijaguide.com/r/the-golden-fork/`). They can share this link anywhere — on receipts, social media, business cards. The system counts how many people visit the link and how many actually leave a review.

---

## 📊 How the Dashboard Works

### Overview
The dashboard is the control centre for business owners. When they log in, they see key numbers:
- **Total reviews** ever received.
- **Average rating** across all reviews.
- **Monthly reviews** (how many in the last 30 days).
- **Unreplied reviews** (reviews waiting for a response).

It also shows two charts:
1. A **bar chart** of reviews per month (last 6 months) to spot trends.
2. A **donut chart** showing sentiment: how many reviews are positive (4-5 stars), neutral (3 stars), or negative (1-2 stars).

### Replying to Reviews
When a business owner reads a review, they can type a reply. This reply appears publicly on the business page under the review. The review author gets an email notification saying "The business replied to your review." Each plan has a limit on how many replies you can send per month.

### Analytics (Pro Plan)
This page gives deeper insights:
- **12-month trends** — Charts showing review volume and rating changes over a whole year.
- **Weekly view** — Same data but broken down by week (last 8 weeks).
- **Response rate** — What percentage of reviews have been replied to.
- **Invitation funnel** — Of all invitations sent, how many were opened, and how many resulted in a review.
- **Top keywords** — The most common meaningful words in reviews (ignoring words like "the", "and", "is"). This helps businesses understand what customers talk about most.
- **30-day comparison** — Compares this month's performance to last month (shows arrows: ↑ or ↓).

### Team Management
Business owners can invite other people to help manage their account:
- **Admin**: Can do almost everything the owner can.
- **Manager**: Can manage reviews and send invitations but can't change settings.
- **Viewer**: Can only look at the dashboard but can't make changes.

When someone is invited, the system creates a temporary account with a random password and sends them an email. When they click "Accept", they log in and must set a new password. The owner can remove team members, change roles, or resend invitations at any time.

---

## 💳 How Subscriptions & Payments Work

### Plans
There are three subscription tiers:

| | Free | Pro | Enterprise |
|---|---|---|---|
| **Reply to reviews** | 5/month | More (plan-dependent) | Unlimited |
| **Email invitations** | ❌ | ✅ (limited) | Unlimited |
| **Analytics** | ❌ | ✅ | ✅ |
| **Review widgets** | ❌ | ✅ | ✅ |
| **QR code** | ❌ | ✅ | ✅ |
| **Export (CSV/PDF)** | ❌ | ✅ | ✅ |
| **Team members** | 1 | More (plan-dependent) | Unlimited |
| **API access** | ❌ | ❌ | ✅ |

### How Payment Works
1. The business owner clicks "Upgrade" on a plan.
2. The website sends the payment details (amount, email, reference number) to **Paystack** — a Nigerian payment service that handles credit/debit card payments.
3. Paystack redirects the user to their secure payment page.
4. After the user pays, Paystack sends them back to the website.
5. The website checks with Paystack: "Did this payment really go through?"
6. If yes, it activates the subscription and sets the expiry date (30 days for monthly, 365 days for yearly).

### Downgrading
Switching to the Free plan doesn't require payment. The system simply changes the plan and removes the expiry date.

---

## 🔍 How Search Works

### Homepage Search
The search bar on the homepage redirects to the Browse page with the search term pre-filled.

### Browse Page Search
When you type a search term and filter by category/rating/sort, the website:
1. Looks through all businesses in the database.
2. Matches the search term against business names, descriptions, and cities.
3. Filters by category and minimum rating if selected.
4. Sorts the results (by most-reviewed, highest-rated, newest, or alphabetically).
5. Shows 12 results per page with pagination.

### Write-a-Review Search
On the "Write a Review" page, there's a live search. As you type, the website sends a request to the server for businesses matching your text (minimum 2 characters). Results appear in a dropdown within milliseconds.

---

## 🗺️ How SEO Works

### Sitemap
The website automatically generates a file called `sitemap.xml` that lists every business page, category page, and important static page. Search engines like Google read this file to know which pages exist, so they can index them and show them in search results.

### Robots.txt
A file that tells search engines which parts of the site they should or shouldn't crawl.

### Page Titles & URLs
Every page has a descriptive title (e.g., "The Golden Fork — Business Profile"). Business pages use "slug" URLs (human-readable URLs like `/business/the-golden-fork/` instead of `/business/18/`).

---

## 📧 How Emails Work

The website sends emails using SMTP (Simple Mail Transfer Protocol) — the standard way computers send emails. In production, it connects to an email server (like Gmail's SMTP server) using a username and password stored in environment variables (secret configuration files that aren't shared publicly).

All emails use HTML templates so they look nice in email clients (Gmail, Outlook, etc.), but also include a plain-text version for email clients that don't support HTML.

Emails are sent in the background with `fail_silently=True` for notifications, meaning if the email fails to send, the website won't crash — it just silently skips that email. For critical emails (like OTP codes), it uses `fail_silently=False` so errors are raised and can be investigated.

---

## 🔒 How Security Works

- **Passwords** are hashed (scrambled) using Django's built-in system. Nobody can see your real password.
- **CSRF protection** prevents malicious websites from making requests on your behalf (e.g., posting a review without your knowledge).
- **Session cookies** are marked as "Secure" in production, meaning they're only sent over HTTPS (encrypted connections).
- **CORS** (Cross-Origin Resource Sharing) restricts which other websites can call the API.
- **Rate limiting** on the API prevents abuse: anonymous users are limited to 100 requests/hour, logged-in users get 1,000/hour.
- **HTTPS enforcement** in production: all HTTP traffic is automatically redirected to HTTPS.
- **HSTS** (HTTP Strict Transport Security) tells browsers to always use HTTPS for this domain.
- **OTP codes** expire after 10 minutes and can only be used once.
- **Team invitations** use random 64-character tokens that are practically impossible to guess.
