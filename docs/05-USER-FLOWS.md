# MyNaijaGuide — User Flow Diagrams

> This document maps out every journey a user takes through the platform, step by step, with visual diagrams. Written for non-programmers — each diagram shows which pages you visit and what happens at each step.

---

## 🟢 Consumer Flows

These are the journeys for regular users who browse businesses and write reviews.

---

### 1. Sign Up & Email Verification

When a new customer creates an account, they must verify their email before they can use the platform fully.

```mermaid
flowchart TD
    A[Visit Homepage] --> B[Click 'Sign Up']
    B --> C[consumer_signup.html\nFill in: name, email, password]
    C --> D{Form valid?}
    D -- No --> C
    D -- Yes --> E[System sends 6-digit OTP to your email]
    E --> F[verify_email.html\nEnter the 6-digit code]
    F --> G{Code correct & not expired?}
    G -- No --> H[Show error message]
    H --> I{Try again or resend?}
    I -- Try again --> F
    I -- Resend --> J[New code sent to email]
    J --> F
    G -- Yes --> K[Email marked as verified\nYou are logged in]
    K --> L[Redirected to Homepage\nhome.html]
```

---

### 2. Consumer Login

Returning customers log in with their email and password.

```mermaid
flowchart TD
    A[Visit Login Page\nlogin.html] --> B[Enter email & password]
    B --> C{Credentials correct?}
    C -- No --> D[Show error message]
    D --> A
    C -- Yes --> E[Logged in successfully]
    E --> F[Redirected to Homepage\nhome.html]
```

---

### 3. Browsing & Discovering Businesses

How customers find businesses to look at.

```mermaid
flowchart TD
    A[Homepage\nhome.html] --> B{What do you want to do?}

    B --> C[Use the search bar in the hero]
    C --> D[Browse page\nbrowse.html\nwith search term pre-filled]

    B --> E[Click a category card]
    E --> D

    B --> F[Click a top-rated business card]
    F --> G[Business Detail\nbusiness-detail.html]

    B --> H[Click 'Browse by City']
    H --> D

    B --> I[Click 'Categories']
    I --> J[Categories page\ncategories.html]
    J --> D

    D --> K[Filter by category, rating, or sort]
    K --> D
    D --> L[Click on a business card]
    L --> G
```

---

### 4. Viewing a Business Detail Page

What you see and can do on a single business's page.

```mermaid
flowchart TD
    A[Business Detail Page\nbusiness-detail.html] --> B{What do you want to do?}

    B --> C[Read reviews from other customers]
    B --> D[View rating breakdown\nbar chart of 1-5 stars]
    B --> E[See business info\naddress, phone, email, hours, map]
    B --> F[View similar businesses\nsame category]
    B --> G[Click 'Write a Review']
    G --> H[write-review.html]
    B --> I[Click 'Helpful' on a review]
    I --> J[Vote counted without page reload]
    B --> K[Click 'Report' on a review]
    K --> L[report.html\nChoose reason & submit]
    B --> M[Click on a review photo]
    M --> N[Photo lightbox opens\nfull-screen view]
```

---

### 5. Writing a Review (Standard)

The normal flow for writing a review from the "Write a Review" page.

```mermaid
flowchart TD
    A[Click 'Write a Review'\nin navigation] --> B{Logged in?}
    B -- No --> C[Redirected to login.html\nwith redirect back after login]
    C --> D[Log in or sign up]
    D --> A
    B -- Yes --> E[write-review.html]
    E --> F[Search for a business\nlive search as you type]
    F --> G[Select the business]
    G --> H[Choose 1-5 stars]
    H --> I[Write title & review content]
    I --> J[Optionally upload up to 5 photos]
    J --> K[Click Submit]
    K --> L{Validation passes?}
    L -- No --> M[Show error messages\ne.g. already reviewed this business]
    M --> E
    L -- Yes --> N[Review saved to database]
    N --> O[Business owner gets email notification]
    O --> P[If auto-reply is ON:\nauto-reply posted]
    P --> Q[Redirected to business-detail.html\nYour review is now visible]
```

---

### 6. Writing a Review via Email Invitation

When a business sends you an email invitation to leave a review.

