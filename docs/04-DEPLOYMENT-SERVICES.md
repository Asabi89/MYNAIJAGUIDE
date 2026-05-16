# MyNaijaGuide — Third-Party Services for Deployment (10K+ Users)

> This document lists every external service needed to run the platform at scale, categorised by priority. At the end, we recommend a single solution that covers most needs.

---

## 🔴 CRITICAL (Must Have — Site Won't Work Without These)

### 1. Domain Name Registrar
**What**: A service to buy and manage your domain name (e.g., `mynaijaguide.com`).
**Examples**: Namecheap, Google Domains, GoDaddy.
**Cost**: ~$10–15/year.
**Consequence if missing**: Nobody can find your website by name. They'd need to type an IP address like `134.56.78.90`, which nobody will remember or trust.

### 2. Web Server / Hosting
**What**: A computer that runs your website 24/7 so anyone in the world can access it.
**Examples**: DigitalOcean, AWS EC2, Hetzner, Railway, Render.
**Cost**: $20–100/month for 10K+ users.
**Consequence if missing**: The website simply does not exist on the internet. Nobody can access it.

### 3. Database (PostgreSQL)
**What**: The project currently uses SQLite (a file-based database). SQLite breaks under heavy traffic because it can't handle many people writing at the same time. PostgreSQL is a proper database that can handle thousands of simultaneous users.
**Examples**: DigitalOcean Managed Database, AWS RDS, Supabase, Neon.
**Cost**: $15–50/month.
**Consequence if missing**: With 10K+ users, the database will lock up when multiple people write reviews at the same time. Reviews will fail, the site will slow down to a crawl, and data could get corrupted.

### 4. Email Sending Service (Transactional Email)
**What**: A service that sends emails reliably and at scale. The site sends OTP codes, review notifications, invitation emails, team invites, and reply notifications. Gmail SMTP has a limit of ~500 emails/day and will get blocked as spam.
**Examples**: Resend, Postmark, SendGrid, Amazon SES, Mailgun.
**Cost**: $0–25/month (most offer free tiers up to 100/day).
**Consequence if missing**: Users can't verify their email (can't sign up), businesses can't send review invitations, nobody gets notifications. The entire email-dependent workflow breaks.

