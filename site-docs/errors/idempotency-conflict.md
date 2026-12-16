# Idempotency Conflict

**Type URI:** `https://usp-protocol.dev/errors/idempotency-conflict`

An idempotency key or a converted hold ID was reused with different parameters.

On a converted hold ID the response carries the `booking_id` of the existing booking: a `booking_id` member on REST, `data.booking_id` on MCP.

Servers use this URI as the `type` member of an RFC 9457 Problem Details
response. Clients must branch on the exact URI, not the human-readable title.