```mermaid
flowchart TD
    A[Receive email invitation\nfrom a business] --> B[Click the review link\nin the email]
    B --> C[invitation-review.html\nShows which business invited you]
    C --> D[Choose 1-5 stars\nWrite title & content]
    D --> E[Click Submit]
    E --> F{Are you logged in?}

    F -- Yes --> G{Validation passes?}
    G -- No --> H[Show errors]
    H --> C
    G -- Yes --> I[Review saved & submitted]
    I --> J[Redirected to\nbusiness-detail.html]

    F -- No --> K[Review saved to your session\ntemporarily stored]
    K --> L[Auth prompt shown:\nSign Up or Log In buttons]
    L --> M{New or existing user?}
    M -- New --> N[consumer_signup.html\nSign up flow]
    M -- Existing --> O[login.html\nLog in]
    N --> P[verify_email.html\nVerify OTP code]
    P --> Q[Auto-redirected back\nReview auto-submits]
    O --> Q
    Q --> J
```

---

### 7. Writing a Review via Shared Link

When a business shares a permanent review link (e.g., on receipts, social media, business cards).

```mermaid
flowchart TD
    A[Visit shared review link\ne.g. mynaijaguide.com/r/the-golden-fork/] --> B[review-link.html\nShows business profile]
    B --> C[Choose 1-5 stars\nWrite title & content]
    C --> D[Click Submit]
    D --> E{Are you logged in?}

    E -- Yes --> F{Validation passes?}
    F -- No --> G[Show errors]
    G --> B
    F -- Yes --> H[Review saved & submitted]
    H --> I[Redirected to\nbusiness-detail.html]

    E -- No --> J[Review saved to your session]
    J --> K[Auth prompt shown:\nSign Up or Log In buttons]
    K --> L{New or existing user?}
    L -- New --> M[consumer_signup.html]
    L -- Existing --> N[login.html]
    M --> O[verify_email.html]
    O --> P[Auto-redirected back\nReview auto-submits]
    N --> P
    P --> I
```

---

### 8. Managing Your Reviews

How you view, edit, and delete reviews you've already written.

```mermaid
flowchart TD
    A[Click 'My Reviews'\nin navigation] --> B[my-reviews.html\nSee all your reviews with stats]
    B --> C{What do you want to do?}

    C --> D[Click 'Edit' on a review]
    D --> E[edit-review.html\nChange rating, title, or content]
    E --> F[Click Save]
    F --> G{Validation passes?}
    G -- No --> E
    G -- Yes --> H[Review updated]
    H --> B

    C --> I[Click 'Delete' on a review]
    I --> J[Review permanently removed]
    J --> B
```

---

### 9. Profile & Settings Management

How you update your personal information and account settings.

```mermaid
flowchart TD
    A[Click your name/avatar\nin navigation] --> B{Which page?}

    B --> C[profile.html\nView your profile]
    C --> D[See avatar, name, email, phone]
    C --> E[See your recent reviews & stats]
    C --> F[Click 'Edit' to update\nname, phone, avatar]

    B --> G[settings.html\nAccount settings]
    G --> H{Which section?}
    H --> I[Profile Section\nEdit name, phone, country,\nlanguage, avatar]
    H --> J[Security Section\nChange password]
    H --> K[Identity Verification\nSee status & submit docs]
    K --> L[verify_identity.html\nUpload government ID & selfie]
    L --> M[Submitted for admin review\n1-2 business days]
    M --> G
    H --> N[Danger Zone\nDelete account with password]
```

---

### 10. Identity Verification

How you prove your identity to get a "Verified" badge on your reviews.

```mermaid
flowchart TD
    A[Go to Settings page\nsettings.html] --> B[Click 'Verify Identity'\nin Identity Verification section]
    B --> C{Already submitted?}
    C -- Yes, Pending --> D[Shows 'Verification pending'\nRedirected back to settings]
    C -- Yes, Approved --> D
    C -- No or Rejected --> E[verify_identity.html]
    E --> F[Upload government ID document]
    F --> G[Upload a selfie photo]
    G --> H[Click Submit]
    H --> I[Verification submitted\nStatus: Pending]
    I --> J[Admin reviews within 1-2 days]
    J --> K{Admin decision}
    K -- Approved --> L[Your reviews now show\na 'Verified' badge]
    K -- Rejected --> M[You can re-submit\nwith new documents]
    M --> E
```

