# API Guide

## URLs

- Swagger UI: `/api/schema/swagger-ui/`
- ReDoc: `/api/schema/redoc/`
- Raw schema: `/api/schema/`

## Main API Namespaces

- `/api/v1/auth/`
- `/api/v1/businesses/`
- `/api/v1/reviews/`
- `/api/v1/subscriptions/`
- `/api/v1/pages/`

## Auth

Protected endpoints accept:

- session authentication for browser/dashboard usage
- JWT bearer tokens for API clients

Header format:

```http
Authorization: Bearer <access_token>
```

## Typical Flow

1. Create an account with `/api/v1/auth/signup/consumer/` or `/api/v1/auth/signup/business/`
2. Verify email with `/api/v1/auth/verify-email/`
3. Log in with `/api/v1/auth/login/`
4. Refresh tokens with `/api/v1/auth/token/refresh/`
5. Call protected endpoints with the access token

## Business Dashboard APIs

Common business-owner endpoints:

- `/api/v1/businesses/dashboard/profile/`
- `/api/v1/businesses/dashboard/analytics/`
- `/api/v1/businesses/dashboard/reply/`
- `/api/v1/businesses/dashboard/invite/`
- `/api/v1/businesses/dashboard/invitations/`
- `/api/v1/businesses/dashboard/settings/`

## Reviews APIs

- `GET /api/v1/reviews/`
- `POST /api/v1/reviews/`
- `GET /api/v1/reviews/{id}/`
- `PATCH /api/v1/reviews/{id}/`
- `DELETE /api/v1/reviews/{id}/`
- `POST /api/v1/reviews/{id}/vote/`
- `POST /api/v1/reviews/{id}/report/`

## Notes

- The schema is generated with `drf-spectacular`
- A snapshot can be regenerated with:

```bash
python manage.py spectacular --file schema.yml
```
