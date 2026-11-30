# Sprint 1 API Contract

## Authentication

`POST /api/v1/auth/login`

Request:

```json
{"email":"owner@example.com","password":"password123","farm_id":null}
```

Response contains `access_token`, `token_type`, `expires_at`, `user_id`, `farm_id`, and `role`. Clients send the token as `Authorization: Bearer <token>`.

`GET /api/v1/auth/me` returns the authenticated user, active farm, and role. `POST /api/v1/auth/logout` revokes the current session.

## Roles

The canonical roles are `admin`, `owner`, `supervisor`, `worker`, and `expert`. The server is authoritative. Mobile route visibility is only a usability feature and must not be treated as security.

## Farm context

`GET /api/v1/farms/current` returns the farm selected by the authenticated session. The server derives the farm from the token and membership. Clients must not rely on an arbitrary farm ID to obtain access.

## Team requirements

Ali should store the token using secure device storage and call `/auth/me` on app start. Hassan should use the same role strings in user management and should not create memberships without a valid farm. Both clients should display HTTP 401 as a login-required state and HTTP 403 as an access-denied state.