---

### 11. Reporting a Review

How you flag a review as spam, offensive, or inappropriate.

```mermaid
flowchart TD
    A[Business Detail Page\nbusiness-detail.html] --> B[Click 'Report'\non a review]
    B --> C[report.html]
    C --> D[Choose reason:\nSpam, Offensive, Wrong Business,\nConflict of Interest, Other]
    D --> E[Optionally add details]
    E --> F[Click Submit]
    F --> G{Already reported\nthis review?}
    G -- Yes --> H[Warning: already reported]
    G -- No --> I[Report submitted\nAdmin will review]
    I --> J[Redirected to\nbusiness-detail.html]
```

---

### 12. Static / Info Pages

Simple pages that don't require login.

```mermaid
flowchart TD
    A[Footer or Navigation Links] --> B{Which page?}
    B --> C[about.html\nAbout MyNaijaGuide]
    B --> D[help.html\nHelp Centre topics]
    B --> E[faq.html\nFrequently Asked Questions]
    B --> F[terms.html\nTerms of Service]
    B --> G[cookies.html\nCookie Policy]
```

---

## 🔵 Business Owner Flows

These are the journeys for users who sign up as business owners to manage their listing and reputation.

---

### 13. Business Sign Up & Verification Prompt

How a business owner creates an account and gets started.

```mermaid
flowchart TD
    A[Visit 'For Business' landing page\nlanding.html] --> B[Click 'Get Started' or\n'Sign Up' button]
    B --> C[business_signup.html\nFill in: company name, contact name,\nemail, password]
    C --> D{Form valid?}
    D -- No --> C
    D -- Yes --> E[System creates:\n1. User account\n2. Business Profile\n3. Business listing]
    E --> F[OTP code sent to email]
    F --> G[verify_email.html\nEnter 6-digit code]
    G --> H{Code correct?}
    H -- No --> I[Error message\nTry again or resend]
    I --> G
    H -- Yes --> J[Email verified\nRedirected to Dashboard]
    J --> K[dashboard/overview.html]
```

---

### 14. Business Login

How business owners log in and the verification prompt they may see.

```mermaid
flowchart TD
    A[Visit Business Login\nbusiness_login.html] --> B[Enter email & password]
    B --> C{Credentials correct?}
    C -- No --> D[Error message]
    D --> A
    C -- Yes --> E{Is user a business account?}
    E -- No --> F[Redirected to consumer Homepage]
    E -- Yes --> G{Business verified?}
    G -- Yes --> H[dashboard/overview.html]
    G -- No --> I[Info message:\n'Verify your business to\nget a verified badge']
    I --> J[dashboard/verify_business.html]
```

---

### 15. Business Landing Page (Marketing)

The marketing page that convinces business owners to sign up.

```mermaid
flowchart TD
    A[Visit /for-business/\nlanding.html] --> B{What do you see?}
    B --> C[Hero section with CTA]
    B --> D[Stats: total businesses,\nreviews, claimed businesses]
    B --> E[Feature highlights grid]
    B --> F[How It Works steps]
    B --> G[Dashboard preview mockup]
    B --> H[Pricing plans comparison]
    B --> I[Partner logos]
    B --> J[Customer testimonials]
    B --> K[Final CTA to sign up]
    C --> L[Click 'Get Started']
    K --> L
    L --> M[business_signup.html]
```

---

### 16. Dashboard Overview

The main hub business owners see after logging in.

```mermaid
flowchart TD
    A[dashboard/overview.html] --> B{What do you see?}
    B --> C[Greeting:\nGood morning/afternoon/evening]
    B --> D[Stat cards:\nTotal Reviews, Avg Rating,\nReviews This Month, Unreplied]
    B --> E[Bar chart:\nMonthly reviews last 6 months]
    B --> F[Donut chart:\nPositive / Neutral / Negative]
    B --> G[5 Most Recent Reviews]
    B --> H[Invite Stats:\nSent & Completed count]

    A --> I{Navigate to...}
    I --> J[Reviews]
    I --> K[Get Reviews]
    I --> L[Analytics]
    I --> M[Profile]
    I --> N[Settings]
    I --> O[Verify Business]
    I --> P[Team]
    I --> Q[Manage Plan]
    I --> R[Widgets]
    I --> S[QR Code]
    I --> T[Export]
```