### 5. Payment Gateway (Paystack)
**What**: Already integrated — Paystack handles credit/debit card payments for plan upgrades. You need a verified Paystack merchant account for production.
**Examples**: Paystack (currently used), Flutterwave, Stripe.
**Cost**: ~1.5% + ₦100 per transaction (Paystack's fee).
**Consequence if missing**: Businesses cannot upgrade to paid plans. No revenue for the platform.

---

## 🟠 HIGH PRIORITY (Needed for a Good User Experience)

### 6. CDN (Content Delivery Network)
**What**: A network of servers around the world that stores copies of your images, CSS, and JavaScript files. When a user in London visits the site, they get files from a nearby server instead of from a server in Nigeria — making the site load 2-5x faster.
**Examples**: Cloudflare, AWS CloudFront, BunnyCDN.
**Cost**: Cloudflare free tier is sufficient. Paid starts at $20/month.
**Consequence if missing**: Slow page loads for international users. Cover images and logos take seconds to appear. Users in the US, UK, and Europe will have a poor experience. Google ranks slow sites lower in search results.

### 7. Cloud File Storage (Media Files)
**What**: A service to store uploaded images (logos, cover photos, review images, ID documents, avatars). Currently, these are stored on the server's hard drive. If the server dies, all images are lost. Cloud storage is separate, reliable, and backed up.
**Examples**: AWS S3, DigitalOcean Spaces, Cloudflare R2, Google Cloud Storage.
**Cost**: $5–20/month for typical usage.
**Consequence if missing**: All uploaded images live on a single server. If it crashes, all business logos, cover images, review photos, and identity documents are permanently lost. Also, if you ever need to add a second server, the images won't be shared between them.

### 8. SSL Certificate (HTTPS)
**What**: Encrypts the connection between the user's browser and your server. Required for any site that handles passwords, emails, or payments.
**Examples**: Let's Encrypt (free), Cloudflare (free with their DNS).
**Cost**: Free.
**Consequence if missing**: Browsers show a scary "Not Secure" warning. Google Chrome may block the site entirely. Payment gateways refuse to work over non-HTTPS connections. Users' passwords and data travel unencrypted.

### 9. DNS Management
**What**: Translates your domain name to your server's IP address. Also enables CDN, email routing, and subdomains.
**Examples**: Cloudflare DNS (free), Route 53 (AWS), Namecheap DNS.
**Cost**: Free (Cloudflare) to $0.50/month (AWS).
**Consequence if missing**: Your domain name doesn't point anywhere. The website is unreachable even if the server is running.

---

## 🟡 MEDIUM PRIORITY (Important for Growth & Reliability)

### 10. Server Monitoring & Uptime Alerts
**What**: A service that checks your website every minute and alerts you (by email, SMS, or Slack) if it goes down.
**Examples**: UptimeRobot (free), Better Stack, Datadog, New Relic.
**Cost**: Free for basic monitoring. $10–50/month for advanced.
**Consequence if missing**: If your site goes down at 2 AM, you won't know until users start complaining. Could be hours of downtime. Businesses lose trust.

### 11. Error Tracking / Logging
**What**: Automatically captures errors that happen in the code and notifies you with details (which page, which user, what went wrong). Without this, errors are invisible.
**Examples**: Sentry (most popular), Bugsnag, Rollbar.
**Cost**: Free tier available (Sentry). $26/month for teams.
**Consequence if missing**: When users get error pages, you have no idea why. Bugs accumulate silently. Users stop trusting the site and leave.

### 12. Backup Service (Database & Files)
**What**: Automated daily backups of your database and uploaded files. If something goes wrong (accidental deletion, server crash, hack), you can restore everything.
**Examples**: DigitalOcean automatic backups, AWS backup, manual pg_dump cron job.
**Cost**: $2–10/month.
**Consequence if missing**: A single mistake or server failure means losing ALL data — every business, every review, every user account. You'd have to start from zero.

### 13. Process Manager (Gunicorn + Supervisor)
**What**: Django's built-in development server can't handle real traffic. You need Gunicorn (a production web server) to handle multiple requests simultaneously, and a process manager to restart it if it crashes.
**Examples**: Gunicorn + systemd, Gunicorn + Supervisor, uWSGI.
**Cost**: Free (software). Runs on your server.
**Consequence if missing**: The development server handles one request at a time. With 100 users browsing simultaneously, 99 will be waiting. The site will feel frozen.

### 14. Reverse Proxy (Nginx)
**What**: Sits in front of your application server. Handles SSL, serves static files (CSS, JS, images) directly (much faster), and distributes traffic.
**Examples**: Nginx (standard), Caddy, Traefik.
**Cost**: Free (software). Runs on your server.
**Consequence if missing**: Every request — even for a tiny CSS file — goes through your Python application, which is slow for static files. Performance drops significantly.

---

## 🟢 NICE TO HAVE (For Professional Operations at Scale)

### 15. Cache Layer (Redis)
**What**: An in-memory data store that caches frequently-accessed data (like the homepage stats, category lists, etc.) so the database isn't hit on every single page load.
**Examples**: Redis, Memcached. DigitalOcean Managed Redis, AWS ElastiCache.
**Cost**: $10–30/month.
**Consequence if missing**: Every page view queries the database directly. At 10K+ users, this means thousands of database queries per minute. Pages load slower, and the database becomes the bottleneck.

### 16. Task Queue (Celery + Redis)
**What**: Right now, when someone writes a review, the email notification is sent before the user sees the "success" page. With a task queue, the email is sent in the background, so the user gets an instant response.
**Examples**: Celery with Redis as broker, Django-Q, Huey.
**Cost**: Free (software). Uses the same Redis from #15.
**Consequence if missing**: Sending emails blocks the page load. If the email server is slow, the user waits 3-5 seconds staring at a loading screen. At scale, this creates a terrible experience.

### 17. Search Engine (Full-Text Search)
**What**: The current search uses basic database `LIKE` queries, which are slow for large datasets. A dedicated search engine provides instant, typo-tolerant results.
**Examples**: Meilisearch, Elasticsearch, Algolia, PostgreSQL full-text search.
**Cost**: Free (Meilisearch self-hosted) to $30/month (Algolia).
**Consequence if missing**: Search works fine for 22 businesses but will get slow with 10K+ businesses. Users won't get results for misspelled words.

### 18. Analytics (Website Traffic)
**What**: Track how many people visit your site, which pages are popular, where visitors come from, and how they behave.
**Examples**: Google Analytics (free), Plausible ($9/month, privacy-focused), PostHog.
**Cost**: Free to $9/month.
**Consequence if missing**: You have no idea how many people use the site, which pages are popular, or where your traffic comes from. Marketing decisions are guesswork.

### 19. DDoS Protection
**What**: Protection against malicious attacks that flood your server with fake traffic to take it offline.
**Examples**: Cloudflare (included free), AWS Shield.
**Cost**: Free (Cloudflare). Included with their CDN/DNS.
**Consequence if missing**: A single attacker can take your entire site offline for hours or days. Especially dangerous for a review platform where competitors or disgruntled business owners may want the site down.

---

## 📋 Summary by Priority

| Priority | Service | Cost/month | Required? |
|---|---|---|---|
| 🔴 Critical | Domain Name | $1 | Yes |
| 🔴 Critical | Web Server (VPS) | $20–100 | Yes |
| 🔴 Critical | PostgreSQL Database | $15–50 | Yes |
| 🔴 Critical | Email Sending (Transactional) | $0–25 | Yes |
| 🔴 Critical | Paystack (Payments) | Transaction fees | Yes |
| 🟠 High | CDN | $0 (Cloudflare free) | Strong yes |
| 🟠 High | Cloud File Storage (S3/R2) | $5–20 | Strong yes |
| 🟠 High | SSL Certificate | $0 (Let's Encrypt) | Yes |
| 🟠 High | DNS Management | $0 (Cloudflare) | Yes |
| 🟡 Medium | Uptime Monitoring | $0 (UptimeRobot) | Recommended |
| 🟡 Medium | Error Tracking (Sentry) | $0–26 | Recommended |
| 🟡 Medium | Database Backups | $2–10 | Recommended |
| 🟡 Medium | Gunicorn (Process Manager) | $0 | Yes |
| 🟡 Medium | Nginx (Reverse Proxy) | $0 | Yes |
| 🟢 Nice to have | Redis (Caching) | $10–30 | Optional |
| 🟢 Nice to have | Celery (Background Tasks) | $0 | Optional |
| 🟢 Nice to have | Search Engine | $0–30 | Optional |
| 🟢 Nice to have | Web Analytics | $0–9 | Optional |
| 🟢 Nice to have | DDoS Protection | $0 (Cloudflare) | Included |

**Estimated total monthly cost**: **$40–100/month** for a solid production setup.

---

## 🎯 The One Solution That Fixes Almost Everything: A Dedicated VPS + Cloudflare

Instead of buying 15 different services, here's a single setup that covers nearly everything:

### The Setup

**1. One VPS Server — DigitalOcean Droplet ($24/month)**
Pick a **4 GB RAM / 2 vCPU** Droplet running Ubuntu. This single server runs:
- ✅ **Nginx** (reverse proxy + static files) — free, installed on the server
- ✅ **Gunicorn** (production app server) — free, installed on the server
- ✅ **PostgreSQL** (database) — free, installed on the server
- ✅ **Redis** (caching + task queue broker) — free, installed on the server
- ✅ **Celery** (background email sending) — free, installed on the server
- ✅ **Let's Encrypt SSL** (HTTPS) — free, auto-renewing via Certbot
- ✅ **Automated backups** — $4.80/month extra (DigitalOcean automatic backups)

**2. Cloudflare (Free Plan — $0/month)**
Point your domain's DNS to Cloudflare. This single free service gives you:
- ✅ **CDN** — Static files served from 300+ locations worldwide
- ✅ **DNS management** — Fast, reliable, free
- ✅ **DDoS protection** — Blocks malicious traffic automatically
- ✅ **SSL** — Additional layer of encryption
- ✅ **Caching** — Reduces load on your server
- ✅ **Analytics** — Basic traffic stats

**3. Resend ($0/month — free tier: 100 emails/day)**
For transactional emails (OTP codes, review notifications, invitations). 100 emails/day is enough for early growth. Upgrade to $20/month when you need more. Alternative: Amazon SES at $0.10 per 1,000 emails.

**4. DigitalOcean Spaces ($5/month — 250 GB storage)**
For uploaded images (logos, covers, review photos, ID documents). Includes a built-in CDN. Replaces AWS S3 at a fraction of the cost.

**5. UptimeRobot + Sentry (Free tiers — $0/month)**
- UptimeRobot: Checks your site every 5 minutes, emails you if it's down.
- Sentry: Captures errors automatically, shows you exactly what went wrong.

### Total Monthly Cost

| Service | Cost |
|---|---|
| DigitalOcean Droplet (4 GB) | $24 |
| DigitalOcean Backups | $4.80 |
| DigitalOcean Spaces (file storage) | $5 |
| Cloudflare (CDN, DNS, DDoS) | $0 |
| Resend (emails) | $0 |
| UptimeRobot (monitoring) | $0 |
| Sentry (error tracking) | $0 |
| Let's Encrypt (SSL) | $0 |
| Domain name | ~$1 |
| **TOTAL** | **~$35/month** |

### When to Scale Up

| Users | What to upgrade |
|---|---|
| **Under 10K** | The setup above handles this easily. |
| **10K – 50K** | Upgrade the Droplet to 8 GB RAM ($48/month). Move PostgreSQL to a managed database ($15/month extra) so your app server isn't sharing resources with the database. |
| **50K – 200K** | Add a second app server behind a load balancer. Move to DigitalOcean Managed Database. Add Managed Redis. |
| **200K+** | Consider Kubernetes or fully managed platforms. Multiple app servers, read replicas for the database, dedicated search engine. |

### How This Solves Each Need

| Need | How it's covered |
|---|---|
| Web Server | DigitalOcean Droplet |
| Database | PostgreSQL on the Droplet (upgrade to managed later) |
| Static files | Nginx + Cloudflare CDN |
| Media uploads | DigitalOcean Spaces |
| Email sending | Resend (or Amazon SES) |
| Payments | Paystack (already integrated) |
| SSL/HTTPS | Let's Encrypt + Cloudflare |
| CDN | Cloudflare (free) |
| DNS | Cloudflare (free) |
| DDoS protection | Cloudflare (free) |
| Monitoring | UptimeRobot (free) |
| Error tracking | Sentry (free) |
| Backups | DigitalOcean automatic backups |
| Caching | Redis on the Droplet |
| Background tasks | Celery on the Droplet |
| Process management | Gunicorn + systemd on the Droplet |
| Reverse proxy | Nginx on the Droplet |

> **Bottom line**: For **~$35/month**, you get a production-ready setup that can handle 10K+ users reliably. No need to manage 15 separate services — just one server, Cloudflare, and a couple of free tools.