---

### 17. Managing Reviews (Dashboard)

How business owners read, reply to, approve, or reject reviews.

```mermaid
flowchart TD
    A[dashboard/reviews.html] --> B[See stats:\nTotal, Avg Rating, Replied,\nUnreplied, Pending Approval]
    B --> C[Filter reviews by:\nStar rating or Status]
    C --> D[View review cards:\nAuthor, rating, content, photos]
    D --> E{What do you want to do?}

    E --> F[Write a reply]
    F --> G{Reply limit reached?}
    G -- Yes --> H[Error: Upgrade plan\nfor more replies]
    G -- No --> I[Reply posted\nCustomer gets email notification]

    E --> J{Moderation ON?}
    J -- Yes --> K[Approve review\nmakes it visible publicly]
    J -- Yes --> L[Reject review\nhides it from public]

    E --> M[No real reviews yet?]
    M --> N[Example reviews shown\nto preview how page looks]
```

---

### 18. Getting More Reviews

How business owners collect reviews through invitations and shared links.

```mermaid
flowchart TD
    A[dashboard/get_reviews.html] --> B{Which method?}

    B --> C[Email Invitations]
    C --> D[Paste customer emails\nup to 50 at a time]
    D --> E[Click Send]
    E --> F{Within monthly limit?}
    F -- No --> G[Error: Limit reached]
    F -- Yes --> H[Invitation emails sent\nto each customer]
    H --> I[Track status in history table:\nSent → Opened → Completed]

    B --> J[Review Link]
    J --> K[Copy your unique link\ne.g. mynaijaguide.com/r/your-biz/]
    K --> L[Share anywhere:\nreceipts, social media,\nbusiness cards]
    L --> M[Customers visit link\nand write reviews]
```

---

### 19. Business Verification (Get Verified Badge)

How businesses prove they are real and get a green "Verified" badge.

```mermaid
flowchart TD
    A[dashboard/verify_business.html] --> B{Already verified?}
    B -- Yes --> C[Shows 'Verified' badge\nNo action needed]
    B -- No --> D[Step 1: Enter professional\nbusiness email]
    D --> E{Email valid?\nNot Gmail/Yahoo/Hotmail?}
    E -- No --> F[Error: Use a professional email\ne.g. you@yourbusiness.com]
    F --> D
    E -- Yes --> G[System sends 6-digit OTP\nto that email]
    G --> H[Step 2: Enter the code]
    H --> I{Code correct & not expired?}
    I -- No --> J[Error: Invalid or expired]
    J --> H
    I -- Yes --> K[Business marked as Verified!\nGreen badge on public profile]
```

---

### 20. Business Profile Editing

How business owners update their listing information.

```mermaid
flowchart TD
    A[dashboard/profile.html] --> B[View mode:\nSee all business details\nin a read-only card]
    B --> C[Click 'Edit']
    C --> D[Edit mode:\nForm with all fields]
    D --> E[Update: name, description,\ncategory, address, city, state,\nphone, email, website]
    D --> F[Upload new logo or cover image]
    E --> G[Click Save]
    F --> G
    G --> H{Name changed?}
    H -- Yes --> I[New URL slug auto-generated\ne.g. /business/new-name/]
    H -- No --> J[Profile updated]
    I --> J
    J --> A
```

---

### 21. Business Settings

How business owners configure notifications and auto-reply.

```mermaid
flowchart TD
    A[dashboard/settings.html] --> B{Which section?}

    B --> C[Notifications]
    C --> D[Toggle ON/OFF:\n• New review alerts\n• New invitation alerts\n• Weekly digest emails]
    D --> E[Click Save]
    E --> A

    B --> F[Auto-Reply]
    F --> G[Toggle auto-reply ON/OFF]
    G --> H[Write auto-reply message template]
    H --> I[Click Save]
    I --> A
```

---

### 22. Team Management

How business owners invite and manage team members.

```mermaid
flowchart TD
    A[dashboard/team.html] --> B{What do you want to do?}

    B --> C[Invite a new member]
    C --> D[Enter email, name,\nand role: Admin/Manager/Viewer]
    D --> E{Within team limit?}
    E -- No --> F[Error: Upgrade plan\nfor more team members]
    E -- Yes --> G[System creates temp account\nwith random password]
    G --> H[Email sent with:\nlogin credentials + accept link]

    B --> I[View team table:\nName, email, role, status]
    B --> J[Remove a member]
    B --> K[Change a member's role\nowner only]
    B --> L[Resend invitation\nfor pending members]
```

---

### 23. Team Member Accepting an Invite

What happens when someone receives a team invitation email.

```mermaid
flowchart TD
    A[Receive team invite email\nwith credentials & accept link] --> B[Click 'Accept Invitation' link]
    B --> C[Auto-logged in\nInvitation status → Active]
    C --> D{Must change password?}
    D -- Yes --> E[force_change_password.html\nSet a new password]
    E --> F{Business account?}
    F -- Yes --> G[dashboard/overview.html]
    F -- No --> H[Homepage\nhome.html]
    D -- No --> H
```

---

### 24. Upgrading / Downgrading Subscription Plan

How business owners change their subscription plan and pay.

```mermaid
flowchart TD
    A[dashboard/manage_plan.html] --> B[See 3 plans:\nFree, Pro, Enterprise]
    B --> C[Toggle: Monthly or Yearly billing]
    C --> D{Which action?}

    D --> E[Click 'Upgrade' on a paid plan]
    E --> F[Redirected to Paystack\nsecure payment page]
    F --> G[Enter card details & pay]
    G --> H{Payment successful?}
    H -- No --> I[Error message\nBack to manage_plan.html]
    H -- Yes --> J[Subscription activated\nExpiry set: 30 or 365 days]
    J --> K[Redirected to manage_plan.html\nwith success message]

    D --> L[Click 'Downgrade to Free']
    L --> M[Plan switched to Free\nNo payment needed]
    M --> K
```

---

### 25. Analytics (Pro Plan Only)

Deep performance insights available to Pro and Enterprise subscribers.

```mermaid
flowchart TD
    A[dashboard/analytics.html] --> B{Is your plan Pro or higher?}
    B -- No --> C[Upgrade prompt shown\nClick to go to manage_plan.html]
    B -- Yes --> D[View analytics dashboard]
    D --> E[KPI Cards: Total reviews,\nAvg rating, Response rate,\nReviews this month]
    D --> F[Review Volume Chart:\n12-month trend, weekly toggle]
    D --> G[Rating Trend:\nAvg rating per month]
    D --> H[Rating Distribution:\nBar chart of 1-5 stars]
    D --> I[Sentiment Breakdown:\nPositive / Neutral / Negative]
    D --> J[Response Stats:\nReplied vs Unreplied]
    D --> K[Invitation Funnel:\nSent → Opened → Completed]
    D --> L[Top Keywords:\nMost common words in reviews]
    D --> M[30-Day Comparison:\nThis month vs last month]
```

---

### 26. Review Widgets (Pro Plan Only)

Getting embeddable review widgets for your own website.

```mermaid
flowchart TD
    A[dashboard/widgets.html] --> B{Is your plan Pro or higher?}
    B -- No --> C[Upgrade prompt]
    B -- Yes --> D[View live widget preview]
    D --> E[See how reviews look\nwhen embedded on your website]
    D --> F[Copy embed code\nHTML/JS snippet]
    F --> G[Paste on your own website\nReviews appear there]
```

---

### 27. QR Code Generator (Pro Plan Only)

Creating a custom QR code that links to your review page.

```mermaid
flowchart TD
    A[dashboard/qr_code.html] --> B{Is your plan Pro or higher?}
    B -- No --> C[Upgrade prompt]
    B -- Yes --> D[See live QR code preview]
    D --> E[Customise: foreground color,\nbackground color, size, border]
    E --> F[Click Download]
    F --> G[PNG image downloaded\nLinks to your review page]
    G --> H[Print on receipts,\nbusiness cards, posters]
```

---

### 28. Export Reviews (Pro Plan Only)

Downloading all your reviews as a file.

```mermaid
flowchart TD
    A[dashboard/export.html] --> B{Is your plan Pro or higher?}
    B -- No --> C[Upgrade prompt]
    B -- Yes --> D[See summary:\nTotal reviews, avg rating, date range]
    D --> E{Which format?}
    E --> F[Click 'Download CSV']
    F --> G[CSV file downloaded\nspreadsheet format]
    E --> H[Click 'Download PDF']
    H --> I[PDF file downloaded\nformatted table with\ndate, author, rating, title]
```

---

## 🔴 Super Admin Flows

The super admin manages the entire platform through Django's admin panel at `/admin/`, enhanced with the Jazzmin theme.

---

### 29. Admin Login & Dashboard

How the super admin accesses the admin panel.

```mermaid
flowchart TD
    A[Visit /admin/] --> B[Django Admin Login Page\nEmail & Password]
    B --> C{Credentials correct\n& user is staff/superuser?}
    C -- No --> D[Access denied]
    C -- Yes --> E[Jazzmin-themed Admin Dashboard\nOverview with counts & shortcuts]
    E --> F{What do you want to manage?}
    F --> G[Businesses & Categories]
    F --> H[Reviews & Reports]
    F --> I[Users & Identity Verifications]
    F --> J[Site Settings & Content]
    F --> K[Plans & Subscriptions]
```

---

### 30. Managing Businesses & Categories

How the admin creates, edits, or removes business listings and categories.

```mermaid
flowchart TD
    A[Admin Dashboard] --> B[Click 'Businesses']
    B --> C[See list of all businesses\nwith search & filters]
    C --> D{Action?}
    D --> E[Click a business to edit\nAll fields: name, category,\nratings, verification status]
    D --> F[Click 'Add Business'\nCreate a new listing]
    D --> G[Delete a business]

    A --> H[Click 'Categories']
    H --> I[See all categories]
    I --> J{Action?}
    J --> K[Edit category:\nicon, name, description,\nsort order, active/inactive]
    J --> L[Add new category]
    J --> M[Delete category]
```

---

### 31. Managing Reviews & Reports

How the admin moderates reviews and handles user reports.

```mermaid
flowchart TD
    A[Admin Dashboard] --> B[Click 'Reviews']
    B --> C[See all reviews\nwith author, rating, status]
    C --> D{Action?}
    D --> E[View/Edit a review]
    D --> F[Approve a review\nmakes it publicly visible]
    D --> G[Reject a review\nhides from public]
    D --> H[Delete a review]

    A --> I[Click 'Review Reports']
    I --> J[See flagged reviews\nwith reason & reporter]
    J --> K{Action?}
    K --> L[Mark as Reviewed]
    K --> M[Mark as Resolved]
    K --> N[Dismiss the report]

    A --> O[Click 'Review Invitations']
    O --> P[See all invitations\nstatus: Pending/Sent/Opened/Completed]

    A --> Q[Click 'Review Links']
    Q --> R[See all review links\nwith visit counts]
```

---

### 32. Managing Users & Identity Verifications

How the admin manages user accounts and approves identity verification requests.

```mermaid
flowchart TD
    A[Admin Dashboard] --> B[Click 'Users']
    B --> C[See all users\ntype: Consumer/Business\nemail verified status]
    C --> D{Action?}
    D --> E[Edit a user account]
    D --> F[Create a new user]
    D --> G[Delete a user]

    A --> H[Click 'Identity Verifications']
    H --> I[See submitted requests\nwith ID document & selfie]
    I --> J{Action?}
    J --> K[View uploaded documents]
    K --> L{Decision?}
    L --> M[Approve\nUser's reviews get\n'Verified' badge]
    L --> N[Reject\nUser can re-submit]
```

---

### 33. Site Settings & Content Management

How the admin configures the platform's appearance and behaviour.

```mermaid
flowchart TD
    A[Admin Dashboard] --> B{Which settings?}

    B --> C[Site Settings]
    C --> D[Edit: site name, tagline,\nlogo, footer text, social links,\ncontact email]
    C --> E[Toggle: Review Moderation\nON = all reviews need approval\nOFF = reviews appear immediately]

    B --> F[Hero Content]
    F --> G[Edit homepage hero text,\nsearch placeholder, stat labels]

    B --> H[Partners]
    H --> I[Add/edit/remove partner logos\non business landing page]

    B --> J[Testimonials]
    J --> K[Add/edit/remove testimonials\non business landing page]
```

---

### 34. Managing Plans & Subscriptions

How the admin configures pricing plans and views active subscriptions.

```mermaid
flowchart TD
    A[Admin Dashboard] --> B[Click 'Plans']
    B --> C[See all plans:\nFree, Pro, Enterprise]
    C --> D{Action?}
    D --> E[Edit a plan:\nprices, limits for replies/invites/team,\ntoggle features like analytics/widgets/export]
    D --> F[Create a new plan]

    A --> G[Click 'Subscriptions']
    G --> H[See all active subscriptions\nUser, Plan, Billing cycle, Status]
```

---

## 📋 Quick Reference: Which Template Belongs to Which Flow

| Template | User Type | Flow # | Description |
|---|---|---|---|
| `pages/home.html` | Consumer | 3 | Homepage — starting point for browsing |
| `pages/browse.html` | Consumer | 3 | Search & filter businesses |
| `pages/categories.html` | Consumer | 3 | Browse all categories |
| `business/business-detail.html` | Consumer | 4 | View a single business & its reviews |
| `pages/about.html` | Consumer | 12 | About the platform |
| `pages/help.html` | Consumer | 12 | Help centre |
| `pages/faq.html` | Consumer | 12 | Frequently asked questions |
| `pages/terms.html` | Consumer | 12 | Terms of service |
| `pages/cookies.html` | Consumer | 12 | Cookie policy |
| `accounts/consumer_signup.html` | Consumer | 1 | Create a consumer account |
| `accounts/login.html` | Consumer | 2 | Consumer login |
| `accounts/verify_email.html` | Consumer | 1 | Enter OTP code |
| `accounts/force_change_password.html` | Business (Team Member) | 23 | Forced password reset for admin-created accounts |
| `accounts/profile.html` | Consumer | 9 | View/edit personal profile |
| `accounts/settings.html` | Consumer | 9 | Account settings |
| `accounts/verify_identity.html` | Consumer | 10 | Upload ID & selfie |
| `reviews/write-review.html` | Consumer | 5 | Write a review (standard) |
| `reviews/my-reviews.html` | Consumer | 8 | View all your reviews |
| `reviews/edit-review.html` | Consumer | 8 | Edit a review |
| `reviews/report.html` | Consumer | 11 | Report a review |
| `reviews/invitation-review.html` | Consumer | 6 | Review from email invitation |
| `reviews/review-link.html` | Consumer | 7 | Review from shared link |
| `accounts/business_signup.html` | Business | 13 | Create a business account |
| `accounts/business_login.html` | Business | 14 | Business login |
| `business/landing.html` | Business | 15 | "For Business" marketing page |
| `dashboard/overview.html` | Business | 16 | Dashboard home |
| `dashboard/reviews.html` | Business | 17 | Manage reviews |
| `dashboard/get_reviews.html` | Business | 18 | Send invitations & share link |
| `dashboard/analytics.html` | Business | 25 | Performance analytics (Pro) |
| `dashboard/profile.html` | Business | 20 | Edit business profile |
| `dashboard/settings.html` | Business | 21 | Notifications & auto-reply |
| `dashboard/verify_business.html` | Business | 19 | Business email verification |
| `dashboard/team.html` | Business | 22 | Team management |
| `dashboard/manage_plan.html` | Business | 24 | Subscription plans |
| `dashboard/widgets.html` | Business | 26 | Embeddable widgets (Pro) |
| `dashboard/qr_code.html` | Business | 27 | QR code generator (Pro) |
| `dashboard/export.html` | Business | 28 | Export reviews (Pro) |
| Django Admin `/admin/` | Super Admin | 29–34 | All admin management |
