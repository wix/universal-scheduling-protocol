# Universal Scheduling Protocol (USP)

**Version:** `2026-08-20`

**Status:** Draft

**Compatibility:** Breaking hard cutover from the `2026-08-14` namespace authority

---

## Abstract

The Universal Scheduling Protocol (USP) is an open standard that enables
consumer platforms and AI agents to discover, check availability of, and book
time-based services from businesses. USP supports both **paid** and **free**
agentic scheduling through two deployment modes.

USP defines three core capabilities - service catalog, availability, and
booking - along with optional extensions for waitlist management. It supports
REST, MCP, A2A, and ESP transport bindings and references IETF standards
directly for cross-cutting concerns (security, authorization, error format,
idempotency, webhook verification).

USP offers two deployment modes: **UCP-Native Mode** for platforms that already
support the [Universal Commerce Protocol (UCP)][UCP], where scheduling
capabilities register directly in the UCP profile and paid bookings use atomic
checkout; and **Standalone Mode** for platforms that want a self-contained
scheduling protocol with generic payment handoff. Both modes share the same
domain core (service catalog, availability, booking lifecycle) and the same
transport bindings. The mode determines only how profile discovery, payment, and
infrastructure are handled.

## Status of This Memo

This document specifies a Draft protocol for the Internet community and requests
discussion and suggestions for improvements. Distribution of this memo is
unlimited.

This is a draft specification. It is published for examination, experimental
implementation, and evaluation. It is not yet an Internet Standard.

## Copyright Notice

Copyright (c) 2026 USP Authors. This specification is released under
the [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0).

---

## Table of Contents

**PART I: DOMAIN CORE**

- [1. Introduction](#1-introduction)
    - [1.1 Conventions](#11-conventions)
    - [1.2 Terminology](#12-terminology)
    - [1.3 Service Verticals](#13-service-verticals)
    - [1.4 Relationship to Other Standards](#14-relationship-to-other-standards)
    - [1.5 Deployment Modes](#15-deployment-modes)
- [2. Core Concepts](#2-core-concepts)
    - [2.1 Roles and Participants](#21-roles-and-participants)
    - [2.2 Commerce and Non-Commerce Services](#22-commerce-and-non-commerce-services)
    - [2.3 High-Level Architecture](#23-high-level-architecture)
    - [2.4 Core Constructs](#24-core-constructs)
    - [2.5 Namespace Governance](#25-namespace-governance)
    - [2.6 Multi-Location Businesses](#26-multi-location-businesses)
    - [2.7 Error Handling Overview](#27-error-handling-overview)
- [3. Service Catalog](#3-service-catalog)
    - [3.1 Service Catalog Feed](#31-service-catalog-feed)
    - [3.2 Catalog Caching and Indexing](#32-catalog-caching-and-indexing)
    - [3.3 Service Schema](#33-service-schema)
    - [3.4 Business ID and Cross-Business Discovery](#34-business-id-and-cross-business-discovery)
    - [3.5 Localization](#35-localization)
    - [3.6 Availability Hint](#36-availability-hint)
        - [3.6.1 Agent Use Cases](#361-agent-use-cases)
        - [3.6.2 Structured slot bitmaps](#362-structured-slot-bitmaps)
        - [3.6.3 What `start_interval` is](#363-what-start_interval-is)
        - [3.6.4 How one bitmap maps onto time](#364-how-one-bitmap-maps-onto-time)
    - [3.7 Duration](#37-duration)
    - [3.8 Pricing](#38-pricing)
    - [3.9 Service Policies](#39-service-policies)
    - [3.10 Resource Requirement](#310-resource-requirement)
    - [3.11 Validation Rules](#311-validation-rules)
    - [3.12 Operations](#312-operations)
- [4. Availability](#4-availability)
    - [4.1 Time Slot](#41-time-slot)
    - [4.2 Hold](#42-hold)
    - [4.3 Operations](#43-operations)
    - [4.4 Caching Strategy](#44-caching-strategy)
- [5. Booking Lifecycle](#5-booking-lifecycle)
    - [5.1 Booking Status Lifecycle](#51-booking-status-lifecycle)
    - [5.2 Booking Schema](#52-booking-schema)
    - [5.3 Operations](#53-operations)
    - [5.4 Webhooks](#54-webhooks)
    - [5.5 Post-Booking Lifecycle](#55-post-booking-lifecycle)
- [6. Discovery Registry (Optional)](#6-discovery-registry-optional)
    - [6.1 Business Registration](#61-business-registration---post-registrybusinesses)
    - [6.2 Business Search](#62-business-search---post-registrysearch_business)
    - [6.3 Service Search](#63-service-search---post-registrysearch_services)
        - [6.3.1 Filter Matching Semantics](#631-filter-matching-semantics)
        - [6.3.2 Availability Ranking Context and Response Signals](#632-availability-ranking-context-and-response-signals)
    - [6.4 Get Registration](#64-get-registration---get-registrybusinessesid)
    - [6.5 Update Registration](#65-update-registration---put-registrybusinessesid)
    - [6.6 Delete Registration](#66-delete-registration---delete-registrybusinessesid)
    - [6.7 Registry Governance](#67-registry-governance)

**PART II: DEPLOYMENT MODES**

- [7. UCP-Native Mode](#7-ucp-native-mode)
    - [7.1 Overview and When to Use](#71-overview-and-when-to-use)
    - [7.2 Profile Registration in /.well-known/ucp](#72-profile-registration-in-well-knownucp)
    - [7.3 Inherited Infrastructure](#73-inherited-infrastructure)
    - [7.4 Paid Bookings Extension Schema](#74-paid-bookings-extension-schema)
    - [7.5 Checkout Flow and Atomicity Guarantee](#75-checkout-flow-and-atomicity-guarantee)
    - [7.5.1 Merchant Policy Parity and Eligibility (UCP Overlay)](#751-merchant-policy-parity-and-eligibility-ucp-overlay)
    - [7.5.2 Agent Host Signal](#752-agent-host-signal)
    - [7.6 Free Services in UCP-Native Mode](#76-free-services-in-ucp-native-mode)
    - [7.7 End-to-End Flows](#77-end-to-end-flows)
- [8. Standalone Mode](#8-standalone-mode)
    - [8.1 Overview and When to Use](#81-overview-and-when-to-use)
    - [8.2 Business Profile (/.well-known/usp)](#82-business-profile-well-knownusp)
        - [8.2.1 Business Profile Fields](#821-business-profile-fields)
        - [8.2.2 Profile Hosting Requirements](#822-profile-hosting-requirements)
        - [8.2.3 Platform Profile](#823-platform-profile)
        - [8.2.4 Backward Compatibility](#824-backward-compatibility)
    - [8.3 Capability Negotiation](#83-capability-negotiation)
    - [8.4 Versioning](#84-versioning)
    - [8.5 Payment Integration](#85-payment-integration)
    - [8.6 End-to-End Flows](#86-end-to-end-flows)
    - [8.7 Payment Path Comparison](#87-payment-path-comparison)

**PART III: SHARED INFRASTRUCTURE**

- [9. Transport Bindings](#9-transport-bindings)
    - [9.1 REST Binding](#91-rest-binding)
        - [9.1.1 Idempotency](#911-idempotency)
        - [9.1.2 Pagination](#912-pagination)
        - [9.1.3 Discovery](#913-discovery)
        - [9.1.4 Request Signing](#914-request-signing)
        - [9.1.5 REST Binding Conformance](#915-rest-binding-conformance)
    - [9.2 MCP Binding](#92-mcp-binding)
        - [9.2.1 Method Mapping](#921-method-mapping)
        - [9.2.2 Request/Response Format](#922-requestresponse-format)
        - [9.2.3 Webhook Notifications](#923-webhook-notifications)
        - [9.2.4 MCP Binding Conformance](#924-mcp-binding-conformance)
    - [9.3 A2A Binding](#93-a2a-binding)
        - [9.3.1 Task-Type Mapping](#931-task-type-mapping)
        - [9.3.2 End-to-End Example: Booking Flow via A2A](#932-end-to-end-example-booking-flow-via-a2a)
        - [9.3.3 Agent Card](#933-agent-card)
        - [9.3.4 DataPart Conventions](#934-datapart-conventions)
        - [9.3.5 Session Management](#935-session-management)
        - [9.3.6 A2A Binding Conformance](#936-a2a-binding-conformance)
    - [9.4 Error Code Mapping](#94-error-code-mapping)
    - [9.5 Embedded Scheduling Protocol (ESP)](#95-embedded-scheduling-protocol-esp)
        - [9.5.1 Message Schemas](#951-message-schemas)
        - [9.5.2 Delegation Negotiation](#952-delegation-negotiation)
        - [9.5.3 Iframe Security](#953-iframe-security)
        - [9.5.4 Example Flow](#954-example-flow)
        - [9.5.5 Error Handling and Timeouts](#955-error-handling-and-timeouts)
        - [9.5.6 ESP Conformance](#956-esp-conformance)
    - [9.6 Transport Infrastructure for Standalone Mode](#96-transport-infrastructure-for-standalone-mode)
    - [9.7 Observability Join (Non-Normative Recommendation)](#97-observability-join-non-normative-recommendation)
- [10. Security](#10-security)
    - [10.1 USP Security Requirements](#101-usp-security-requirements)
    - [10.2 Security Infrastructure for Standalone Mode](#102-security-infrastructure-for-standalone-mode)

**PART IV: EXTENSIONS**

- [11. Extensions](#11-extensions)
    - [11.1 Waitlist Extension](#111-waitlist-extension)
    - [11.2 Buyer Calendar Free/Busy Extension](#112-buyer-calendar-freebusy-extension)
    - [11.3 Pay-at-Service Settlement Extension](#113-pay-at-service-settlement-extension)
    - [11.4 Booking Questions Extension](#114-booking-questions-extension)

**PART V: APPENDICES**

- [12. Operation Reference](#12-operation-reference)
- [13. IANA Considerations](#13-iana-considerations)
- [14. References](#14-references)
    - [14.1 Normative References](#141-normative-references)
    - [14.2 Informative References](#142-informative-references)
- [Appendix A. Future Vertical Considerations (Informative)](#appendix-a-future-vertical-considerations-informative)
- [Appendix B. Namespace Authority Migration (Informative)](#appendix-b-namespace-authority-migration-informative)
- [Authors' Addresses](#authors-addresses)

---

## 1. Introduction

The Universal Scheduling Protocol (USP) is an open standard that enables
consumer platforms and AI agents to **discover**, **check availability of**, and
**book** time-based services from businesses, covering appointments, group
sessions, reservations, and rentals across any commerce-enabled vertical.

**The problem.** Today's scheduling landscape is fragmented. iCalendar
([RFC 5545]) and CalDAV Scheduling ([RFC 6638]) handle calendar data
sharing within organizations. [OpenActive](https://openactive.io/open-booking-api/EditorsDraft/1.0CR3/) covers activity bookings for physical
sports. [schema.org/Service](https://schema.org/Service) models services for search engine indexing. None of them
provide a complete, interoperable path from catalog discovery through booking
and payment that works *across* organizations and commerce protocols. The gaps
are consistent:

- **Catalog discovery**: no standard way for a platform to ask what services a business offers, what their pricing and policies are, and when they are roughly available for scheduling.
- **Real-time availability**: no standard slot query API that returns specific bookable windows with assigned resources, capacity state, and hold support.
- **Booking lifecycle**: no unified create/confirm/reschedule/cancel model with webhooks and idempotency guarantees that works across platforms.
- **Payment coordination**: no flexible handoff model that works whether payment is free, redirect-based, or handled by an atomic commerce protocol.
- **Buyer context**: no mechanism for passing the buyer's own calendar commitments so that only non-conflicting slots are surfaced.

USP closes all five gaps in a single, cohesive protocol.

**Designed for agentic scheduling.** A growing share of scheduling interactions
are initiated and orchestrated by AI agents acting autonomously on behalf of
buyers, rather than humans clicking through UIs. USP is built from the ground up
for this model. Several features exist specifically to make agents effective:

*Availability hints* ([Section 3.6](#36-availability-hint)). Before issuing a
real-time slot query, an agent needs to know *when* it is productive to ask.
Each service carries an `availability_hint`, a machine-readable signal with the
next likely available window, a schedule pattern, and a staleness TTL. Agents
use this to skip empty date ranges and query only windows that are likely to
contain open slots, avoiding wasted API calls on dead periods.

*Buyer free/busy* ([Section 11.2](#112-buyer-calendar-freebusy-extension)). When
a platform knows the buyer's existing calendar commitments, it can pass them as a
`BuyerFreeBusy` object, a merged, anonymized list of opaque busy blocks across
calendar providers. The business pre-filters its availability response to exclude
slots that conflict with the buyer's schedule, so the agent only presents times
that actually work for the buyer.

*Slot-per-resource model* ([Section 4.1](#41-time-slot)). A slot returned from
an availability query is a fully self-contained booking token: it encodes both
the time window *and* the assigned resource (for example, a specific stylist or room).
If three stylists are free at 3 pm, the business returns three separate slots,
one per stylist. Picking a slot picks both the time and the resource in a single
step, eliminating the race condition between resource selection and booking
creation.

*Checkout modes* ([Section 7](#7-ucp-native-mode), [Section 8](#8-standalone-mode)).
USP does not prescribe a payment system. It defines two deployment paths.
**UCP-Native Mode** is for platforms that already use the Universal Commerce
Protocol: scheduling capabilities register directly in the UCP profile and
payment is handled atomically by UCP's checkout. **Standalone Mode** is for
self-contained deployments: the business surfaces a `payment_context` object
that platforms hand off to any checkout system, with redirect and ACP extension
variants also available. Free services skip payment entirely in both modes.

*Human escalation via actions* ([Section 5.2](#52-booking-schema)). When an
agent cannot complete a step autonomously, for example, when a business requires
a signed consent form or intake questionnaire before confirming, the booking
enters `requires_action` status. A handoff action carries a `continue_url` the
agent can hand to a human for out-of-band completion; a negotiated extension
action may instead be processed in a contract-conforming platform surface. Once resolved, the booking flow
resumes programmatically.

**Protocol structure.** USP defines the scheduling domain, service catalog,
availability, holds, and bookings, as the shared domain core (Sections 1-5),
applicable to both deployment modes. The mode sections (Section 7 UCP-Native, Section 8
Standalone) cover profile discovery, payment, and infrastructure specific to each path.
An optional Discovery Registry (Section 6) supports catalog discovery for the cold-start
problem of finding USP-enabled businesses. Transport, security, errors, and idempotency are covered
in Sections 9-10, referencing IETF standards directly. Extensions (Section 11) add
vertical-specific capabilities such as waitlist management and buyer calendar
integration.

The keywords **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this
document are to be interpreted as described in [RFC 2119] and [RFC 8174]. These
keywords **MUST** only carry their special meaning when they appear in all
capitals, as shown here.

### 1.1 Conventions

- Dates: [RFC 3339] (e.g., `2026-03-15T09:00:00-04:00`)
- Durations: [ISO 8601] (e.g., `PT60M`, `PT24H`, `P90D`)
- Currency amounts: Minor units / cents (e.g., `7500` = $75.00), transmitted as
  a JSON number or a decimal string (see [Integer Encoding](#integer-encoding))
- Timezones: [IANA Time Zone Database](https://www.iana.org/time-zones)
  identifiers (e.g., `America/New_York`)
- Member names: case-sensitive snake_case, exactly as the schemas define them
  (e.g., `service_id`, never `serviceId`; see [Member Names](#member-names))

**Time arithmetic.** Every timestamp on the wire **MUST** carry an offset. All
arithmetic on times **MUST** be performed on instants; local clock labels
**MUST NOT** be subtracted, compared, or used to derive durations. Equal
instants written with different offsets **MUST** compare equal. This applies to
slot durations, overlap detection, booking windows, hold expiry, and reminder
offsets alike. Scheduling runs on local time, so daylight-saving transitions are
routine rather than exceptional: see
[`103-dst-spanning-slot`](tests/vectors/flow/103-dst-spanning-slot.json) for two
worked cases where the wall-clock reading is wrong in opposite directions.

#### Member Names

JSON member names are case-sensitive and appear on the wire exactly as the
defining schema names them. Every member USP defines is snake_case (for example
`service_id`, `last_indexed_at`, `rank_signals`). Producers **MUST** emit those
names unchanged in request bodies, response bodies, MCP `params.arguments` and
`structuredContent`, webhook payloads, and profiles. This matches UCP, which is
snake_case throughout.

A member whose name differs from a defined name only in letter case or word
separators (for example `serviceId` or `ServiceId` for `service_id`) is not that
member. It is an unrecognized member, so it does not satisfy a `required`
constraint and carries none of the defined member's semantics.

The rule covers member names, not data. Keys that are values, such as capability
and extension names (`dev.usp-protocol.services.catalog`), keep the form their
own rules give them. Members defined by another specification keep that
specification's names, for example MCP `structuredContent` and `isError`, JSON-RPC
`jsonrpc`, and the [RFC 9457] Problem Details members. HTTP header names are
case-insensitive per HTTP and are outside this rule.

Most schemas allow additional members for extensibility, so schema validation
alone catches a renamed member only when the defined name is `required`. Test
vector [`201-camelcase-member-names`](tests/vectors/wire/201-camelcase-member-names.json)
is a schema-valid response that still does not conform.

> **Non-normative example (Protocol Buffers).** The default Protocol Buffers JSON
> mapping converts field names to lowerCamelCase, so an implementation generated
> from a `.proto` IDL emits `serviceId` unless configured otherwise. Either keep
> the original field names when printing, or pin each field's JSON name:
>
> ```java
> JsonFormat.printer().preservingProtoFieldNames().print(message);
> ```
>
> ```protobuf
> string service_id = 1 [json_name = "service_id"];
> ```

#### Integer Encoding

Monetary amount fields — those documented as minor currency units — **MAY** be
transmitted as either a JSON number or a decimal string. Consumers **MUST**
accept both forms and **MUST** treat them as equal. A producer **SHOULD NOT**
vary the form it emits for a given field between responses.

The string form **MUST** be a canonical decimal integer matching
`^-?[0-9]+$`: no leading `+`, no exponent, no thousands separator, and no
decimal point. Where a field also admits a fractional value — `pricing.deposit.value`,
which carries a percentage when `deposit.type` is `percentage` — the string form
**MUST** match `^-?[0-9]+(\.[0-9]+)?$`.

Both forms are permitted because JSON numbers are IEEE 754 doubles and cannot
represent every 64-bit integer exactly. The canonical Protocol Buffers JSON
mapping therefore serializes 64-bit integer fields as decimal strings, and it
does so unconditionally — any implementation generated from a Protobuf IDL
inherits that behavior rather than choosing it. A monetary field restricted to
JSON numbers would be one that such an implementation cannot emit conformantly.

Where a monetary field carries a numeric bound, the string form is constrained
to match: `esp.json` `params.amount` has `exclusiveMinimum: 0` and so admits
only `^[1-9][0-9]*$`, and `pay_at_service.json` `AtServiceSchedule.amount` has
`minimum: 0` and so admits `^[0-9]+$`. A bound expressed with `minimum` or
`exclusiveMinimum` does not constrain a string, so it is restated in the pattern
rather than lost.

Fields with a bounded domain — counts, capacities, party sizes, percentages,
pagination limits, waitlist positions, HTTP status codes — remain strictly
`integer`. They fit a 32-bit integer, are not subject to the 64-bit mapping, and
**MUST** be transmitted as JSON numbers.

### 1.2 Terminology

The following terms are used throughout this document:

| Term                | Definition                                                                                                                                                                                                                                                                                                                                                       |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Booking**         | A confirmed or pending reservation of a specific service at a specific time for a specific buyer. A booking has a lifecycle (create, confirm, reschedule, cancel, complete).                                                                                                                                                                                     |
| **Business**        | The entity offering time-based services. The business owns the schedule, resources, and booking policies. For payment purposes, the business is the Merchant of Record.                                                                                                                                                                                          |
| **BusyBlock**       | An opaque time block (`{start, end}`) from a buyer's calendar indicating the buyer is unavailable. Contains no event details. See [Section 11.2](#112-buyer-calendar-freebusy-extension).                                                                                                                                                                        |
| **Buyer**           | The person making and paying for the booking. Represented by a `buyer` object containing identity fields (name, email, phone). The buyer is the primary contact for booking management, payment, and notifications. When no separate `recipient` is specified, the buyer is also the person receiving the service.                                               |
| **BuyerFreeBusy**   | Aggregated free/busy data for a buyer, containing an array of `BusyBlock` entries merged across connected calendar providers. Used by platforms to filter business availability. See [Section 11.2](#112-buyer-calendar-freebusy-extension).                                                                                                                      |
| **Capability**         | A standalone feature a business supports, identified by a namespaced string (e.g., `dev.usp-protocol.services.catalog`). Each capability has a version, schema, and specification URL.                                                                                                                                                                                    |
| **Catalog Discovery**  | The process by which a platform, acting with buyer intent, finds which businesses and services to book. Typical artifacts include registry search ([Section 6](#6-discovery-registry-optional)), aggregated catalogs, and `availability_hint`. Catalog discovery is a directory and search activity; it does **not** exchange credentials or establish a platform-business commercial relationship. |
| **Action**             | A pending task the buyer must complete before a booking can be confirmed. Each action has a type and status, an optional expiry, and either a continue URL (handoff) or an `id` and `config` (negotiated extension action). Actions are returned in the ordered `actions` array on the booking when `status` is `requires_action`. The business determines which actions are required and their completion order. See [Section 5.2](#52-booking-schema). |
| **Checkout System**    | Any external commerce protocol or payment mechanism used to process payment for a booking. USP does not prescribe which checkout system to use. See [Section 7](#7-ucp-native-mode) (UCP-Native Mode) or [Section 8.5](#85-payment-integration) (Standalone Mode payment integration).                                                                           |
| **Extension**       | An optional module that augments a capability via the `extends` field. Extensions add functionality without modifying the base capability.                                                                                                                                                                                                                       |
| **Hold**            | A temporary reservation of a time slot that prevents double-booking during the booking flow. Holds have a short TTL and are automatically released on expiry.                                                                                                                                                                                                    |
| **Payment Context** | A universal handoff object containing amount, currency, line items, and metadata - everything a checkout system needs to process payment. In Standalone Mode, the `PaymentContext` is nested inside a payment action in the booking's `actions` array. See [Section 8.5.2](#852-payment-context).                                                                |
| **Platform**             | The consumer-facing application or AI agent acting on behalf of the buyer. Platforms orchestrate the scheduling journey from catalog discovery through booking and payment.                                                                                                                                                                                         |
| **Platform Onboarding**  | The out-of-band process of establishing a lasting integration between a platform and a business, typically once per platform-business pair. It may include OAuth client registration (DCR), checkout-path selection, and PSP credential storage. USP does not define the onboarding procedure. The `checkout_systems` field ([Section 8.2.1](#821-business-profile-fields)) supports compatibility assessment during profile discovery or platform onboarding; it is not consulted per transaction. |
| **Profile Discovery**    | The process by which a platform learns how to call a known business: fetching `/.well-known/usp` ([Section 8.2](#82-business-profile-well-knownusp)) or `/.well-known/ucp` ([Section 7.2](#72-profile-registration-in-well-knownucp)), resolving endpoints, and intersecting capabilities. [Section 9.1.3](#913-discovery) covers REST endpoint discovery via the business profile. |
| **Recipient**            | The person receiving the service, when different from the buyer. Represented by an optional `recipient` object on the booking with the same identity fields as `buyer`. When absent, the buyer is the recipient.                                                                                                                                                 |
| **Service**         | A time-based offering provided by a business (e.g., a haircut, yoga class, restaurant table, car rental). Each service has a type, duration, pricing, and policies.                                                                                                                                                                                              |
| **Slot**            | A specific, bookable time window for a service. Slots are computed dynamically from the business's schedule, resources, and existing bookings. Also referred to as "time slot."                                                                                                                                                                                  |
| **Vertical**        | A classification of service type that determines the scheduling semantics (e.g., `appointment`, `group`, `reservation`, `rental`). See [Section 1.3](#13-service-verticals).                                                                                                                                                                                     |

The three phases **Catalog Discovery**, **Profile Discovery**, and **Platform
Onboarding** disambiguate activities that unqualified "discovery" can otherwise
conflate. Implementors **MUST NOT** treat registry catalog search as platform
onboarding, or profile fetch as credential exchange. The capability identifier
`dev.usp-protocol.discovery.registry` and the section title Discovery Registry
([Section 6](#6-discovery-registry-optional)) are retained for wire stability.
OAuth Authorization Server Metadata Discovery
([Section 10.2.4](#1024-identity-linking)) retains the [RFC 8414] name.

Typical lifecycle (catalog discovery is optional when the business is already
known; platform onboarding is skipped when a relationship already exists):

```mermaid
flowchart LR
  A["Catalog discovery"] --> B["Profile discovery"]
  B --> C["Platform onboarding<br/>(out-of-band)"]
  C --> D["Booking"]
```

### 1.3 Service Verticals

USP defines the following core service verticals. The `type` field on a service*
*MUST** be set to one of these values, or to a vendor-defined vertical using
reverse-domain notation (e.g., `com.wix.services.courses`).

#### 1.3.1 Core Verticals

| Vertical      | Description                                                                                                                                     | Examples                                                  |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| `appointment` | A 1:1 session between a single client and a provider. The booking reserves one provider for one buyer at a specific time.                       | Salon, dental, consulting, personal training, therapy     |
| `group`       | A group session with limited capacity. Multiple buyers book into the same time slot, each occupying one or more spots up to a maximum capacity. | Yoga class, workshop, group fitness, cooking class        |
| `reservation` | A hold on a shared resource for a time window. The buyer reserves a specific resource (e.g., a table, a room) for a party of a given size.      | Restaurant table, conference room, venue, court booking   |
| `rental`      | Temporary exclusive use of equipment or space for a duration. The buyer takes possession of the resource for the rental period.                 | Car rental, studio space, equipment hire, vacation rental |
| `field_service` | A service performed at a location the buyer specifies (home, office, or other premises) rather than at the business's own location. Uses `channel.type: at_buyer_location` and `delivery_address` ([Section 5.2](#52-booking-schema)). Scheduling **SHOULD** account for travel time and service area. | Plumbing, cleaning, pest control, home repair, mobile equipment repair |

#### 1.3.2 Custom Verticals

Vendors **MAY** define custom verticals using their reverse-domain namespace:

```
com.{vendor}.services.{vertical_name}
```

Custom verticals **MUST** publish a specification and schema that define the
additional fields and semantics beyond the USP base service schema. Platforms
encountering an unrecognized vertical **SHOULD** fall back to treating the
service as an `appointment` type for basic scheduling operations.

For a list of scheduling domains under consideration for future standardization,
see [Appendix A](#appendix-a-future-vertical-considerations-informative).

### 1.4 Relationship to Other Standards

USP builds upon and complements several existing standards. This section
clarifies how USP relates to each and why a new protocol is necessary.

| Standard                                           | Relationship to USP                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
|----------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RFC 5545** (iCalendar) [RFC 5545]                | iCalendar defines the core data format for calendar events (`VEVENT`), free/busy information (`VFREEBUSY`), and scheduling objects. USP's booking and availability concepts are semantically related to iCalendar components. Businesses **SHOULD** support exporting confirmed bookings as iCalendar `VEVENT` objects for calendar integration. USP does not replace iCalendar but provides a higher-level commerce-aware scheduling protocol on top of similar concepts.         |
| **RFC 5546** (iTIP) [RFC 5546]                     | iTIP defines transport-independent scheduling methods (`REQUEST`, `REPLY`, `CANCEL`, `COUNTER`). USP's booking operations (create, confirm, reschedule, cancel) are semantically equivalent to iTIP methods. USP extends beyond iTIP by adding service discovery, real-time availability queries, slot holds, payment integration, and agentic transport bindings (MCP, A2A) that iTIP does not address.                                                                           |
| **RFC 6638** (CalDAV Scheduling) [RFC 6638]        | CalDAV Scheduling provides server-side implicit scheduling and free/busy queries. USP's availability query serves a similar purpose but is designed for cross-organization, platform-to-business interactions rather than intra-organization calendar sharing.                                                                                                                                                                                                                     |
| **RFC 7986** (New iCalendar Properties) [RFC 7986] | Adds `IMAGE`, `CONFERENCE` (virtual meeting URIs), and `REFRESH-INTERVAL` to iCalendar. USP's `channel.virtual_provider` and `images` fields overlap with these properties. Implementations **SHOULD** map these fields when exporting to iCalendar.                                                                                                                                                                                                                               |
| **schema.org/Service**                             | schema.org defines structured data types for services, offers, and actions (`ReserveAction`, `BookAction`). USP's service catalog complements schema.org: businesses **SHOULD** expose service catalog data as [schema.org/Service](https://schema.org/Service) structured data on their website for search engine discoverability (see [Section 3.2](#32-catalog-caching-and-indexing)), while the USP API provides the programmatic booking flow.                                |
| **OpenActive Open Booking API 1.0** [OpenActive]   | The Open Booking API is a W3C Community Group specification for booking physical activities, using RPDE feeds and schema.org data models. USP differs from OpenActive in three key ways: (1) USP provides a flexible payment integration model with multiple checkout path extensions, (2) USP is designed for agentic commerce with MCP/A2A bindings and availability hints for AI reasoning, and (3) USP covers a broader range of service verticals beyond physical activities. |
| **UCP** (Universal Commerce Protocol) [UCP]        | USP includes a UCP-Native Mode where scheduling capabilities register directly in the UCP profile. See [Section 7](#7-ucp-native-mode).                                                                                                                                                                                                                                                                                                                                            |
| **ACP** (Agentic Commerce Protocol)                | USP includes an ACP booking extension for Standalone Mode deployments. See [Section 8.5.6](#856-acp-booking-extension).                                                                                                                                                                                                                                                                                                                                                            |
| **RFC 9457** (Problem Details) [RFC 9457]          | USP uses RFC 9457 Problem Details for HTTP error responses. See [Section 9.1](#91-rest-binding).                                                                                                                                                                                                                                                                                                                                                                                   |
| **RFC 6749** (OAuth 2.0) [RFC 6749]                | USP uses OAuth 2.0 for authorization and identity linking. See [Section 10.2.3](#1023-authentication-and-authorization).                                                                                                                                                                                                                                                                                                                                                           |
| **RFC 9421** (HTTP Message Signatures) [RFC 9421]  | USP uses HTTP Message Signatures for webhook integrity verification ([Section 10.1.1](#1011-webhook-security)) and for platform request signing ([Section 9.1.4](#914-request-signing)), the RECOMMENDED way to satisfy [Section 10.1.6](#1016-platform-authentication-for-privileged-operations).                                                                                                                                                                                                                                                                                                                                                                 |

### 1.5 Deployment Modes

USP supports two deployment modes. An implementer of USP chooses one mode
based on their existing infrastructure and follows the implementation stages
associated with that deployment mode.
Both modes share the same domain core (Sections 1-5) for service catalog,
availability, and booking lifecycle.

#### 1.5.1 Choosing a Deployment Mode

| If your platform...                                             | Choose                                                | Read                                                                                                 |
|-----------------------------------------------------------------|-------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| Already supports [UCP][UCP]                                     | **UCP-Native Mode** ([Section 7](#7-ucp-native-mode)) | Sections 1-5, optionally 6, 7, 9.1-9.5, 10.1, optionally 11, 12-14                                   |
| Does not support UCP, or wants a standalone scheduling protocol | **Standalone Mode** ([Section 8](#8-standalone-mode)) | Sections 1-6, 8, 9 (all), 10 (all), optionally 11, 12-14                                             |
| Only offers free services                                       | Either <br/>mode (for discovery only)                 | Sections 1-5, optionally 6, chosen deployment mode's section (without the payment part), 9-10, 12-14 |

#### 1.5.2 UCP-Native Implementation Stages

If your platform supports UCP, follow these steps to add USP scheduling
capabilities:

1. **Register capabilities.** Declare `dev.usp-protocol.services.catalog`,
   `dev.usp-protocol.services.availability`, `dev.usp-protocol.services.bookings`, and optionally
   `dev.usp-protocol.services.paid_bookings` in your `/.well-known/ucp` profile.
   See [Section 7.2](#72-profile-registration-in-well-knownucp).
2. **Implement service catalog.** Expose the service catalog API (list services,
   get service, feed). See [Section 3](#3-service-catalog).
3. **Implement availability.** Expose availability query and optional hold
   mechanism. See [Section 4](#4-availability).
4. **Implement booking lifecycle.** Expose create, get, update, confirm, cancel,
   and reschedule booking operations. See [Section 5](#5-booking-lifecycle).
5. **If offering paid services:** Add the `paid_bookings` extension to your UCP
   checkout schema ([Section 7.4](#74-paid-bookings-extension-schema)) and
   implement the checkout
   flow ([Section 7.5](#75-checkout-flow-and-atomicity-guarantee)).
6. **If offering free services only:**
   Follow [Section 7.6](#76-free-services-in-ucp-native-mode) - no checkout
   integration needed.
7. **Implement USP-specific transport details** for your chosen binding (
   Sections 9.1-9.5). *
   *Skip [Section 9.6](#96-transport-infrastructure-for-standalone-mode)** - UCP
   provides your transport infrastructure.
8. **Implement USP-specific security requirements
   ** ([Section 10.1](#101-usp-security-requirements)). *
   *Skip [Section 10.2](#102-security-infrastructure-for-standalone-mode)** -
   UCP provides your security infrastructure.
9. **Optional:** Implement the waitlist
   extension ([Section 11](#11-extensions)).
10. **Optional:** Register in a discovery
    registry ([Section 6](#6-discovery-registry-optional)).
11. **Verify** against end-to-end flows ([Section 7.7](#77-end-to-end-flows)).

#### 1.5.3 Standalone Implementation Stages

If your platform does not use UCP, follow these steps:

1. **Create your business profile.** Publish a `/.well-known/usp` profile
   declaring your capabilities, transport endpoints, and optional checkout
   systems. See [Section 8.2](#82-business-profile-well-knownusp).
2. **Implement capability negotiation.** Support the `USP-Agent` header and
   server-selects negotiation model.
   See [Section 8.3](#83-capability-negotiation).
3. **Implement service catalog.** Expose the service catalog API (list services,
   get service, feed). See [Section 3](#3-service-catalog).
4. **Implement availability.** Expose availability query and optional hold
   mechanism. See [Section 4](#4-availability).
5. **Implement booking lifecycle.** Expose create, get, update, confirm, cancel,
   and reschedule booking operations. See [Section 5](#5-booking-lifecycle).
6. **If offering paid services:** Implement payment
   integration ([Section 8.5](#85-payment-integration)) - choose the generic
   payment flow ([Section 8.5.4](#854-embedded-and-generic-payment-flow)) and/or the ACP
   booking extension ([Section 8.5.6](#856-acp-booking-extension)).
7. **If offering free services only:**
   Skip [Section 8.5](#85-payment-integration) entirely.
8. **Implement transport binding** for your chosen transport (Sections 9.1-9.5)*
   *and** transport
   infrastructure ([Section 9.6](#96-transport-infrastructure-for-standalone-mode)).
9. **Implement security requirements
   ** ([Section 10.1](#101-usp-security-requirements)) **and** security
   infrastructure ([Section 10.2](#102-security-infrastructure-for-standalone-mode)).
10. **Optional:** Implement the waitlist
    extension ([Section 11](#11-extensions)).
11. **Optional:** Register in a discovery
    registry ([Section 6](#6-discovery-registry-optional)).
12. **Verify** against end-to-end flows ([Section 8.6](#86-end-to-end-flows)).

#### 1.5.4 Reading Path Summary

The following diagram shows the specification structure and how sections flow
between the deployment modes:

```mermaid
graph TD
    subgraph domainCore [Domain Core]
        S1["1. Introduction"] --> S2["2. Core Concepts"]
        S2 --> S3["3. Service Catalog"]
        S3 --> S4["4. Availability"]
        S4 --> S5["5. Booking Lifecycle"]
    end

    subgraph discovery [Discovery]
        S6["6. Discovery Registry (Optional)"]
    end

    subgraph ucpPath [UCP-Native Mode]
        S7["7. UCP-Native Mode"]
    end

    subgraph standalonePath [Standalone Mode]
        S8["8. Standalone Mode"]
    end

    subgraph shared [Shared Infrastructure]
        S9["9. Transport Bindings"]
        S9 --> S10["10. Security"]
    end

    subgraph extensions [Extensions]
        S11["11. Extensions"]
    end

    subgraph appendices [Appendices]
        S12["12. Operation Reference"]
        S12 --> S13["13. IANA"]
        S13 --> S14["14. References"]
    end

    S5 --> S6
    S5 --> S7
    S5 --> S8
    S6 -.-> S7
    S6 -.-> S8
    S7 --> S9
    S8 --> S9
    S10 --> S11
    S11 --> S12
```

| Implementer Type             | Sections to Read                                      | Skip Rules                                                                                                                                                       |
|------------------------------|-------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **UCP-Native (paid + free)** | 1-5, optionally 6, 7, 9-10, optionally 11, 12-14      | Skip [Sections 9.6](#96-transport-infrastructure-for-standalone-mode) and [10.2](#102-security-infrastructure-for-standalone-mode) (UCP provides infrastructure) |
| **Standalone (paid + free)** | 1-6, 8, 9-10 (all), optionally 11, 12-14              | Read all subsections                                                                                                                                             |
| **Free services only**       | 1-5, optionally 6, mode section (7 or 8), 9-10, 12-14 | Skip payment subsections in mode section                                                                                                                         |
| **Minimal v1**               | 1-5, mode section, 9-10                               | Skip extensions ([Section 11](#11-extensions)) entirely                                                                                                          |

---

## 2. Core Concepts

USP enables interoperability between platforms, businesses, and payment
providers for service commerce. This section introduces the key roles,
architectural principles, and protocol constructs.

### 2.1 Roles and Participants

USP defines interactions between four participants:

#### 2.1.1 Platform (Application / Agent)

The consumer-facing surface acting on behalf of the user. Platforms orchestrate
the full journey: catalog discovery, profile discovery, presenting availability,
and facilitating booking and payment.

- **Responsibilities:** Profile discovery via `/.well-known/usp`,
  querying availability, creating bookings, processing payment through whichever
  checkout system is available.
- **Examples:** AI scheduling assistants, super apps, search engines,
  marketplace platforms.

#### 2.1.2 Business

The entity offering time-based services. In USP, the business owns the schedule,
resources, and booking policies. For payment, the business remains the *
*Merchant of Record**.

- **Responsibilities:** Publishing a USP profile, exposing a service catalog,
  computing real-time availability, managing the booking lifecycle, providing
  payment actions with `payment_context` for paid services.
- **Examples:** Salons, clinics, fitness studios, restaurants, rental companies,
  consultancies.

#### 2.1.3 Credential Provider (CP)

A trusted entity that securely manages user payment instruments and identity.
Listing the CP role clarifies **PCI-DSS scope**: when buyers pay with a wallet
or tokenized instrument, the credential provider—not the platform or
business—often holds the sensitive payment credentials, which reduces what USP
implementations must handle directly. USP does not define APIs to credential
providers; checkout systems integrate with them as part of payment processing.

- **Examples:** Google Wallet, Apple Pay, digital identity providers.

#### 2.1.4 Payment Service Provider (PSP)

The financial infrastructure that processes payments. USP delegates all payment
processing to the checkout system, which in turn interacts with the PSP.

- **Examples:** Stripe, Adyen, PayPal, Braintree.

#### 2.1.5 Implementor Note: Expected Deployment Topology

While [Section 2.1](#21-roles-and-participants) describes the logical roles, in practice the 
business-side USP
implementation is almost always provided by a **SaaS platform** (e.g., Wix,
Square, Mindbody, Booksy) rather than by the individual business itself. The
salon owner does not implement USP endpoints -- their SaaS platform does, once,
on behalf of all its merchants.

This means the realistic implementor landscape is:

| Side                  | Who implements                                | Scale                                                        |
|-----------------------|-----------------------------------------------|--------------------------------------------------------------|
| **Business (server)** | SaaS scheduling platforms                     | One implementation serves thousands of merchants             |
| **Platform (client)** | Aggregators, AI agents, marketplace platforms | One integration consumes services across many SaaS providers |

This topology has important implications for the spec:

- **Features like the service catalog feed
  ** ([Section 3.1](#31-service-catalog-feed)), feed subscriptions, and hold
  abuse prevention are designed for SaaS-to-aggregator integration, not for
  individual businesses to build from scratch. SaaS platforms already have the
  infrastructure (change tracking, cursor-based pagination, soft-delete
  tombstones) to implement these features.
- **The `POST /services/list` endpoint** remains available for simpler,
  interactive use by platform UIs and AI agents that do not need bulk indexing.
- **Complexity budgets** in this spec are calibrated for professional platform
  teams on both sides, not for ad-hoc integrations.

Businesses that self-host USP without a SaaS platform **MAY** implement only the
capabilities they need. The modular capability system ensures that a minimal
implementation (catalog + availability + bookings) is viable without the feed,
subscriptions, or hold operations.

### 2.2 Commerce and Non-Commerce Services

USP supports both **paid services** that require payment integration and **free
or pay-later services** that operate standalone without any payment
infrastructure. This section defines the two operational modes and their
implications.

#### 2.2.1 Commerce Modes

> **These are not deployment modes.** A **commerce mode** describes *when money
> moves* for a service, and is determined per service by `requires_payment` and
> `payment_timing`. A **deployment mode** describes *which protocol stack the
> business runs*: UCP-Native ([Section 7](#7-ucp-native-mode)) or Standalone
> ([Section 8](#8-standalone-mode)). The two axes are independent, and a single
> business commonly offers services in more than one commerce mode.
>
> Earlier drafts named two of these modes "Standalone", which collided with the
> Standalone **deployment** mode and made "a Standalone service in UCP-Native
> Mode" read as a contradiction when it is an ordinary configuration.

| Commerce mode           | `requires_payment` | `payment_timing`   | Checkout Required? | Booking Confirmation Flow                                                                                               |
|-------------------------|--------------------|--------------------|--------------------|-------------------------------------------------------------------------------------------------------------------------|
| **No payment**          | `false`            | N/A                | No                 | `pending` → `confirmed` (auto mode) or `pending` → `confirmed` (manual mode, business approves)                         |
| **Pay at service**      | `true`             | `at_service`       | Not for payment    | `pending` → `confirmed`. Payment is collected in person at the time of service; no upfront digital payment is required. |
| **Pay at booking**      | `true`             | `at_booking`       | Yes                | `pending` → `requires_action` → (checkout) → `confirmed`                                                                |
| **Deposit at booking**  | `true`             | `deposit_required` | Yes                | `pending` → `requires_action` → (checkout for deposit) → `confirmed`                                                    |

The first two are **checkout-free** and the last two are **checkout-backed**.
That distinction, not the mode name, is what determines whether a business needs
payment infrastructure at all.

- **Checkout-free modes** (`No payment`, `Pay at service`): USP operates without
  any payment integration. These suit free community events, public library room
  reservations, government services, volunteer scheduling, and services where
  payment is collected in person. Neither involves a payment handler, a PSP, or
  any money moving digitally.

> **"Checkout-free" is about payment, not about the checkout object.** A
> `Pay at service` booking is normally created directly, with no checkout of any
> kind, in either deployment mode. A business may still choose to route one
> through a UCP checkout that collects nothing, so that the amount owed is
> recorded on an order or settles alongside a charged line item in a mixed cart;
> no instrument is supplied and nothing is charged. See
> [Section 7.6.1](#761-payment-timings-other-than-at_booking) and
> [Section 11.3](#113-pay-at-service-settlement-extension). A business offering
> only `No payment` or `Pay at service` services needs no checkout system in
> either deployment mode.
- **Checkout-backed modes** (`Pay at booking`, `Deposit at booking`): USP and a
  checkout system work together, and *how* they do so depends on the deployment
  mode. In UCP-Native Mode ([Section 7](#7-ucp-native-mode)), paid bookings use
  UCP's atomic checkout: there is no payment action, because payment is handled
  by the checkout itself. In Standalone Mode ([Section 8](#8-standalone-mode)),
  the `create_booking` response includes an `actions` array containing a payment
  action with a `payment_context` object; the platform processes payment through
  the available checkout system, then calls `confirm-payment` to finalize the
  booking.

#### 2.2.2 Payment Field Conditionality

The `payment` object on a booking is conditionally present based on the
service's payment configuration:

| `requires_payment` | `payment_timing`   | `payment` Object on Booking | Notes                                                                                                                                                 |
|--------------------|--------------------|-----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| `false`            | N/A                | **MUST** be omitted         | Free service. No payment fields.                                                                                                                      |
| `true`             | `at_service`       | **MAY** be present          | If present: `status: not_required`, `amount_due: 0`. `not_required` and `amount_due: 0` mean *nothing is owed digitally*, not that nothing is owed; the amount the buyer pays in person is carried by the payment term ([Section 11.3](#113-pay-at-service-settlement-extension)). The `amount` field reflects the service price for informational purposes. |
| `true`             | `at_booking`       | **MUST** be present         | `status: pending`, `amount_due` = full amount. In Standalone Mode, the booking's `actions` array includes a payment action with `payment_context`.    |
| `true`             | `deposit_required` | **MUST** be present         | `status: pending`, `amount_due` = deposit amount. In Standalone Mode, the booking's `actions` array includes a payment action with `payment_context`. |

See [Section 7.7](#77-end-to-end-flows) (UCP-Native Mode)
or [Section 8.6](#86-end-to-end-flows) (Standalone Mode) for complete end-to-end
examples.

### 2.3 High-Level Architecture

USP supports two deployment modes. Both share the same scheduling layer (
catalog, availability, booking). The payment path diverges based on the
deployment mode:

```mermaid
graph TD
    subgraph USP ["USP — Scheduling (shared)"]
        direction LR
        P[Platform / Agent] -- "catalog + availability + booking" --> B[Business]
    end

    subgraph UCP_Mode ["UCP-Native Mode"]
        direction LR
        P1[Platform] -- "create_checkout<br/>(booking extension)" --> UCP[UCP Checkout]
        UCP -- "complete_checkout<br/>(atomic: payment + booking)" --> PSP1[PSP]
    end

    subgraph Standalone_Mode ["Standalone Mode"]
        direction LR
        P2[Platform] -- "payment_context" --> CS[Checkout System]
        CS -- "process payment" --> PSP2[PSP]
        P2 -- "confirm-payment" --> B2[Business]
    end

    USP -- "paid booking<br/>(UCP platform)" --> UCP_Mode
    USP -- "paid booking<br/>(non-UCP platform)" --> Standalone_Mode
```

**UCP-Native Mode** ([Section 7](#7-ucp-native-mode)): Platforms that already
support UCP register USP scheduling capabilities directly in their
`/.well-known/ucp` profile. Paid bookings use UCP's atomic checkout -
`complete_checkout` finalizes both payment and booking in a single operation.
Infrastructure (profile discovery, negotiation, security, error handling) is inherited
from UCP.

**Standalone Mode** ([Section 8](#8-standalone-mode)): Platforms that do not use
UCP perform profile discovery via `/.well-known/usp` and use USP's own infrastructure.
For paid bookings, the business returns a booking with a payment action
containing a `payment_context` object that any checkout system can process. The
platform calls `confirm-payment` after payment succeeds.

Both modes share the same scheduling
operations ([Sections 3-5](#3-service-catalog)) and the same transport
bindings ([Section 9](#9-transport-bindings)). For free services, no checkout
system is needed in either mode.

**Profile hosting.** Business profile documents **MUST** be served over HTTPS,
**MUST NOT** redirect (clients **MUST** use the resolved final URL only), and
**SHOULD** include appropriate `Cache-Control` headers. Full normative
requirements are in [Section 8.2.2](#822-profile-hosting-requirements). The
machine-readable shapes are defined in [`schemas/profile.json`](schemas/profile.json)
(`$defs/BusinessProfile`, `$defs/PlatformProfile`) and
[`schemas/usp.json`](schemas/usp.json) (`$defs/business_schema`,
`$defs/platform_schema`).

**Graceful degradation.** When a buyer-facing flow cannot be completed entirely
through the API (for example, payment authentication or policy review), businesses
**SHOULD** provide a [`continue_url`](https://ucp.dev/latest/specification/shopping/checkout/#continue-url)
pointing to a web-based fallback so the buyer can finish the task in a browser.
USP uses this pattern on booking `actions` (for example, payment and waivers);
UCP-Native Mode uses it for checkout escalation. See
[Section 5.2](#52-booking-schema) and [Section 8.5.5](#855-redirect-flow-and-post-payment-return).

**Protocol version compatibility.** Businesses **MAY** support older USP protocol
versions by publishing a `supported_versions` map in the business profile (keys:
prior `YYYY-MM-DD` versions; values: URIs of version-specific profile documents).
See [Section 8.2.4](#824-backward-compatibility) and
[`schemas/usp.json`](schemas/usp.json) (`$defs/business_schema`, property
`supported_versions`).

### 2.4 Core Constructs

USP is built on three constructs:

| Construct        | Description                                                                                                                                                                            | Examples                                                                                                                                                                                                             |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Capabilities** | Self-contained features a business supports, declared using a registry pattern (object keyed by capability name). Each capability has a namespace, schema, and version.                    | `dev.usp-protocol.services.catalog`, `dev.usp-protocol.services.availability`, `dev.usp-protocol.services.bookings`                                                                                                                             |
| **Extensions**   | Optional modules that augment a capability via the `extends` field. Extensions use JSON Schema composition (`allOf`, `$defs`) to layer additional fields onto base capability schemas. | Waitlist management (extends bookings, [Section 11.1](#111-waitlist-extension)), paid bookings (extends UCP checkout, [Section 7.4](#74-paid-bookings-extension-schema)), vendor-specific loyalty (extends bookings) |
| **Transport Bindings** | Declarations of how USP traffic is carried (REST, MCP, A2A, embedded). The profile `services` registry maps reverse-domain service names to arrays of transport-specific bindings, each with a `transport` discriminator. Not to be confused with the **Service** domain entity (bookable offerings) in [Section 3](#3-service-catalog). | REST (OpenAPI 3.x), MCP (OpenRPC / JSON-RPC), A2A (Agent Card). See [Section 9](#9-transport-bindings) and [`schemas/usp.json`](schemas/usp.json) (`$defs/ServiceBinding`). |

**Capability entries (profiles).** Each object in a profile’s `capabilities`
registry declares support for one capability version. Normative JSON Schema:
[`schemas/usp.json`](schemas/usp.json) — [`$defs/ProfileCapabilityEntry`](schemas/usp.json)
for business and platform profiles (requires `spec` and `schema`); [`$defs/CapabilityEntry`](schemas/usp.json)
for the base shape; response metadata uses only `version` in each negotiated
capability object ([`$defs/response_schema`](schemas/usp.json)).

| Field     | Type            | Required              | Description |
| --------- | --------------- | --------------------- | ----------- |
| `version` | string          | **Yes**               | Capability version (`YYYY-MM-DD`). |
| `spec`    | string (URI)    | **Yes** (in profiles) | URL to the human-readable capability specification. Required in business and platform profiles; omitted in response metadata entries that only declare the negotiated version. |
| `schema`  | string (URI)    | **Yes** (in profiles) | URL to the machine-readable JSON Schema for the capability. Required in business and platform profiles; omitted in response metadata entries that only declare the negotiated version. |
| `extends` | string or array | No                    | Parent capability name(s) for extensions. |

**Version requirements (extension schemas).** Extension JSON Schemas **SHOULD**
declare a top-level `requires` object (alongside schema metadata) with:

- `protocol`: an object giving a minimum (and optionally maximum) USP protocol
  version required for correct operation, and
- `capabilities`: a map from parent capability names to `{min, max?}` version
  ranges.

If `requires` is present, platforms and businesses **MUST** verify the
negotiated protocol and capability versions satisfy these constraints during
schema resolution; incompatible extensions **MUST** be excluded from the active
capability set. This mirrors the pattern used in the Universal Commerce Protocol
(UCP) for extension compatibility.

### 2.5 Namespace Governance

USP uses reverse-domain notation for capability names:

```
{reverse-domain}.{service}.{capability}
```

The `dev.usp-protocol.*` namespace is governed by the USP body. Vendors **MUST** use
their own domain (e.g., `com.wix.services.courses`).

#### Governance model

| Namespace pattern | Authority   | Governance         |
|-------------------|-------------|--------------------|
| `dev.usp-protocol.*`       | usp-protocol.dev | USP governing body |
| `com.{vendor}.*`  | {vendor}.com | Vendor organization |
| `org.{org}.*`     | {org}.org   | Organization       |

#### Spec URL binding

The `spec` and `schema` URLs on each capability entry **MUST** use origins that
match the reverse-domain namespace authority of the capability name. Platforms
**MUST** validate this binding when processing profiles.

**Rejection is per entry, not per profile.** When a capability entry's `spec` or
`schema` origin does not match the authority for its namespace, the platform
**MUST** discard **that capability entry** and **MUST** continue processing the
remaining entries in the profile. The platform **MUST NOT** reject the whole
profile on this basis alone, because one malformed vendor entry would otherwise
make an entire business undiscoverable. A discarded entry is treated exactly as
if the business had not advertised that capability: the platform **MUST NOT**
call the operations it would have enabled.

Platforms **SHOULD** record the discarded entry for operator diagnostics.
Platforms **MUST NOT** attempt to repair a mismatched URL by substituting the
expected origin, because the mismatch may indicate that the entry was authored
by a party other than the namespace authority.

| Namespace prefix   | Required URL origin (scheme + host)   |
|--------------------|---------------------------------------|
| `dev.usp-protocol.*`        | `https://usp-protocol.dev/...`                 |
| `com.{vendor}.*`   | `https://{vendor}.com/...`            |
| `org.{org}.*`      | `https://{org}.org/...`               |

Field definitions are in [`schemas/usp.json`](schemas/usp.json) (`$defs/CapabilityEntry`,
`$defs/ProfileCapabilityEntry`).

Within the `dev.usp-protocol.*` namespace, capabilities are organized by scope:

- `dev.usp-protocol.services.*` — Business-facing capabilities that the business
  declares and platforms consume (e.g., `dev.usp-protocol.services.catalog`,
  `dev.usp-protocol.services.availability`).
- `dev.usp-protocol.platform.*` — Platform-scoped capabilities that the platform
  declares and implements internally. These do not require business-side
  support (e.g., `dev.usp-protocol.platform.calendar_freebusy`).

### 2.6 Multi-Location Businesses

For businesses with multiple locations (chains, franchises), a single USP
endpoint **MAY** serve all locations through a unified profile. The business
profile includes a `locations` array that enumerates the locations it manages:

```json
{
  "usp": {
    "version": "2026-08-20",
    "business": {
      "name": "Sunrise Wellness Studio",
      "timezone": "America/New_York",
      "currency": "USD",
      "locations": [
        {
          "id": "loc_nyc",
          "name": "NYC Downtown",
          "address": "123 Main St, New York, NY 10001"
        },
        {
          "id": "loc_la",
          "name": "LA West",
          "address": "456 Sunset Blvd, Los Angeles, CA 90028"
        }
      ]
    }
  }
}
```

When multiple locations share a single endpoint, the feed, list, and
availability operations **SHOULD** accept an optional `location_id` filter so
platforms can scope requests to a specific location:

```
GET /services/feed?cursor=crs_a1b2c3d4e5f6&limit=50&location_id=loc_nyc
```

Similarly, `POST /services/list` and `POST /availability/query` **SHOULD** accept
`location_id`. Each service's `locations[]`
field ([Section 3.3](#33-service-schema)) and each slot's `location`
field ([Section 4.1](#41-time-slot)) identify which location a service or slot
belongs to.

> **Note:** Alternatively, each location **MAY** publish its own independent
> `/.well-known/usp` profile (e.g., `nyc.sunrisewellness.com`,
> `la.sunrisewellness.com`), in which case no multi-location protocol extensions
> are needed -- each location operates as a standard single-location USP business.

### 2.7 Error Handling Overview

USP separates **business outcome** feedback from **protocol** failures:

- **Business outcomes** are successful HTTP exchanges where the business reports
  a scheduling or policy result using a `messages[]` array (REST: in the JSON
  body; MCP: in `result.structuredContent.messages[]`). Each message uses `type`, `code`, `content`,
  and optional `severity`. See [Section 9.4](#94-error-code-mapping) for standard
  codes and severities.
- **Protocol errors** use HTTP status codes with [RFC 9457] Problem Details in
  the REST binding and JSON-RPC `error` objects in the MCP binding, as mapped in
  [Section 9.4](#94-error-code-mapping).

State-changing operations that create or modify resources (for example, booking
creation, cancellation, rescheduling, payment confirmation) **SHOULD** use an
idempotency key: the `Idempotency-Key` header in REST or `_meta.usp.idempotency_key`
in MCP. Semantics and conflict behavior are defined in
[Section 9.1.1](#911-idempotency).

---

## 3. Service Catalog

**Capability:** `dev.usp-protocol.services.catalog`

The catalog enables platforms to **discover what services a business offers** -
types, pricing, policies, resources, and delivery channels.

### 3.1 Service Catalog Feed

Businesses **SHOULD** publish a service catalog feed for aggregators and
indexing platforms. The feed enables incremental synchronization - aggregators
maintain a cursor and fetch only changed records since their last sync, rather
than re-fetching the entire catalog.

**Feed Endpoint** - `GET /services/feed`

The feed returns a paginated, chronologically ordered list of service records,
sorted by `modified_at` ascending. This design follows the Realtime Paged Data
Exchange (RPDE) pattern used by [OpenActive] and is analogous to product feeds
in commerce platforms. The response **MAY** include an optional `messages[]`
array (e.g., partial results when `feed_status` is `degraded`).

Request:

```json
GET /services/feed?cursor=crs_a1b2c3d4e5f6&limit=50
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "items": [
    {
      "state": "updated",
      "modified_at": "2026-03-10T09:15:00Z",
      "data": {
        "id": "svc_haircut_001",
        "business_id": "biz_glamour_salon_nyc",
        "name": "Women's Haircut & Style",
        "type": "appointment",
        "...": "full service object"
      }
    },
    {
      "state": "deleted",
      "modified_at": "2026-03-10T10:00:00Z",
      "data": {
        "id": "svc_old_service_002",
        "business_id": "biz_glamour_salon_nyc"
      }
    }
  ],
  "pagination": {
    "next_cursor": "crs_f7g8h9i0j1k2",
    "has_more": true
  },
  "feed_meta": {
    "feed_generated_at": "2026-03-10T10:05:00Z",
    "total_services": 47,
    "feed_status": "healthy"
  }
}
```

| Field                         | Type    | Required | Description                                                                                                                                                                                                                                                  |
|-------------------------------|---------|----------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `items[].state`               | string  | **Yes**  | `updated` (new or modified service) or `deleted` (service removed; aggregators **MUST** prune this from their index).                                                                                                                                        |
| `items[].modified_at`         | string  | **Yes**  | RFC 3339 timestamp of when this record was last modified. Defines the feed's sort order. It is **not** the cursor: see `pagination.next_cursor`.                                                                                                             |
| `items[].data`                | object  | **Yes**  | Full service object for `updated` state; object containing only `id` for `deleted` state.                                                                                                                                                                    |
| `pagination.next_cursor`      | string  | **Yes**  | Opaque cursor to pass as the `cursor` query parameter on the next request. Aggregators **MUST NOT** parse or construct it.                                                                                                                                   |
| `pagination.has_more`         | boolean | **Yes**  | Whether more records exist beyond this page.                                                                                                                                                                                                                 |
| `feed_meta.feed_generated_at` | string  | **Yes**  | RFC 3339 timestamp of when this feed page was computed. Aggregators can use this to detect stale feeds.                                                                                                                                                      |
| `feed_meta.total_services`    | integer | **Yes**  | Total number of active (non-deleted) services in the business's catalog. Aggregators can use this to verify completeness of their index.                                                                                                                     |
| `feed_meta.feed_status`       | string  | **Yes**  | Health status of the feed. `healthy`: feed is fully up-to-date. `degraded`: feed may be missing recent changes (e.g., partial index rebuild in progress). `rebuilding`: feed is being regenerated from scratch; aggregators **SHOULD** expect a full resync. |

**Feed ordering and cursor semantics.**

The feed is a **resumable stream**, not a snapshot. Businesses **MUST** order
feed items by the tuple `(modified_at, id)` ascending, and **MUST** apply the
`id` component as a deterministic tie-break so that records sharing a
`modified_at` have one stable, total order across requests. Without the
tie-break, records with identical timestamps can straddle a page boundary and
be silently skipped or duplicated on resume.

`pagination.next_cursor` is an **opaque token** that encodes the position of
the last item on the page - in practice the `(modified_at, id)` tuple, though
the encoding is the business's choice and **MUST NOT** be relied upon.
Aggregators **MUST** treat it as an opaque string, **MUST NOT** parse or
construct it, and **MUST** pass it back verbatim as the `cursor` query
parameter. This is the same opacity rule that
[Section 3.13](#313-catalog-conformance-requirements) item 10 applies to every
catalog endpoint, and the same rule as the shared cursor model in
[Section 9.1.2](#912-pagination).

> **Naming, not semantics:** the feed response field is named `next_cursor`
> while other paginated operations name it `cursor`. That is a **naming**
> difference retained for backward compatibility. The opacity contract is
> identical. Earlier drafts described this value as a timestamp string; that
> description was wrong and contradicted the opacity requirement.

Because the cursor encodes a position in `(modified_at, id)` order rather than
a wall-clock time, a business **MUST NOT** require aggregators to supply a
timestamp to resume. An aggregator that has lost its cursor **MUST** restart
from the beginning of the feed by omitting `cursor`.

The `List Services` operation ([Section 3.12](#312-operations)) remains
available for interactive use by platform UIs and AI agents. The feed endpoint
is designed for bulk indexing by aggregators.

### 3.2 Catalog Caching and Indexing

Service catalog data is relatively static - services, pricing, and policies
change infrequently compared to real-time availability. Platforms and
aggregators **SHOULD** cache catalog data rather than querying it on every user
interaction.

**Recommended caching strategies:**

- **Merchant aggregators** (e.g., Google Merchant Center): Catalog data **SHOULD
  ** be indexed by consuming the service catalog
  feed ([Section 3.1](#31-service-catalog-feed)) via incremental cursor-based
  synchronization. This enables pre-indexed service discovery and search across
  businesses without real-time API calls. Aggregators **SHOULD** synchronize at
  least once per hour for high-frequency businesses and once per day for
  low-frequency businesses.
- **Web crawlers and structured data**: Businesses **SHOULD** additionally
  expose service catalog data
  as [schema.org/Service](https://schema.org/Service) structured data on their
  website, enabling search engines and discovery platforms to index services
  through standard web scraping. This is complementary to the API - the
  structured data provides discoverability, while the USP API provides the
  programmatic booking flow.
- **Platform-level caching**: Platforms **SHOULD** cache catalog responses
  according to HTTP `Cache-Control` headers. Platforms **SHOULD** refresh cached
  catalog data at intervals between 1 and 24 hours, depending on the business
  vertical and rate of change.

Availability and booking, by contrast, are real-time operations and **MUST NOT**
be served from stale caches.

#### 3.2.1 Structured Data Mapping Guide

When exposing service catalog data
as [schema.org/Service](https://schema.org/Service) structured data, businesses*
*SHOULD** use the following mapping from USP service fields to schema.org
properties:

| USP Field                               | schema.org Property                            | Notes                                                                                                 |
|-----------------------------------------|------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| `name`                                  | `schema:name`                                  | Direct mapping.                                                                                       |
| `description`                           | `schema:description`                           | Direct mapping.                                                                                       |
| `type`                                  | `schema:serviceType`                           | Map USP vertical to a human-readable service type string.                                             |
| `pricing.amount`                        | `schema:offers.price`                          | Convert from minor units to decimal (e.g., `7500` -> `75.00`).                                        |
| `pricing.currency`                      | `schema:offers.priceCurrency`                  | Direct mapping (ISO 4217).                                                                            |
| `pricing.model`                         | `schema:offers.priceSpecification`             | Use `UnitPriceSpecification` for `hourly`/`per_person`; `CompoundPriceSpecification` for `variable`.  |
| `channel.type: virtual`                 | `schema:availableChannel.serviceType`          | Set to `OnlineOnly`. Include `schema:offers.availableDeliveryMethod` as `DeliveryModeDirectDownload`. |
| `channel.type: at_business_location`    | `schema:availableChannel.serviceLocation`      | Map to `schema:Place` with address.                                                                   |
| `channel.type: at_buyer_location`       | `schema:areaServed`                            | Map `channel.service_area`, if present, to `schema:areaServed`. Do not publish the buyer's `delivery_address` as structured data — it is per-booking buyer data, not a business location.                                        |
| `locations[]`                           | `schema:areaServed` / `schema:serviceLocation` | Map each location to a `schema:Place`.                                                                |
| `availability_hint.next_available_date` | `schema:availabilityStarts`                    | Approximate; use with `schema:Offer`.                                                                 |
| `media[].url` (type=image)              | `schema:image`                                 | Direct mapping. Filter to `type: "image"` entries.                                                    |
| `media[].url` (type=video)              | `schema:video`                                 | Map to `schema:VideoObject`.                                                                          |
| `policies.cancellation`                 | `schema:cancellationPolicy`                    | Map `free_cancellation_until` to a human-readable string or use `schema:MerchantReturnPolicy`.        |
| `duration.fixed`                        | `schema:providerMobility` / custom             | No direct schema.org equivalent; use `schema:duration` on the `Event` if modeling as an event.        |
| `capacity.max`                          | `schema:maximumAttendeeCapacity`               | For `group` and `reservation` types.                                                                  |

This mapping ensures consistent discoverability across search engines while the
USP API provides the programmatic booking flow.

### 3.3 Service Schema

> **JSON Schema:** [/$defs/Service](schemas/catalog.json)

The service object represents a bookable offering from a business. Each service
has a type (vertical), duration, pricing, policies, and optional resource
requirements.

| Field               | Type                         | Required | Description                                                                                                                                                                                                                                                                                                                                |
|---------------------|------------------------------|----------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `id`                | string                       | **Yes**  | Unique service identifier, scoped to the business. Opaque to the platform. The composite key `(business_id, id)` is globally unique.                                                                                                                                                                                                       |
| `business_id`       | string                       | **Yes**  | Identifier of the business that owns this service. Populated by the provider in API responses. Together with `id`, forms the globally unique composite key for a service. Required for cross-business discovery, cached catalog aggregation, and agent-to-agent hand-off. See [Section 3.4](#34-business-id-and-cross-business-discovery). |
| `provider`          | Provider                     | No       | Inline business metadata for display without a separate profile fetch. See [Section 3.3.3](#333-provider-schema). Aligns with UCP's seller object.                                                                                                                                                                                        |
| `name`              | string                       | **Yes**  | Human-readable display name for the service (e.g., "Women's Haircut & Style").                                                                                                                                                                                                                                                             |
| `description`       | string \| Description        | No       | Service description. Accepts either a plain string (backward compatible) or a structured `Description` object with multiple format variants. See [Section 3.3.2](#332-description-schema).                                                                                                                                                 |
| `type`              | string                       | **Yes**  | The service vertical. **MUST** be one of the core verticals (`appointment`, `group`, `reservation`, `rental`, `field_service`) or a vendor-defined vertical using reverse-domain notation. See [Section 1.3](#13-service-verticals).                                                                                                                        |
| `categories`        | Array\[ServiceCategory\]     | No       | Multi-taxonomy category labels. Each entry has required `taxonomy` plus optional `id`, `name`, `parent_id`, `value`, and `primary`. The simple single-category case is a one-element array with `taxonomy: "merchant"`. See **Category rules** below.                                                                                                                                         |
| `duration`          | Duration                     | **Yes**  | Duration configuration. See [Section 3.7](#37-duration).                                                                                                                                                                                                                                                                                   |
| `pricing`           | Pricing                      | **Yes**  | Pricing model and amounts. See [Section 3.8](#38-pricing).                                                                                                                                                                                                                                                                                 |
| `locations`         | Array\[Location\]            | No       | Physical or virtual locations where the service is offered. Each location has `{id, name, address, coordinates}`.                                                                                                                                                                                                                          |
| `resources`         | Array\[ResourceRequirement\] | No       | Required staff, rooms, or equipment. See [Section 3.10](#310-resource-requirement).                                                                                                                                                                                                                                                        |
| `channel`           | object                       | **Yes**  | Delivery channel for the service. See channel types below.                                                                                                                                                                                                                                                                                 |
| `policies`          | ServicePolicies              | **Yes**  | Booking, cancellation, rescheduling, and payment policies. See [Section 3.9](#39-service-policies).                                                                                                                                                                                                                                        |
| `capacity`          | object                       | No       | `{min, max, waitlist}` - **REQUIRED** for `group` and `reservation` types. `min`: minimum party size accepted. `max`: maximum participants per slot. `waitlist`: boolean indicating whether waitlist is enabled when slots are full.                                                                                                       |
| `media`             | Array\[Media\]               | No       | Service media items (images, videos). See [Section 3.3.1](#331-media-schema). Replaces the previous `images` field.                                                                                                                                                                                                                         |
| `images`            | Array\[object\]              | No       | **Deprecated.** Alias for `media` for backward compatibility. If both `images` and `media` are present, `media` takes precedence. New implementations **SHOULD** use `media`.                                                                                                                                                               |
| `rating`            | object                       | No       | Aggregate service rating. `value` (number, required): average rating. `scale_min` (number, default 1): minimum scale value. `scale_max` (number, required): maximum scale value (e.g., 5). `count` (integer): number of reviews. Aligns with UCP rating object.                                                                            |
| `status`            | string                       | No       | Service lifecycle status: `active` (default, bookable), `suspended` (temporarily unavailable), `archived` (no longer offered, retained for history). Absent means `active`. A `service.suspended` webhook event **MUST** set this to `suspended`.                                                                                          |
| `handle`            | string                       | No       | URL-friendly slug for the service (e.g., `womens-haircut-style`). Aligns with UCP handle.                                                                                                                                                                                                                                                  |
| `url`               | string                       | No       | Canonical service page URL on the business's website. Aligns with UCP url.                                                                                                                                                                                                                                                                  |
| `tags`              | Array\[string\]              | No       | Freeform tags for categorization and search (e.g., `["relaxation", "deep-tissue", "prenatal"]`). Aligns with UCP tags.                                                                                                                                                                                                                     |
| `metadata`          | object                       | No       | Business-defined custom data extending the standard service model. Freeform key-value object. Platforms **SHOULD** pass through opaquely. Aligns with UCP metadata.                                                                                                                                                                         |
| `availability_hint` | AvailabilityHint             | No       | Approximate availability summary for agent-assisted discovery. See [Section 3.6](#36-availability-hint).                                                                                                                                                                                                                                   |
| `links`             | Array\[Link\]                | No       | Typed links to policy and information pages specific to this service (e.g., cancellation policy page, waiver form). Each entry: `{type, url, title}`. Platforms **SHOULD** surface these during the booking flow — before the buyer confirms — so terms are visible at decision time. Well-known `type` values: `cancellation_policy`, `rescheduling_policy`, `terms_of_service`, `privacy_policy`, `waiver`, `faq`. Complements `provider.links[]` which carries business-level policies. |
| `localized`         | LocalizedFields              | No       | Per-locale overrides for human-readable text fields. Keys are IETF BCP 47 language tags (e.g., `es`, `fr`, `zh-Hant`). The top-level fields (`name`, `description`, etc.) serve as the default/fallback locale. See [Section 3.5](#35-localization).                                                                                       |
| `booking_question_sets` | Array\[BookingQuestionSet\] | No   | Booking questions extension. Every active business-defined question set, at most 20, published before create. Carries semantics only when the extension is negotiated. See [Section 11.4.3](#1143-question-set-definitions). |
| `required_buyer_fields` | Array\[string\]          | No       | Booking questions extension. Core `Buyer` members the service requires although they are not booking questions (for example `phone_number`). See [Section 11.4.3](#1143-question-set-definitions). |

**Category rules:**

> **JSON Schema:** [/$defs/ServiceCategory](schemas/catalog.json)

Each `categories[]` entry:

| Field       | Type    | Required | Description |
|-------------|---------|----------|-------------|
| `taxonomy`  | string  | **Yes**  | Labeling system this entry belongs to. Well-known values include `merchant` (the merchant's own taxonomy) and external systems such as `google_business_profile`, `google_product_category`. Open extensible string, not a closed enum. |
| `id`        | string  | No       | Stable identifier within that taxonomy. Primarily used on the merchant entry. Catalog filters match against `id` values. |
| `name`      | string  | No       | Human-readable display label in the default locale. Primarily on the merchant or primary entry. |
| `parent_id` | string  | No       | Identifier of the parent category within the same taxonomy, enabling hierarchy (e.g., Wellness to Massage). |
| `value`     | string  | Conditional | Taxonomy-native identifier, path, or code (e.g., `beauty > hair > haircut`, `job_type_id:hair_styling`). Optional on `merchant` entries; **REQUIRED** for external (non-`merchant`) taxonomies. |
| `primary`   | boolean | No       | When `true`, marks this entry as the single canonical primary category. At most one entry **MAY** set `primary` to `true`. |

Normative rules:

1. An entry **MUST** carry at least one of `id`, `name`, or `value`. External (non-`merchant`) taxonomies **MUST** carry `value`.
2. Exactly one entry is canonical (primary). If exactly one entry has `primary: true`, that is the primary. If no entry sets `primary`, and exactly one entry has `taxonomy: "merchant"`, that entry is the primary. If neither disambiguates, the first entry in array order is the primary. Never more than one `primary: true`.
3. The primary entry is the source for display, localization (`localized.category_name` overrides the primary entry's `name`), and registry projection of `ServiceSearchResult.category`.
4. Category filter parameters that carry IDs, including catalog `category_id` and `categories` and registry `categories`, **MUST** use flat ID strings, not display labels. Catalog filters **MUST** match the primary entry's `id` and **MAY** match any entry's `id`. Registry service filters match the IDs projected in `ServiceSearchResult.category_ids` as defined in [Section 6.3.1](#631-filter-matching-semantics).
5. Registry display projection: `ServiceSearchResult.category` (flat string) is derived from the primary entry with pick order: primary `name`, else primary `value`, else primary `id`, else the first entry's `value`, else the service `type`. This display string is not a registry category filter token.
6. Registry ID projection: `ServiceSearchResult.category_ids` contains the indexed `categories[].id` values that the registry exposes as filter tokens. Each emitted ID **MUST** round-trip through the registry service `categories` filter and match the same service when all other filters are unchanged.

**Example (multi-taxonomy):**

```json
"categories": [
  {
    "taxonomy": "merchant",
    "id": "cat_haircut",
    "name": "Haircut",
    "parent_id": "cat_hair",
    "value": "beauty > hair > haircut",
    "primary": true
  },
  {
    "taxonomy": "google_business_profile",
    "value": "job_type_id:hair_styling"
  }
]
```

**Channel types:**

| `channel.type` | Description                                                                                                                  | Additional Fields                                                                                                                    |
|----------------|------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------|
| `at_business_location` | Service is delivered at the business's physical location. The buyer travels there.                                   | `instructions`: optional arrival instructions.                                                                                       |
| `at_buyer_location`    | Service is delivered at a location the buyer specifies. The business travels there. The `POST /bookings` request **MUST** include `delivery_address` ([Section 5.3.1](#531-create-booking---post-bookings)), echoed back on the `Booking` object ([Section 5.2](#52-booking-schema)). | `instructions`: optional access or preparation instructions. `service_area`: optional free-text description of the geographic area served. |
| `virtual`      | Service is delivered remotely via video/audio call.                                                                          | `virtual_provider`: platform name (e.g., "Zoom", "Google Meet"). `instructions`: join instructions or a link provided after booking. |
| `phone`        | Service is delivered via phone call.                                                                                         | `instructions`: optional call-in details.                                                                                            |
| `hybrid`       | Service can be delivered via more than one of the above channels, at the buyer's choice. The buyer selects the channel during booking. | `virtual_provider`, `instructions`, `service_area`. The booking request **SHOULD** include the buyer's channel preference.            |

#### 3.3.1 Media Schema

The `media` array contains typed media items for the service. Each entry
describes a single image, video, or other media resource. This aligns with
UCP's media model.

| Field      | Type    | Required | Description                                                                                                                 |
|------------|---------|----------|-----------------------------------------------------------------------------------------------------------------------------|
| `type`     | string  | **Yes**  | Media format type: `image`, `video`. Additional types **MAY** be added in the future; platforms **MUST** ignore unknown types. |
| `url`      | string  | **Yes**  | URL to the media resource (HTTPS).                                                                                          |
| `alt_text` | string  | No       | Accessibility text describing the media. **RECOMMENDED** for all media items.                                               |
| `role`     | string  | No       | Display role: `hero` (primary banner), `gallery` (additional images/videos), `thumbnail` (small preview). Default: `gallery`. |
| `width`    | integer | No       | Width in pixels. **RECOMMENDED** for images and videos to enable responsive layouts without fetching the resource.           |
| `height`   | integer | No       | Height in pixels. **RECOMMENDED** for images and videos.                                                                    |

**Migration from `images`:** The previous `images` field used `{url, alt, type}`
where `type` was the display role (`hero`, `gallery`, `thumbnail`). The new
`media` field separates the media format (`type`) from the display role
(`role`), and renames `alt` to `alt_text` for consistency with UCP and
accessibility standards. Businesses **SHOULD** migrate to `media`. If both
`images` and `media` are present on a service, platforms **MUST** use `media`.

#### 3.3.2 Description Schema

The `description` field accepts either a plain string (backward compatible) or
a structured object with multiple format variants. This aligns with UCP's
`Description` type.

**Plain string (backward compatible):**

```json
"description": "A full haircut and styling session with one of our experienced stylists."
```

**Structured object:**

```json
"description": {
  "plain": "A full haircut and styling session with one of our experienced stylists.",
  "markdown": "A full **haircut and styling** session with one of our experienced stylists.\n\n- Consultation\n- Shampoo\n- Cut & blow-dry"
}
```

| Field      | Type   | Required    | Description                                                                                                                                   |
|------------|--------|-------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| `plain`    | string | **Yes**     | Plain text content. Always required as the universal fallback.                                                                                |
| `markdown` | string | No          | Markdown-formatted content.                                                                                                                  |
| `html`     | string | No          | HTML-formatted content. Platforms **MUST** sanitize before rendering — strip scripts, event handlers, and untrusted elements.                 |

At least `plain` **MUST** be provided. Platforms **SHOULD** prefer the richest
format they can safely render (`html` > `markdown` > `plain`), falling back to
`plain` for unsupported formats.

When a plain string is provided instead of an object, platforms **MUST** treat
it as equivalent to `{"plain": "<the string>"}`.

#### 3.3.3 Provider Schema

The optional `provider` object carries inline business metadata on the service,
so platforms can display the business name, website, and policy links without a
separate profile fetch. This is particularly valuable for multi-business search
results, cached catalogs, and AI agents describing services to buyers. Aligns
with UCP's `seller` object on product variants.

The `provider` is a lightweight subset of the business profile — not a
replacement. Platforms that need the full profile (capabilities, endpoints,
signing keys) **MUST** still fetch `/.well-known/usp`.

| Field   | Type          | Required | Description                                                                                            |
|---------|---------------|----------|--------------------------------------------------------------------------------------------------------|
| `name`  | string        | **Yes**  | Business display name (e.g., "Glamour Salon NYC").                                                     |
| `url`   | string        | No       | Business website URL.                                                                                  |
| `links` | Array\[Link\] | No       | Typed links to policy and information pages. See link types below.                                     |

**Link object:**

| Field   | Type   | Required | Description                                                                                                          |
|---------|--------|----------|----------------------------------------------------------------------------------------------------------------------|
| `type`  | string | **Yes**  | Link type. Well-known values: `privacy_policy`, `terms_of_service`, `refund_policy`, `cancellation_policy`, `faq`.   |
| `url`   | string | **Yes**  | URL to the linked page.                                                                                              |
| `title` | string | No       | Display text for the link. When provided, use instead of generating from `type`.                                     |

Platforms **SHOULD** handle unknown `type` values gracefully by displaying
them using the `title` field or omitting the link.

Example:

```json
"provider": {
  "name": "Glamour Salon NYC",
  "url": "https://glamoursalon.nyc",
  "links": [
    {
      "type": "cancellation_policy",
      "url": "https://glamoursalon.nyc/policies/cancellation"
    },
    {
      "type": "terms_of_service",
      "url": "https://glamoursalon.nyc/terms",
      "title": "Booking Terms"
    }
  ]
}
```

### 3.4 Business ID and Cross-Business Discovery

The `business_id` field makes every service object **self-describing** — it
carries the identity of the business that offers it, even after the service
object leaves the API response context.

This is critical in agentic workflows where services are routinely aggregated,
cached, and passed between systems:

| Scenario                           | Why `business_id` matters                                                                                                                                                             |
|------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Cross-business semantic search** | An agent indexes services from hundreds of businesses into a single search index. When a match is found, the agent needs to know which business to call for availability and booking. |
| **Cached catalog aggregation**     | Platforms cache service catalogs (the spec recommends 1-24 hour caching). The cache is a flat collection; `business_id` preserves the association.                                    |
| **Agent-to-agent hand-off**        | A discovery agent passes a service object to a booking agent. Without `business_id`, the receiving agent cannot act on it.                                                            |
| **Collision prevention**           | Two businesses may both have a service with `id: "haircut-1"`. The composite key `(business_id, id)` ensures global uniqueness.                                                       |

**Rules:**

- Providers **MUST** populate `business_id` in all API responses that contain
  service objects (list, get, feed, webhooks).
- Platforms **MUST NOT** send `business_id` in create or update requests — the
  business context is established by the API endpoint and authentication.
- The composite key `(business_id, id)` is the globally unique identifier for a
  service across the entire USP ecosystem.

### 3.5 Localization

The optional `localized` field provides per-locale overrides for human-readable
text fields on a service. The top-level fields (`name`, `description`,
primary `categories[].name`, `channel.instructions`) serve as the default/fallback locale.
The `localized` field uses IETF BCP 47 language tags as keys.

This design allows platforms to cache a single service object containing all
translations, rather than making per-locale API calls or maintaining multiple
cached copies. It is especially important for businesses serving multilingual
audiences.

**Localizable fields:**

| `localized` key        | Overrides                              |
|------------------------|----------------------------------------|
| `name`                 | `service.name`                         |
| `description`          | `service.description`                  |
| `category_name`        | primary `service.categories[].name`    |
| `channel_instructions` | `service.channel.instructions`         |

**Example:**

```json
{
  "id": "svc_haircut_001",
  "business_id": "biz_glamour_salon_nyc",
  "name": "Women's Haircut & Style",
  "description": "A full haircut and styling session.",
  "localized": {
    "name": {
      "es": "Corte y Peinado para Mujer",
      "fr": "Coupe & Coiffure Femme"
    },
    "description": {
      "es": "Una sesión completa de corte y peinado.",
      "fr": "Une séance complète de coupe et coiffure."
    },
    "category_name": {
      "es": "Cortes de pelo",
      "fr": "Coupes de cheveux"
    }
  }
}
```

**Rules:**

- The `localized` field is **optional**. Services without it use their top-level
  text fields for all locales.
- Platforms **SHOULD** resolve the buyer's preferred locale by matching against
  available keys, falling back to the top-level field when no match is found.
- Providers **SHOULD** include translations for all locales they actively
  support.

### 3.6 Availability Hint

An optional, lightweight summary of a service's near-term availability. The hint
is designed for AI agents and platforms that need to make smart decisions about*
*what date ranges to query** before hitting the real-time availability API. It
is cached alongside catalog data and serves as "Tier 0" of the availability
funnel (see [Section 4.4 - Caching Strategy](#44-caching-strategy)).

The hint captures the same information a receptionist would give over the phone:
a natural-language snapshot of when the business is open, busy, or booked out.
Businesses **SHOULD** regenerate this field every 1-6 hours, or whenever
availability changes significantly (e.g., a day transitions from available to
fully booked).

> **Important:** The availability hint is an **approximation**. Platforms **MUST
NOT** use it as a substitute for real-time availability queries. It is strictly
> a guide for narrowing the date range and reducing unnecessary API calls. The
> structured availability API (day-level and slot-level) remains the source of
> truth.

| Field                 | Type   | Required | Description                                                                                                                                                                                                                               |
|-----------------------|--------|----------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `summary`             | string | **Yes**  | Natural-language description of near-term availability. Aimed at AI agents for reasoning about which dates to query. Example: *"Fully booked this week. Next week we have good availability on Tuesday afternoon and Wednesday morning."* |
| `generated_at`        | string | **Yes**  | RFC 3339 timestamp of when this hint was generated. Records snapshot creation time; while a hint remains usable its age **MUST NOT** continuously reduce availability rank (see [Section 6.3.2](#632-availability-ranking-context-and-response-signals)). |
| `valid_until`         | string | No       | Optional RFC 3339 instant after `generated_at` when this snapshot stops being usable for availability ranking.                                                                                                                          |
| `next_available_date` | string | No       | `YYYY-MM-DD` service-local date of the earliest available start across all duration entries. **Required** when any bitmap contains a set bit; **MUST** be omitted when every bitmap is all-zero or when `slot_bitmaps` is absent.        |
| `slot_bitmaps`        | array  | No       | Optional array of [AvailabilitySlotBitmap](#362-structured-slot-bitmaps) entries, one per represented bookable duration. When present it **MUST** be non-empty. A hint that carries only `summary` and `generated_at` is valid.            |

#### 3.6.1 Agent Use Cases

The availability hint is particularly valuable for AI agents that orchestrate
scheduling on behalf of users. The following table summarizes the key use cases
and how the hint helps in each:

| #  | Use Case                               | Agent Scenario                                          | How the Hint Helps                                                                                                                                                                                                    |
|----|----------------------------------------|---------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1  | **First-available search**             | "Book me a haircut as soon as possible."                | `next_available_date` lets the agent jump directly to the first opening instead of scanning day-by-day from today.                                                                                                    |
| 2  | **Multi-business comparison**          | "Find me a massage therapist available this Thursday."  | The agent reads hints from multiple businesses' cached catalogs and filters out those marked as booked - without making any availability API calls.                                                                   |
| 3  | **Flexible date negotiation**          | "I'm flexible - find me a good time next week."         | The `summary` names specific days with openings, so the agent can propose smart options conversationally before querying slot-level.                                                                                  |
| 4  | **Proactive rescheduling**             | A booking is canceled; the agent helps the user rebook. | The agent reads the hint from the cached catalog and immediately suggests alternate days, enabling a faster rescheduling flow.                                                                                        |
| 5  | **Availability-aware recommendations** | "I want to book a yoga class this weekend."             | The agent ranks services not just by relevance but by likelihood of availability, avoiding the pattern of recommending a class only to discover it's full.                                                            |
| 6  | **Smart date range scoping**           | Agent builds a calendar view for the user.              | The hint identifies fully-booked periods, so the agent only queries day-level for the remaining open range - reducing payload size and API load.                                                                      |
| 7  | **Long-horizon search**                | "Book me with Dr. Smith - I don't care when."           | The hint says "booked solid for 3 weeks, next opening around April 1," letting the agent set expectations and target a narrow query window across a large booking horizon.                                            |
| 8  | **Multi-service bundling**             | "Haircut and color treatment back-to-back."             | Hints for each service reveal overlapping open days, so the agent intersects constraints from the hints before querying - reducing API fan-out.                                                                       |
| 9  | **Off-peak targeting**                 | "When is the cheapest time to book?"                    | The hint identifies low-demand windows (e.g., midweek mornings), which the agent can infer as likely off-peak pricing for services with `variable` pricing models.                                                    |
| 10 | **Background pre-qualification**       | Agent compiles a daily briefing of scheduling options.  | Hints from the user's preferred businesses are read entirely from the cached catalog - zero availability API calls - to produce a summary like "Your salon has openings Tuesday; your dentist is booked until April." |

#### 3.6.2 Structured slot bitmaps

##### Why a bitmap

The hint answers a discovery question, not a booking question: **which candidate
start times were approximately bookable when the catalog snapshot was made?**
`summary` answers it in prose. `slot_bitmaps` answers it as a finite set of
integer indices on a time ruler, so a consumer can reason about it mechanically.
One bit records one candidate start without repeating a timestamp or slot
object, which keeps many possible starts compact.

USP uses the 32-bit Roaring portable format because availability can be sparse
on a nearly full calendar or dense on a quiet calendar, and Roaring stays
compact in both cases while supporting set intersection, cardinality, and
minimum directly. Standard Base64 is only the JSON transport wrapper around the
portable Roaring bytes; consumers decode the bytes to an integer set before
interpreting them.

A 1-bit says that at least one unit was approximately bookable for one start and
duration when sampled. It is not a capacity count, a live slot, or permission to
skip the real-time availability query.

`availability_hint` is optional on a service, and `slot_bitmaps` is optional
within the hint. A producer that did not sample a structured availability grid
**MAY** publish a summary-only hint, and **MUST** omit `slot_bitmaps` rather
than publishing an empty array or a dummy all-zero ruler to mean unknown. When
`slot_bitmaps` is present it **MUST** be non-empty and every entry **MUST**
conform to the wire contract below.

`slot_bitmaps` is an array because JSON cannot carry two properties with the same name, and one service can have more than one bookable duration. Each array entry is one duration-specific ruler: its own `duration`, time origin, tick spacing, length, encoding, and bitmap. A duration **MUST** appear at most once in the array. Shared snapshot metadata (`summary`, `generated_at`, optional `valid_until`, and conditional `next_available_date`) lives on the hint. Per-duration time-grid metadata lives on the entry.

Each `AvailabilitySlotBitmap` object **MUST** contain:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `duration` | string | **Yes** | ISO 8601 duration of the booking that this bitmap describes (for example `PT60M`). |
| `starts_at` | string | **Yes** | RFC 3339 instant of bit 0. This is the first candidate start time on this ruler, not the hint generation time. |
| `start_interval` | string | **Yes** | ISO 8601 duration between consecutive candidate starts. Independent of `duration`. |
| `slot_count` | integer | **Yes** | Number of candidate starts on this ruler. **MUST** be in the range 1 through 4294967296. Every decoded bitmap index **MUST** be strictly less than `slot_count`. |
| `encoding` | string | **Yes** | **MUST** be `roaring32-portable-base64`. |
| `bitmap` | string | **Yes** | Standard Base64 of a 32-bit Roaring portable serialization (RoaringFormatSpec). Set bits are candidate starts with at least one approximately bookable unit. |

`generated_at` **MUST NOT** be treated as bit 0. It is a freshness timestamp. `starts_at` **MAY** be later than `generated_at` (for example, the hint is generated at 07:30 and the shop opens at 09:00).

The producer **MAY** publish `valid_until` as an RFC 3339 instant after `generated_at`. It states when the snapshot stops being usable for availability ranking. When `valid_until` is absent, a registry **MAY** apply a documented validity policy appropriate to the service or vertical. Freshness is about whether the hint is usable, not about how good the service is. While a hint is usable, its age **MUST NOT** continuously reduce its score.

If any duration bitmap contains a set bit, `next_available_date` **MUST** be present and **MUST** equal the service-local calendar date of the earliest available start across all duration entries. If every duration bitmap is all-zero, `next_available_date` **MUST** be omitted. An all-zero bitmap means sampled and known empty; an omitted `availability_hint` means unknown.

Producers **MUST NOT** encode unknown values as `0`, `""`, a zero-length blob, an empty array, or a dummy all-zero ruler. In particular, `next_available_date` **MUST** be omitted rather than sent as `""` when there is no sampled opening. Consumers **MUST** map absent data to a neutral availability signal, never to maximum soonness. Malformed, unsupported, expired, or out-of-range bitmap data **MUST** be treated as absent ranking data and **MUST NOT** cause the service to be excluded from search results.

The following fragment shows a service whose catalog duration is a range, with one bitmap per selectable duration.

```json
{
  "id": "svc_back_massage_001",
  "business_id": "biz_downtown_spa",
  "name": "Back Massage",
  "type": "appointment",
  "duration": {
    "range": {
      "min": "PT60M",
      "max": "PT90M",
      "step": "PT30M"
    }
  },
  "availability_hint": {
    "summary": "Good availability this morning and late afternoon. Midday is mostly booked, and 90-minute sessions are limited to 9:00-9:30 and after 16:00.",
    "generated_at": "2026-03-14T07:30:00-04:00",
    "valid_until": "2026-03-14T19:30:00-04:00",
    "next_available_date": "2026-03-14",
    "slot_bitmaps": [
      {
        "duration": "PT60M",
        "starts_at": "2026-03-14T09:00:00-04:00",
        "start_interval": "PT30M",
        "slot_count": 17,
        "encoding": "roaring32-portable-base64",
        "bitmap": "OjAAAAEAAAAAAAcAEAAAAAAAAQACAAYACgAOAA8AEAA="
      },
      {
        "duration": "PT90M",
        "starts_at": "2026-03-14T09:00:00-04:00",
        "start_interval": "PT30M",
        "slot_count": 16,
        "encoding": "roaring32-portable-base64",
        "bitmap": "OjAAAAEAAAAAAAMAEAAAAAAAAQAOAA8A"
      }
    ]
  }
}
```

The two `slot_bitmaps` entries share the same `starts_at` and `start_interval` in this example, but their 1-bits differ because a longer booking fits fewer starts. Consumers **MUST** read each duration ruler independently and **MUST NOT** derive one duration's bitmap from another's.

The Roaring format allows the same set to serialize in more than one valid byte layout (for example run containers versus an array container). Consumers **MUST** compare decoded integer sets. Consumers **MUST NOT** treat Base64 string equality as set equality, and cache keys **MUST NOT** assume byte-stable re-indexing.

#### 3.6.3 What `start_interval` is

`start_interval` is the spacing of the grid of candidate start times that the bits sit on. It answers "how far apart are consecutive bits?", which is a different question from "how long is the booking?" (`duration`).

`start_interval` is **per bitmap entry**. Two entries on the same service **MAY** use different `starts_at`, `start_interval`, and `slot_count` values. Publishing it on the entry lets a consumer turn a bit index into a start instant without fetching other catalog fields.

`start_interval` **MUST NOT** be treated as a restatement of `booking_window.slot_interval` ([Section 3.9](#39-service-policies)). That policy is the business's advertised generation interval for live slots. The ruler's tick spacing is the grid this snapshot used, and those two durations can differ. Consumers **MUST** decode each entry using that entry's `start_interval` and **MUST NOT** substitute `booking_window.slot_interval`.

`duration` and `start_interval` are independent, and both are required on each bitmap entry:

| Field | Meaning | Example |
| --- | --- | --- |
| `duration` | How long the booking occupies | `PT60M` or `PT90M` |
| `start_interval` | Gap between consecutive bits | `PT30M` |

When `start_interval` is smaller than `duration`, consecutive 1-bits describe overlapping windows. That is normal and intentional. A 90-minute booking starting at 09:00 and another starting at 09:30 are two legitimate options that cannot both be taken.

The bits do not mean "occupied minutes." They mean "a booking of this `duration` can start at this tick."

#### 3.6.4 How one bitmap maps onto time

Think of a ruler whose tick marks are candidate **start times**, not occupied minutes.

```text
generated_at  07:30-04:00     (freshness only; not a slot start)

starts_at     09:00-04:00     bit 0
              09:30-04:00     bit 1
              10:00-04:00     bit 2
              10:30-04:00     bit 3
              11:00-04:00     bit 4
              ...
              last tick       bit (slot_count - 1)

Each 1-bit means: a booking of this entry's duration can start at that tick.
Each 0-bit means: no known availability for that start.
```

The mapping **MUST** be:

```text
start(i) = starts_at + i * start_interval
end(i)   = start(i) + duration
i in [0, slot_count)
```

All arithmetic **MUST** use instants (RFC 3339), not local clock labels. Equal instants with different offsets **MUST** compare equal.

A 1-bit **MUST** mean at least one approximately bookable unit exists for that start and duration at hint generation time. It **MUST NOT** be interpreted as a resource count, remaining capacity, or a live availability guarantee. Platforms **MUST NOT** treat the bitmap as a substitute for real-time slot queries ([Section 4](#4-availability)).

With `duration` `PT60M` and `start_interval` `PT30M`, bits 2 and 3 both being 1 means two overlapping 60-minute windows (10:00-11:00 and 10:30-11:30).

```text
09:00  09:30  10:00  10:30  11:00  11:30  12:00  12:30
  1      0      1      1      0      0      1      0
  |------60m------|
         (taken)
                |------60m------|
                       |------60m------|
                                      (taken)
                                             |------60m------|
```

`slot_count` is the length of the ruler. It is required because 32-bit Roaring indices only go from 0 through 4294967295, and because an open-ended buyer preference ("anytime after Tuesday") has to stop somewhere. Consumers **MUST** clip intent projection to `[0, slot_count)`.

### 3.7 Duration

The duration object defines how long a service takes. Exactly one of `fixed`,
`range`, or `undetermined` **MUST** be provided. Buffers define non-bookable
prep/cleanup time that the business needs between consecutive bookings.

**Fixed duration:**

```json
{
  "fixed": "PT60M",
  "buffer_after": "PT15M"
}
```

**Variable duration (buyer selects):**

```json
{
  "range": {
    "min": "PT30M",
    "max": "PT120M",
    "step": "PT30M"
  }
}
```

**Undetermined duration (no meaningful duration to display):**

```json
{
  "undetermined": true
}
```

| Field           | Type    | Required    | Description                                                                                                                                                                                                                                                                                                                    |
|-----------------|---------|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `fixed`         | string  | Conditional | ISO 8601 duration. **REQUIRED** if neither `range` nor `undetermined` is present. The exact duration of the service.                                                                                                                                                                                                           |
| `range`         | object  | Conditional | **REQUIRED** if neither `fixed` nor `undetermined` is present. `{min, max, step}` - all ISO 8601 durations. The buyer selects a duration within this range in increments of `step`.                                                                                                                                            |
| `undetermined`  | boolean | Conditional | Set to `true` when the service has no meaningful duration to display (e.g., consultations, custom quotes, "call for estimate" services). **MUST NOT** be combined with `fixed` or `range`. When set, platforms **SHOULD NOT** display duration information to the buyer. Buffers **MAY** still be set for scheduling purposes. |
| `buffer_before` | string  | No          | ISO 8601 duration. Non-bookable prep time before the service (e.g., room setup). This time is blocked on the schedule but not visible to the buyer.                                                                                                                                                                            |
| `buffer_after`  | string  | No          | ISO 8601 duration. Non-bookable cleanup time after the service (e.g., sanitization between clients).                                                                                                                                                                                                                           |

### 3.8 Pricing

The pricing object defines how a service is priced. The combination of `model`
and the service's `requires_payment` / `payment_timing` fields **MUST** conform
to the validation rules in [Section 3.11](#311-validation-rules).

| Field         | Type    | Required    | Description                                                                                                                                                                                                                                                                                                                     |
|---------------|---------|-------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `model`       | string  | **Yes**     | The pricing model. See pricing model values below.                                                                                                                                                                                                                                                                              |
| `amount`      | integer | Conditional | Price in minor currency units (e.g., `7500` = $75.00). **REQUIRED** when `model` is `fixed`, `hourly`, or `per_person`. **MUST NOT** be present when `model` is `free`. **MAY** be absent when `model` is `variable` (price is determined at slot query time).                                                                  |
| `currency`    | string  | **Yes**     | ISO 4217 currency code (e.g., `USD`, `EUR`, `GBP`). **REQUIRED** even when `model` is `free` (to establish the business's operating currency).                                                                                                                                                                                  |
| `price_range` | object  | No          | `{min, max}` — displayable price range in minor currency units (same currency as `currency`). **RECOMMENDED** when `model` is `variable`, `hourly`, or `per_person`, so platforms can display a price range without querying availability. Aligns with UCP's `price_range` on products. See below.                              |
| `deposit`     | object  | No          | `{type, value, refundable}` - **REQUIRED** when `payment_timing` is `deposit_required`. `type`: `fixed` (absolute amount) or `percentage` (of the total price). `value`: the deposit amount or percentage. `refundable`: boolean indicating if the deposit is refundable upon cancellation within the free cancellation window. |

**Price range:**

When `model` is `variable`, `hourly`, or `per_person`, the catalog-level
`amount` may not represent the actual price the buyer will pay (it depends on
slot, duration, or party size). The optional `price_range` object provides a
displayable min/max so platforms can show "from $50 – $150" without querying
availability first.

| Field | Type    | Required | Description                                    |
|-------|---------|----------|------------------------------------------------|
| `min` | integer | **Yes**  | Minimum price in minor currency units.         |
| `max` | integer | **Yes**  | Maximum price in minor currency units.         |

Both `min` and `max` are denominated in the same currency as `pricing.currency`.
When `model` is `fixed`, `price_range` is redundant (min = max = amount) and
**SHOULD** be omitted. When `model` is `free`, `price_range` **MUST NOT** be
present.

**Pricing model values:**

| Model        | Description                                                                                                                                                                                                                                                 |
|--------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `fixed`      | A single, fixed price for the service regardless of duration or party size.                                                                                                                                                                                 |
| `hourly`     | Price is per hour (or per unit of duration). The total is computed as `amount * duration_in_hours`.                                                                                                                                                         |
| `per_person` | Price is per participant. The total is computed as `amount * party_size`.                                                                                                                                                                                   |
| `variable`   | Price varies based on factors such as time of day, demand, day of week, or provider. The actual price is returned on each time slot in the availability response (`slot.pricing`). The catalog `amount` **MAY** be omitted or set to a base/starting price. |
| `free`       | No charge for the service. `amount` **MUST NOT** be present. The service `requires_payment` **MUST** be `false`.                                                                                                                                            |

### 3.9 Service Policies

Machine-readable policies that enable agents to make informed decisions about
booking, cancellation, rescheduling, and payment. These policies govern the
booking lifecycle and **MUST** be enforced by the business.

| Field               | Type    | Required    | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
|---------------------|---------|-------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `cancellation`      | object  | **Yes**     | Cancellation policy. `allowed`: boolean, whether cancellation is permitted. `free_cancellation_until`: ISO 8601 duration before the service start time within which cancellation incurs no fee (e.g., `PT24H` = free cancellation up to 24 hours before). `late_cancellation_fee`: integer, fixed fee in minor currency units charged for cancellations after the free window. `late_cancellation_fee_percentage`: integer (0-100), percentage of the service price charged for cancellations after the free window. Only one of `late_cancellation_fee` or `late_cancellation_fee_percentage` **SHOULD** be set, and a business whose late-cancellation fee is a percentage **MUST NOT** publish it as `late_cancellation_fee`. `no_cancellation_after`: ISO 8601 duration, the point after which cancellation is no longer permitted (e.g., `PT1H` = cannot cancel within 1 hour of start). |
| `rescheduling`      | object  | **Yes**     | Rescheduling policy. `allowed`: boolean. `free_reschedule_until`: ISO 8601 duration before start time for free rescheduling. `max_reschedules`: integer, maximum number of times a booking can be rescheduled (prevents abuse). `fee`: integer, fee in minor currency units for rescheduling outside the free window.                                                                                                                                                                                                                 |
| `no_show`           | object  | No          | No-show policy. `fee`: integer, fixed fee in minor currency units. `fee_percentage`: integer (0-100), percentage of the service price charged as a no-show fee. Only one of `fee` or `fee_percentage` **SHOULD** be set. `grace_period`: ISO 8601 duration after the scheduled start time before the booking is marked as a no-show (e.g., `PT15M` = 15-minute grace period).                                                                                                                                                         |
| `booking_window`    | object  | No          | Booking window constraints, and every member is independently optional. Omit the object, or any member of it, when the business states no such constraint - see the presence rule below. `min_advance`: ISO 8601 duration, minimum time before the slot start that a booking can be made (e.g., `PT2H` = must book at least 2 hours in advance). `max_advance`: ISO 8601 duration, maximum time in advance a booking can be made (e.g., `P60D` = can book up to 60 days ahead). `slot_interval`: ISO 8601 duration, the interval at which slots are generated (e.g., `PT30M` = slots start every 30 minutes).                                                                                      |
| `confirmation_mode` | string  | **Yes**     | `auto`: booking is confirmed immediately upon creation (or upon payment completion if payment is required). `manual`: booking requires explicit business approval. The business **SHOULD** respond within 24 hours. If the booking advertises `expires_at` and the business does not confirm before that deadline, the booking transitions to `canceled` per [Section 5.2](#52-booking-schema).                                                                                                                                                         |
| `requires_payment`  | boolean | **Yes**     | Whether this service requires any payment. `false` for free services. `true` for all paid services (including pay-at-service). See [Section 2.2](#22-commerce-and-non-commerce-services).                                                                                                                                                                                                                                                                                                                                             |
| `payment_timing`    | string  | Conditional | **REQUIRED** when `requires_payment` is `true`. **MUST NOT** be present when `requires_payment` is `false`. One of: `at_booking` (full payment collected digitally before confirmation), `at_service` (payment collected in person at time of service), `deposit_required` (partial payment collected digitally before confirmation, remainder at service time).                                                                                                                                                                      |

**Presence is the advertisement for `booking_window`.** A business that constrains
how far ahead or how late a booking may be made **MUST** state the constraint it
enforces. A business that does not constrain it **MUST** omit the member, and
**MAY** omit `booking_window` entirely when it constrains none of the three. A
consumer **MUST NOT** read an omitted member as an unbounded window, a zero
minimum, or any default interval; it means the business has stated nothing, and
the consumer learns the real answer by attempting the booking.

Requiring all three made the field unusable for its purpose. An implementation
whose upstream states no window had to invent values to satisfy the schema, and a
consumer then could not tell `max_advance: P365D` "the merchant allows a year" from
`max_advance: P365D` "the implementation had nothing to say". `slot_interval` is
the sharpest case: a business that does not publish a generation interval has no
honest value to send, and a fabricated one is a claim about when appointments can
start. This mirrors `expires_at` in [Section 5.2](#52-booking-schema), where
omission is already conformant and already means "no such claim".

`ServicePolicies` governs booking lifecycle timing (cancellation windows,
confirmation mode, payment timing). It **does not** declare minimum age, audience
tiers, or merchant-mandated checkboxes. For how businesses surface mandatory
acceptances and enforce eligibility without new catalog fields, see
[Section 7.5.1](#751-merchant-policy-parity-and-eligibility-ucp-overlay).

### 3.10 Resource Requirement

The resource requirement defines what staff, rooms, or equipment are needed for
a service, and whether the buyer can select a specific resource.

| Field        | Type              | Required | Description                                                                                                                                                                                                                                                                                               |
|--------------|-------------------|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `type`       | string            | **Yes**  | The kind of resource. `staff`: a person providing the service (e.g., stylist, therapist, instructor). `room`: a physical space (e.g., treatment room, studio, court). `equipment`: a piece of equipment (e.g., camera, projector, vehicle). `other`: any resource that does not fit the above categories. |
| `name`       | string            | No       | Human-readable label for this resource type (e.g., "Stylist", "Treatment Room"). Displayed to the buyer when `selectable` is `true`.                                                                                                                                                                      |
| `selectable` | boolean           | No       | Whether the buyer can choose a specific resource during booking. Default: `false`. When `true`, the `options` array **MUST** be populated. When `false`, the business assigns the resource automatically.                                                                                                 |
| `options`    | Array\[Resource\] | No       | `{id, name, description, image_url}` - the available resource instances. **REQUIRED** when `selectable` is `true`. Each option represents a specific resource the buyer can choose (e.g., a specific stylist or a specific room).                                                                         |

### 3.11 Validation Rules

The following constraints define legal combinations of `requires_payment`,
`payment_timing`, and `pricing.model`. Implementations **MUST** validate service
definitions against these rules. JSON Schema files published at the capability
schema URL **SHOULD** enforce these constraints using `if/then/else` or `oneOf`
composition.

#### 3.11.1 Payment and Pricing Constraint Matrix

| `requires_payment` | `payment_timing`   | `pricing.model` | `pricing.amount` | Legal?  | Notes                                                                                               |
|--------------------|--------------------|-----------------|------------------|---------|-----------------------------------------------------------------------------------------------------|
| `false`            | (absent)           | `free`          | (absent)         | **Yes** | Free service. No payment, no price.                                                                 |
| `false`            | (absent)           | `fixed`         | (any)            | **No**  | If payment is not required, the pricing model **MUST** be `free`.                                   |
| `false`            | (absent)           | `hourly`        | (any)            | **No**  | Same as above.                                                                                      |
| `false`            | (absent)           | `per_person`    | (any)            | **No**  | Same as above.                                                                                      |
| `false`            | (absent)           | `variable`      | (any)            | **No**  | Same as above.                                                                                      |
| `true`             | `at_booking`       | `free`          | (any)            | **No**  | Cannot require payment at booking for a free-priced service.                                        |
| `true`             | `at_booking`       | `fixed`         | (required)       | **Yes** | Standard paid service with upfront payment.                                                         |
| `true`             | `at_booking`       | `hourly`        | (required)       | **Yes** | Hourly rate, total computed from duration.                                                          |
| `true`             | `at_booking`       | `per_person`    | (required)       | **Yes** | Per-person rate, total computed from party size.                                                    |
| `true`             | `at_booking`       | `variable`      | (optional)       | **Yes** | Variable pricing; actual price on each slot.                                                        |
| `true`             | `at_service`       | `free`          | (any)            | **No**  | Cannot have pay-at-service with a free pricing model.                                               |
| `true`             | `at_service`       | `fixed`         | (required)       | **Yes** | Price shown but collected in person.                                                                |
| `true`             | `at_service`       | `hourly`        | (required)       | **Yes** | Price shown but collected in person.                                                                |
| `true`             | `at_service`       | `per_person`    | (required)       | **Yes** | Price shown but collected in person.                                                                |
| `true`             | `at_service`       | `variable`      | (optional)       | **Yes** | Variable pricing, collected in person.                                                              |
| `true`             | `deposit_required` | `free`          | (any)            | **No**  | Cannot require a deposit on a free service.                                                         |
| `true`             | `deposit_required` | `fixed`         | (required)       | **Yes** | Deposit collected upfront, remainder at service. `deposit` object **MUST** be present in `pricing`. |
| `true`             | `deposit_required` | `hourly`        | (required)       | **Yes** | Same as above.                                                                                      |
| `true`             | `deposit_required` | `per_person`    | (required)       | **Yes** | Same as above.                                                                                      |
| `true`             | `deposit_required` | `variable`      | (optional)       | **Yes** | Variable pricing with deposit.                                                                      |

#### 3.11.2 Summary Rules

1. When `requires_payment` is `false`, `pricing.model` **MUST** be `free` and
   `payment_timing` **MUST NOT** be present.
2. When `requires_payment` is `true`, `pricing.model` **MUST NOT** be `free`.
3. When `payment_timing` is `deposit_required`, the `pricing.deposit` object *
   *MUST** be present.
4. When `pricing.model` is `free`, `pricing.amount` **MUST NOT** be present.
5. When `pricing.model` is `fixed`, `hourly`, or `per_person`, `pricing.amount`*
   *MUST** be present and greater than zero.
6. Exactly one of `duration.fixed`, `duration.range`, or `duration.undetermined`
   **MUST** be present. They are mutually exclusive.
7. When `duration.undetermined` is `true`, `pricing.model` **MUST NOT** be
   `hourly` (hourly pricing requires a known duration to compute the total).

### 3.12 Operations

#### 3.12.1 List Services - `POST /services/list`

> **JSON Schema:** Response items — [/$defs/Service](schemas/catalog.json)

Returns a filtered, paginated list of services from the business catalog.
Designed for interactive use by platforms and AI agents. The response **MAY**
include an optional `messages[]` array with errors, warnings, or informational
notices (e.g., partial results, filter feedback, service-level warnings).

**Free-text search:** The request **MAY** include an optional `query` field for
free-text search across service names, descriptions, and categories. This
aligns with UCP's `catalog_search` pattern. When `query` is present, the
business **SHOULD** rank results by relevance. When both `query` and `filters`
are provided, the business **MUST** apply filters as hard constraints and use
the query for relevance ranking within the filtered set.

Businesses that support free-text search **SHOULD** advertise this by including
`"search": true` in their `dev.usp-protocol.services.catalog` capability entry.
Businesses that do not support search **MUST** ignore the `query` field and
return results as if it were omitted (they **MUST NOT** return an error).

**Filters:**

| Field         | Type            | Description                                                                                                                                          |
|---------------|-----------------|------------------------------------------------------------------------------------------------------------------------------------------------------|
| `type`        | string          | Service vertical to filter by (e.g., `appointment`, `group`, `reservation`).                                                                        |
| `category_id` | string          | Single category ID to filter by. Shorthand for `categories: ["<value>"]`. If both `category_id` and `categories` are provided, `categories` takes precedence. Matches the primary `categories[]` entry's `id`, and **MAY** match any entry's `id`. |
| `categories`  | Array\[string\] | Category IDs to filter by (OR logic - matches services in any listed category). Aligns with UCP's `catalog_search` filters. Match rule: primary entry `id`, and **MAY** match any entry's `id`. |
| `location_id` | string          | Location ID to filter by (for multi-location businesses).                                                                                            |
| `price`       | object          | Price range filter. Contains optional `min` and `max` fields in minor currency units. Currency is determined by `context.currency` or the business's default currency. |

All specified filters combine with AND logic (e.g., `type` AND `categories`
AND `price` must all match). Within `categories`, values combine with OR logic.

**Context:** The request **MAY** include an optional `context` object with
buyer locale and intent signals that inform relevance, localization, and
personalization. This aligns with UCP's context pattern. Businesses **SHOULD**
use context when available and **MUST** ignore unrecognized context fields
without error.

| Field             | Type            | Description                                                                                                                                                           |
|-------------------|-----------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `address_country` | string          | Buyer's country (ISO 3166-1 alpha-2, e.g., `US`). Hint for market context — higher-resolution data (e.g., `location_id`) supersedes.                                |
| `address_region`  | string          | Region within the country (e.g., `California`). Optional hint for localization.                                                                                       |
| `postal_code`     | string          | Postal code (e.g., `94043`). Optional hint for regional refinement.                                                                                                  |
| `coordinates`     | object          | Buyer's geographic coordinates. Contains `latitude` (number, WGS 84) and `longitude` (number, WGS 84). Enables proximity-based ranking and "near me" queries. Higher-resolution than postal code; `location_id` filter supersedes for multi-location businesses. |
| `language`        | string          | Preferred language (IETF BCP 47, e.g., `en`, `fr-CA`). Businesses **MAY** return content in a different language if the requested language is unavailable.            |
| `currency`        | string          | Preferred currency (ISO 4217, e.g., `USD`, `EUR`). Used as denomination for price filter values. Response prices include explicit currency confirming the resolution. |
| `intent`          | string          | Free-text description of the buyer's intent (e.g., `"looking for a relaxing spa treatment"`). Informs relevance and recommendations.                                 |

The `context` object is available on all catalog request payloads
(`/services/list`, `/services/lookup`). The same context definition applies to
both endpoints. Businesses **MUST** ignore unrecognized context fields without
error; this ensures forward compatibility as new context fields are added.

Request (structured filters only):

```json
{
  "filters": {
    "type": "appointment",
    "category_id": "beauty"
  },
  "pagination": {
    "limit": 20,
    "cursor": null
  }
}
```

Request (free-text search with context and extended filters):

```json
{
  "query": "deep tissue massage",
  "filters": {
    "type": "appointment",
    "categories": ["wellness", "spa"],
    "price": {
      "min": 5000,
      "max": 15000
    }
  },
  "context": {
    "address_country": "US",
    "address_region": "California",
    "coordinates": {
      "latitude": 37.4419,
      "longitude": -122.1430
    },
    "language": "en",
    "currency": "USD",
    "intent": "looking for a relaxing post-workout massage"
  },
  "pagination": {
    "limit": 10,
    "cursor": null
  }
}
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "services": [
    {
      "id": "svc_haircut_001",
      "business_id": "biz_glamour_salon_nyc",
      "name": "Women's Haircut & Style",
      "type": "appointment",
      "duration": {
        "fixed": "PT60M",
        "buffer_after": "PT15M"
      },
      "pricing": {
        "model": "fixed",
        "amount": 7500,
        "currency": "USD"
      },
      "channel": {
        "type": "at_business_location"
      },
      "resources": [
        {
          "type": "staff",
          "name": "Stylist",
          "selectable": true,
          "options": [
            {
              "id": "staff_jane",
              "name": "Jane Smith"
            },
            {
              "id": "staff_alex",
              "name": "Alex Johnson"
            }
          ]
        }
      ],
      "policies": {
        "cancellation": {
          "allowed": true,
          "free_cancellation_until": "PT24H",
          "late_cancellation_fee": 2500
        },
        "rescheduling": {
          "allowed": true,
          "free_reschedule_until": "PT24H",
          "max_reschedules": 2
        },
        "no_show": {
          "fee_percentage": 100,
          "grace_period": "PT15M"
        },
        "booking_window": {
          "min_advance": "PT2H",
          "max_advance": "P60D",
          "slot_interval": "PT30M"
        },
        "confirmation_mode": "auto",
        "requires_payment": true,
        "payment_timing": "at_service"
      },
      "localized": {
        "name": {
          "es": "Corte y Peinado para Mujer"
        }
      }
    }
  ],
  "pagination": {
    "cursor": null,
    "has_more": false
  }
}
```

#### 3.12.2 Feed Subscriptions - `POST /services/feed/subscriptions`

Platforms and aggregators **MAY** register for push-based catalog change
notifications by creating a feed subscription. This formalizes the
producer-consumer relationship between a feed producer (business) and a feed
consumer (platform/aggregator).

Request:

```json
{
  "callback_url": "https://platform.example.com/webhooks/usp/catalog",
  "categories": [
    "beauty",
    "wellness"
  ],
  "events": [
    "service.created",
    "service.updated",
    "service.deleted",
    "service.suspended"
  ]
}
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "subscription": {
    "id": "sub_abc123",
    "callback_url": "https://platform.example.com/webhooks/usp/catalog",
    "categories": [
      "beauty",
      "wellness"
    ],
    "events": [
      "service.created",
      "service.updated",
      "service.deleted",
      "service.suspended"
    ],
    "status": "active",
    "created_at": "2026-03-14T10:00:00Z"
  }
}
```

**Subscription schema:**

| Field          | Type            | Required                | Description                                                                                                  |
|----------------|-----------------|-------------------------|--------------------------------------------------------------------------------------------------------------|
| `id`           | string          | **Yes** (response only) | Unique subscription identifier.                                                                              |
| `callback_url` | string          | **Yes**                 | The webhook URL where catalog change events are delivered. **MUST** be HTTPS.                                |
| `categories`   | Array\[string\] | No                      | Category IDs the subscriber is interested in. If omitted, the subscriber receives events for all categories. |
| `events`       | Array\[string\] | No                      | Event types to subscribe to. If omitted, defaults to all `service.*` events.                                 |
| `status`       | string          | **Yes** (response only) | `active`, `paused`, `canceled`.                                                                              |
| `created_at`   | string          | **Yes** (response only) | RFC 3339 timestamp.                                                                                          |

**Subscription lifecycle operations:**

| Operation           | Method   | Path                                                    | Description                               |
|---------------------|----------|---------------------------------------------------------|-------------------------------------------|
| Create Subscription | `POST`   | `/services/feed/subscriptions`                          | Register for catalog change notifications |
| Get Subscription    | `GET`    | `/services/feed/subscriptions/{subscription_id}`        | Get subscription status                   |
| Pause Subscription  | `POST`   | `/services/feed/subscriptions/{subscription_id}/pause`  | Temporarily stop receiving events         |
| Resume Subscription | `POST`   | `/services/feed/subscriptions/{subscription_id}/resume` | Resume receiving events                   |
| Cancel Subscription | `DELETE` | `/services/feed/subscriptions/{subscription_id}`        | Permanently cancel the subscription       |

Businesses that support feed subscriptions **SHOULD** declare the
`dev.usp-protocol.services.catalog.subscriptions` capability in their profile.

#### 3.12.3 Get Service - `GET /services/{service_id}`

> **JSON Schema:** Response — [/$defs/Service](schemas/catalog.json)

Returns the full service object for a single service. The response **MAY**
include an optional `messages[]` array with service-level notices.

If no service with the requested `service_id` exists or is visible to the
caller, the business **MUST** return `404 Not Found` with the
`service_not_found` Problem Details response
([Section 9.4.1](#941-choosing-the-error-family),
[Section 9.4.3](#943-protocol-errors)). Service identifiers are opaque, so this
applies to any path segment the business does not recognize as one of its
service identifiers, whatever its format. The business **MUST NOT** answer an
unrecognized identifier with `400` or `500`.

Request:

```
GET /services/svc_haircut_001
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "service": {
    "id": "svc_haircut_001",
    "business_id": "biz_glamour_salon_nyc",
    "name": "Women's Haircut & Style",
    "type": "appointment",
    "description": "A full haircut and styling session with one of our experienced stylists. Includes consultation, shampoo, cut, and blow-dry.",
    "duration": {
      "fixed": "PT60M",
      "buffer_after": "PT15M"
    },
    "pricing": {
      "model": "fixed",
      "amount": 7500,
      "currency": "USD"
    },
    "channel": {
      "type": "at_business_location"
    },
    "policies": {
      "cancellation": {
        "allowed": true,
        "free_cancellation_until": "PT24H",
        "late_cancellation_fee": 2500
      },
      "rescheduling": {
        "allowed": true,
        "free_reschedule_until": "PT24H",
        "max_reschedules": 2
      },
      "no_show": {
        "fee_percentage": 100,
        "grace_period": "PT15M"
      },
      "booking_window": {
        "min_advance": "PT2H",
        "max_advance": "P60D",
        "slot_interval": "PT30M"
      },
      "confirmation_mode": "auto",
      "requires_payment": true,
      "payment_timing": "at_service"
    }
  }
}
```

#### 3.12.4 Lookup Services - `POST /services/lookup`

> **JSON Schema:** Response items — [/$defs/Service](schemas/catalog.json)

Returns full service objects for a batch of service IDs in a single request.
Analogous to UCP's `catalog_lookup` capability. Designed for platforms that
need to hydrate multiple service references at once (e.g., after a search,
when rendering a shortlist, or when resolving services from booking history).

The response **MAY** include an optional `messages[]` array. If some IDs
cannot be resolved, the business **SHOULD** return the services it can resolve
and include `messages` entries with `code: "service_unresolved"` and `path`
pointing to the unresolved ID for each missing service. This is a business
outcome ([Section 9.4.2](#942-business-outcome-codes)), distinct from the
`service_not_found` protocol error that `GET /services/{service_id}` returns
for a missing identifier in the request path
([Section 9.4.1](#941-choosing-the-error-family)).

**Batch limits:**

- Businesses **MUST** accept requests with at least 50 IDs.
- Businesses **MAY** accept more; the maximum **SHOULD** be documented in the
  business profile.
- If the request exceeds the business's limit, the business **MUST** return
  `422 Unprocessable Entity` with a `ProblemDetails` response indicating the
  maximum allowed batch size.

**Deduplication:** If the `ids` array contains duplicate values, the business
**MUST** return each unique service at most once. Duplicates are silently
ignored.

**Ordering:** The response `services` array is unordered. Platforms **MUST
NOT** rely on the response order matching the request `ids` order.

**Context:** The request **MAY** include an optional `context` object (same
definition as in [Section 3.12.1](#3121-list-services---post-serviceslist))
for localization of the returned service content (e.g., language, currency).

Request:

```json
POST /services/lookup

{
  "ids": [
    "svc_haircut_001",
    "svc_massage_002",
    "svc_nonexistent_999"
  ],
  "context": {
    "language": "es",
    "currency": "EUR"
  }
}
```

Response (partial success):

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "services": [
    {
      "id": "svc_haircut_001",
      "business_id": "biz_glamour_salon_nyc",
      "name": "Women's Haircut & Style",
      "type": "appointment"
    },
    {
      "id": "svc_massage_002",
      "business_id": "biz_glamour_salon_nyc",
      "name": "Deep Tissue Massage",
      "type": "appointment"
    }
  ],
  "messages": [
    {
      "type": "warning",
      "code": "service_unresolved",
      "content": "Service ID 'svc_nonexistent_999' was not found.",
      "path": "$.ids[2]"
    }
  ]
}
```

### 3.13 Catalog Conformance Requirements

A conforming implementation of the `dev.usp-protocol.services.catalog` capability
**MUST** satisfy the following requirements:

1. **MUST** implement `POST /services/list` returning a paginated list of
   services with the `usp` envelope, `services` array, and `pagination` object.
2. **MUST** implement `GET /services/{service_id}` returning a single service
   with the `usp` envelope.
3. **MUST** implement `POST /services/lookup` accepting at least 50 IDs and
   returning matching services with partial-success semantics.
4. **SHOULD** implement `GET /services/feed` for incremental catalog
   synchronization. A deployment that does not implement it **MUST** answer
   `GET /services/feed` with `501 Not Implemented` and an `about:blank`
   Problem Details body ([Section 9.1](#91-rest-binding),
   [Section 9.4.3](#943-protocol-errors)), whose `detail` **SHOULD** direct
   the caller to `POST /services/list`. It **MUST NOT** return `500` for this
   request and **MUST NOT** route it to `GET /services/{service_id}`. Over MCP,
   the deployment answers `usp_services_feed` as an unknown tool
   ([Section 9.2.1](#921-method-mapping)).
5. **MUST** include all required fields on each `Service` object: `id`,
   `business_id`, `name`, `type`, `duration`, `pricing`, `channel`, `policies`.
6. **MUST** conform to the validation rules in [Section 3.11](#311-validation-rules)
   for `requires_payment`, `payment_timing`, and `pricing.model` combinations.
7. **MUST** return valid `messages[]` entries (with `type` and `content`) when
   including messages on catalog responses.
8. **MUST** ignore unrecognized `query`, `context`, and `filters` fields on
   `POST /services/list` without returning an error, to ensure forward
   compatibility.
9. **SHOULD** populate `provider`, `rating`, `availability_hint`, and
   `price_range` when the data is available, to support rich platform
   rendering and agent-assisted discovery.
10. **MUST** use opaque cursors for pagination across all catalog endpoints.
    Platforms **MUST NOT** construct or parse cursor values.
11. **MUST** match the literal catalog paths `/services/list`,
    `/services/lookup`, and `/services/feed` before `/services/{service_id}`.
    A request to one of those paths with a method the binding does not define
    for it (for example `GET /services/list`) **MUST** return
    `405 Method Not Allowed` with an `Allow` header and an `about:blank`
    Problem Details body ([Section 9.1](#91-rest-binding)), not a
    `GET /services/{service_id}` result for that segment.

---

## 4. Availability

**Capability:** `dev.usp-protocol.services.availability`

> **JSON Schema:** [/$defs/TimeSlot](schemas/availability.json) · [/$defs/Hold](schemas/availability.json)

The availability capability lets platforms **query when services are available**
and, optionally, **hold slots** to prevent double-booking during the booking
flow.

**Feature flags:**

| Flag    | Type    | Default | Description                                                                                                                                                                                                                                                                                 |
|---------|---------|---------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `holds` | boolean | `false` | When `true`, the business supports the Hold Slot (`POST /availability/holds`) and Release Slot (`DELETE /availability/holds/{hold_id}`) operations described in [Section 4.2](#42-hold). Platforms **MUST NOT** call hold/release endpoints unless the business advertises `"holds": true`. |

Businesses declare feature flags inside the capability entry in their profile:

```json
"dev.usp-protocol.services.availability": [
{
"version": "2026-08-20",
"holds": true
}
]
```

When `holds` is `false` or absent, the booking flow proceeds directly from slot
query to booking creation without an intermediate hold step.

### 4.1 Time Slot

> **JSON Schema:** [/$defs/TimeSlot](schemas/availability.json)

A time slot represents a specific, bookable combination of a time window and
assigned resources, computed dynamically by the business from schedules,
resource calendars, and existing bookings.

> **One slot per resource combination:** If the same time window is available
> with multiple resource options (e.g., three stylists are all free at 3 pm),
> the business **MUST** return a separate slot for each option. Each slot's
> `resources` array carries exactly the resources assigned to that slot.
> Picking a slot is therefore equivalent to picking both the time and the
> resource — no second selection step is needed at booking time.

> **Non-transactional:** Availability responses are **not** transactional
> commitments. A slot returned as `available` reflects the business's state at
> query time; by the time `create_booking` is called the slot may have been
> taken by another platform or buyer. Platforms **MUST NOT** assume that an
> `available` slot will remain bookable. The optional hold mechanism
> ([Section 4.2](#42-hold)) provides a short-lived, best-effort reservation to
> reduce — but not eliminate — this race window. Businesses **MUST** validate
> slot availability at booking creation time regardless of whether a hold was
> placed.

> **Time arithmetic:** `start` and `end` are instants, and every slot timestamp
> **MUST** carry an offset. Duration, overlap, and reminder offsets **MUST** be
> computed by subtracting instants, never by subtracting local clock labels
> ([Section 1.1](#11-conventions)). Businesses **MUST NOT**
> emit a slot whose local start time does not exist because of a
> daylight-saving transition. See test vector
> [`103-dst-spanning-slot`](tests/vectors/flow/103-dst-spanning-slot.json),
> which works two slots straddling a DST change where the wall-clock reading is
> wrong in opposite directions: 30 minutes for a 90-minute service, and 2 hours
> for a 60-minute one.

| Field        | Type            | Required | Description                                                                                                                                                                                                                                    |
|--------------|-----------------|----------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `id`         | string          | **Yes**  | Unique slot identifier, opaque to the platform. The business generates this and it is used to reference the slot in hold and booking operations.                                                                                               |
| `service_id` | string          | **Yes**  | The service this slot belongs to.                                                                                                                                                                                                              |
| `start`      | string          | **Yes**  | RFC 3339 start time of the slot.                                                                                                                                                                                                               |
| `end`        | string          | **Yes**  | RFC 3339 end time of the slot.                                                                                                                                                                                                                 |
| `duration`   | string          | **Yes**  | ISO 8601 duration of the slot (e.g., `PT60M`).                                                                                                                                                                                                 |
| `state`      | string          | **Yes**  | The availability state of the slot. See state values below.                                                                                                                                                                                    |
| `capacity`   | object          | No       | `{total, remaining, held}` - present for `group` and `reservation` types. `total`: maximum number of spots. `remaining`: spots still available. `held`: spots currently in active holds.                                                       |
| `resources`  | Array\[object\] | No       | `{id, type, name}` - the specific resources assigned to this slot (e.g., the staff member or room committed to this booking). Each slot carries at most one resource of each type. When the same time window is available with multiple resource options, the business returns a separate slot per option. |
| `location`   | object          | No       | `{id, name}` - the specific location for this slot, when a service is offered at multiple locations.                                                                                                                                           |
| `pricing`    | object          | No       | `{amount, currency, label}` - slot-specific pricing that overrides the service-level pricing. Used for peak/off-peak pricing, demand-based pricing, or promotional rates. `label` is an optional human-readable note (e.g., "Peak hour rate"). |

**Slot state values:**

| State       | Description                                                                                                                                                                                                                                                                                                                                |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `available` | The slot has capacity for new bookings. For `appointment` types, this means the slot is open. For `group`/`reservation` types, this means `capacity.remaining > 0` with sufficient spots for a typical booking.                                                                                                                            |
| `limited`   | The slot has low remaining capacity. Businesses **SHOULD** return `limited` when remaining capacity drops below 20% of total capacity or when fewer than 3 spots remain (whichever threshold the business defines). This signals to agents and platforms that the slot may fill soon.                                                      |
| `waitlist`  | The slot is fully booked but the service has waitlist enabled (`capacity.waitlist: true`). The platform **MAY** allow the buyer to join the waitlist via the waitlist extension ([Section 11.1](#111-waitlist-extension)). Businesses **MUST NOT** return `waitlist` state unless the `dev.usp-protocol.services.waitlist` capability is supported. |

### 4.2 Hold

> **JSON Schema:** [/$defs/Hold](schemas/availability.json)

> **Feature flag:** This section applies only when the business advertises
`"holds": true` in its `dev.usp-protocol.services.availability` capability entry.
> See [Section 4](#4-availability) for the feature flag definition.

A hold is a temporary reservation of a time slot that prevents double-booking
during the booking flow. Holds have a short TTL and are automatically released
when they expire, are explicitly released, or are converted to a booking.

| Field        | Type    | Required | Description                                                                                                                                                                                                                       |
|--------------|---------|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `id`         | string  | **Yes**  | Unique hold identifier.                                                                                                                                                                                                           |
| `slot_id`    | string  | **Yes**  | The held slot.                                                                                                                                                                                                                    |
| `service_id` | string  | **Yes**  | The service.                                                                                                                                                                                                                      |
| `spots`      | integer | No       | Number of spots held. Default: 1. For `group` and `reservation` types, this is the number of capacity units reserved.                                                                                                             |
| `expires_at` | string  | **Yes**  | RFC 3339 expiration time. After this time, the hold is automatically released. Businesses **SHOULD** set hold TTL between 5 and 10 minutes.                                                                                       |
| `status`     | string  | **Yes**  | `active`: hold is in effect and the slot is reserved. `expired`: hold TTL has elapsed; the slot is released. `released`: hold was explicitly released by the platform. `converted`: hold was successfully converted to a booking. |

#### Concurrent Holds

The business **MUST** enforce hold concurrency rules that match the service's
capacity model:

- **`appointment` type:** A slot represents a single bookable unit (one
  resource at one time). The business **MUST NOT** accept more than one active
  hold per slot. A second hold request on the same slot **MUST** be rejected
  with `slot_unavailable`.
- **`group` and `reservation` types:** Multiple concurrent holds are permitted
  up to the slot's remaining capacity. A hold requesting `spots` that would
  exceed `capacity.remaining` **MUST** be rejected with `slot_unavailable`.
  Businesses **MUST** decrement `capacity.remaining` immediately when a hold is
  created and restore it on expiry, release, or failure.
- **`rental` type:** Holds on the same resource that overlap in time **MUST**
  be rejected with `slot_unavailable`, treating the resource as equivalent to an
  appointment-type slot for concurrency purposes.

**Preflight eligibility before capacity.** When the booking questions extension
is negotiated, a platform **MUST** resolve every applicable required
`preflight` set through the eligibility check
([Section 11.4.4](#1144-preflight-eligibility-check)) before presenting
buyer-selectable slots, selecting a slot, or creating a hold. The check itself
reserves no capacity, so an `ineligible` or `requires_input` decision leaves no
hold behind.

> **Test vector:** [`102-concurrent-holds-one-slot`](tests/vectors/flow/102-concurrent-holds-one-slot.json)
> races two platforms for the last capacity unit of a `group` slot. It exists
> because the decrement point is what makes the race decidable: capacity is
> consumed when the **hold** is created, not when the booking is. An
> implementation that decrements only on booking accepts both holds and oversells
> the slot.

#### 4.2.1 Hold Conversion

A hold exists to make the gap between slot selection and booking safe. That is
only true if converting it cannot lose the reservation, so conversion is
specified here rather than left to each implementation.

**Capacity accounting: `party_size` and `spots`.** `Hold.spots` and the booking
request's `party_size` ([Section 5.3.1](#531-create-booking---post-bookings))
count the same capacity units, from opposite ends of the flow: `spots` is what
was reserved, `party_size` is what is being booked.

- When a booking request carries `hold_id`, `party_size` (defaulting to 1)
  **MUST NOT** exceed the hold's `spots` (also defaulting to 1). A request that
  exceeds it **MUST** be rejected with `capacity_exceeded`
  ([Section 9.4.2](#942-business-outcome-codes)), because the surplus was never
  reserved and another buyer may hold it.
- A `party_size` **lower** than `spots` is permitted; the business **MUST**
  return the unused spots to `capacity.remaining` when the hold converts.
- When no `hold_id` is present, `party_size` is checked directly against
  `capacity.remaining` at booking time.

**Conversion is atomic.** Converting a hold to a booking **MUST** be atomic with
respect to concurrent holds and bookings on the same slot: either the booking is
created and the hold moves to `converted`, or neither happens. A business
**MUST NOT** leave a hold in `converted` without a corresponding booking, and
**MUST NOT** create a booking from a hold while leaving that hold `active` where
it could be converted again.

**Failure matrix.** When conversion cannot proceed, the business **MUST** return
the code matching the cause, and **MUST NOT** create a booking:

| Hold state at conversion | Slot still bookable? | Code | Hold outcome |
|---|---|---|---|
| `active` | Yes | (success) | `converted` |
| `expired` | Yes | `hold_expired` | stays `expired` |
| `expired` | No | `slot_unavailable` | stays `expired` |
| `released` | Yes | `hold_expired` | stays `released` |
| `released` | No | `slot_unavailable` | stays `released` |
| `converted`, same parameters | n/a | (success, idempotent replay) | stays `converted` |
| `converted`, different parameters | n/a | `idempotency_conflict` | stays `converted` |
| `active`, but `party_size` exceeds `spots` | n/a | `capacity_exceeded` | stays `active` |

Two consequences are deliberate. A `converted` hold replayed with the same
parameters as the request that converted it returns the **existing** booking
rather than an error, and one replayed with different parameters gets
`idempotency_conflict`, which is what makes `hold_id` usable as the idempotency
key described in [Section 5.3.1](#531-create-booking---post-bookings). And a `capacity_exceeded`
rejection leaves the hold `active`, so the platform can retry with a
`party_size` that fits instead of losing the reservation.

**Unknown hold.** A `hold_id` the business does not recognize **MUST** be
rejected with `validation_error`, not `hold_expired`; the platform needs to
distinguish a bad identifier from a lapsed reservation.

### 4.3 Operations

#### 4.3.1 Query Availability - `POST /availability/query`

> **JSON Schema:** Response slots — [/$defs/TimeSlot](schemas/availability.json)

Returns available time slots for a service within a date range. Use
the [Availability Hint](#36-availability-hint) on the service entity to narrow
the date range before querying.

| Field         | Type    | Required | Description                                                                                                                          |
|---------------|---------|----------|--------------------------------------------------------------------------------------------------------------------------------------|
| `service_id`  | string  | **Yes**  | The service to query.                                                                                                                |
| `start_date`  | string  | **Yes**  | Start of range: an RFC 3339 full-date (`2026-03-15`) or date-time with offset (`2026-03-15T13:00:00Z`). A date means 00:00 on that day in the applied date-bounds timezone. See [Query Timezones](#query-timezones). |
| `end_date`    | string  | **Yes**  | End of range, in the same forms as `start_date`. A date includes that whole day in the applied date-bounds timezone. See [Query Timezones](#query-timezones). |
| `date_bounds_timezone` | string | No | IANA timezone whose calendar the business uses to turn date-only `start_date` and `end_date` into instants. Send it to ask for days as someone other than the business counts them (typically the buyer). Omit it to get the business's own days, including when the platform does not know the business timezone. Defaults to the business timezone. Has no effect on date-time bounds. See [Query Timezones](#query-timezones). |
| `resource_id` | string  | No       | Preferred resource (e.g., specific staff member). If provided, only slots where this resource is available are returned.             |
| `party_size`  | integer | No       | Number of participants. Default: 1. For `group` and `reservation` types, only slots with sufficient remaining capacity are returned. |
| `location_id` | string  | No       | Location filter. When provided, only slots at the specified location are returned. Applies to multi-location businesses (see [Section 2.6](#26-multi-location-businesses)). |
| `locale`      | string  | No       | BCP 47 language tag (e.g., `"en-US"`). When provided, the business **SHOULD** return human-readable content (resource names, slot labels, `opening_hours` day names) in the requested locale. |
| `cursor`      | string  | No       | Opaque pagination cursor returned by a previous response. See [Section 9.1.2](#912-pagination). |
| `booking_question_assessment_token` | string | No | Booking questions extension. Assessment token from an eligible preflight check ([Section 11.4.4](#1144-preflight-eligibility-check)). When the service has an applicable `purpose: configuration` set, the business returns each `TimeSlot.duration` already adjusted for the configuration the token records. |

> **Preflight eligibility:** Availability queries remain public. When the
> booking questions extension is negotiated and the service has an applicable
> required `preflight` set, a conforming platform **MUST NOT** present
> buyer-selectable slots until the business has returned an `eligible`
> decision for that buyer ([Section 11.4.4](#1144-preflight-eligibility-check)).
> A business **MAY** continue to expose raw availability to unassessed callers.

> **Date Range Guidance:** Platforms **SHOULD** query at most 7 calendar days
> per request, consistent with the slot-query tier's intended use (see
> [Section 4.4](#44-caching-strategy)). Businesses **MAY** reject queries
> spanning more than their configured maximum by returning HTTP 422 with error
> code `range_too_wide`. Platforms that need broader coverage should use the
> [Availability Hint](#36-availability-hint) to identify productive date ranges
> before issuing multiple bounded queries.

> **Single-Service Design:** Each query targets exactly one service. For
> multi-service scenarios (e.g., booking a haircut followed by a color
> treatment), platforms **SHOULD** issue separate queries per service and
> correlate results client-side. A future multi-service availability extension
> is under consideration.

##### Query Timezones

An availability query involves up to three zones, and a slot offset such as
`-04:00` names none of them: an offset identifies an instant, not a clock, and
it cannot be used to find the next local day across a daylight-saving
transition. A platform may also reach this operation without having read the
USP profile (for example, after UCP discovery), so it cannot rely on
`business.timezone` from [Section 8.2.1](#821-business-profile-fields). The
query therefore uses three fields, each named for its one meaning:

| Field | Where | Required | What it represents | What to use it for |
|---|---|---|---|---|
| `date_bounds_timezone` | Request | No | The zone whose calendar the platform wants date-only bounds read in. | Ask for "March 15" as the buyer counts it, rather than as the business does. Omit it to get the business's own days. |
| `applied_date_bounds_timezone` | Response | **Yes** | The zone the business actually applied to date-only bounds: the request `date_bounds_timezone` when sent, otherwise `business_timezone`. | Confirm how the range was read, and request the adjacent window in the same zone. |
| `business_timezone` | Response | **Yes** | The business's own zone, whatever the request carried. Equal to `business.timezone` on the USP profile. | Show slot times on the business's clock, compare that clock with the buyer's, and read `opening_hours`. |

All three are IANA Time Zone Database identifiers
([Section 1.1](#11-conventions)).

**Resolving the range.**

- A date-only `start_date` resolves to 00:00 on that day in the applied
  date-bounds timezone. A date-only `end_date` includes that whole day: the
  range ends at 00:00 on the following day in that timezone. Days are resolved
  on the local calendar, so a day containing a daylight-saving transition is 23
  or 25 hours long.
- A date-time bound carries an offset and is already an instant.
  `date_bounds_timezone` **MUST NOT** change its meaning. When both bounds are
  date-times, `date_bounds_timezone` has no effect on the range;
  `applied_date_bounds_timezone` still reports the zone the business would have
  applied to a date-only bound.
- `date_bounds_timezone` is optional. A platform that does not know the
  business timezone **SHOULD** omit it and send date-only bounds, so the
  business reads the requested days in its own zone.

**What the business returns.**

- The response **MUST** carry `applied_date_bounds_timezone`: the request
  `date_bounds_timezone` when the request carried one, otherwise the business
  timezone.
- The response **MUST** carry `business_timezone`: the business's own zone,
  equal to `business.timezone` in its USP profile
  ([Section 8.2.1](#821-business-profile-fields)). It does not change with
  `date_bounds_timezone`. When the request omits `date_bounds_timezone`, the two
  response fields are equal.
- Slot `start` and `end` remain RFC 3339 instants that carry an offset
  ([Section 4.1](#41-time-slot)). Neither response field replaces or corrects
  that offset, and platforms **MUST NOT** infer a timezone from it.
- `opening_hours` are local times in `business_timezone`, whatever the request
  `date_bounds_timezone`.

**What the platform does with them.**

- To show a slot, convert its `start` and `end` instants into the zone being
  shown: `business_timezone` for the business's clock, the buyer's own zone for
  the buyer's clock. Platforms **SHOULD** use `business_timezone`, not
  `applied_date_bounds_timezone`, to name the business's clock and to compare it
  with the buyer's.
- To fetch the next window, send the next date-only range with the same
  `date_bounds_timezone` (or none). Do not add 24 hours to a slot offset.
- A platform that receives a response without a valid `business_timezone`
  **SHOULD** show slot times using each slot's own offset, **SHOULD** tell the
  user that the business did not name its timezone, and **SHOULD NOT** abandon
  the query on that basis alone.

**Worked example.** A business in `America/New_York` offers virtual
consultations. A buyer in `Europe/London` wants slots on 15 March 2026. On that
date New York is on `-04:00` (daylight time started on 8 March) and London on
`+00:00` (summer time starts on 29 March), four hours apart.

| | Query A: request omits `date_bounds_timezone` | Query B: request sends `"date_bounds_timezone": "Europe/London"` |
|---|---|---|
| Request bounds | `start_date` and `end_date` both `2026-03-15` | `start_date` and `end_date` both `2026-03-15` |
| Resolved range | `2026-03-15T00:00:00-04:00` to `2026-03-16T00:00:00-04:00` | `2026-03-15T00:00:00Z` to `2026-03-16T00:00:00Z`, which is `2026-03-14T20:00:00-04:00` to `2026-03-15T20:00:00-04:00` |
| Response `applied_date_bounds_timezone` | `America/New_York` | `Europe/London` |
| Response `business_timezone` | `America/New_York` | `America/New_York` |
| Slot `2026-03-14T21:00:00-04:00` (01:00 on the 15th in London) | Not returned: the 14th in New York | Returned: the 15th in London |
| Slot `2026-03-15T09:00:00-04:00` | Returned. Shown as 09:00 New York, 13:00 London | Returned. Shown the same way |
| Slot `2026-03-15T21:00:00-04:00` (01:00 on the 16th in London) | Returned: the 15th in New York | Not returned: the 16th in London |
| Next day | `start_date` and `end_date` `2026-03-16`, no `date_bounds_timezone` | `start_date` and `end_date` `2026-03-16`, `"date_bounds_timezone": "Europe/London"` |

In both queries the platform names the business's clock from
`business_timezone`. In query B, `applied_date_bounds_timezone` only confirms
that the buyer's calendar was used. A platform that had relied on it to name the
business's clock would have shown London as the business's zone.

Request:

```json
{
  "service_id": "svc_haircut_001",
  "start_date": "2026-03-15",
  "end_date": "2026-03-21",
  "date_bounds_timezone": "America/New_York",
  "resource_id": "staff_jane",
  "location_id": "loc_main",
  "locale": "en-US"
}
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "service_id": "svc_haircut_001",
  "applied_date_bounds_timezone": "America/New_York",
  "business_timezone": "America/New_York",
  "slots": [
    {
      "id": "slot_20260315_0900",
      "service_id": "svc_haircut_001",
      "start": "2026-03-15T09:00:00-04:00",
      "end": "2026-03-15T10:00:00-04:00",
      "duration": "PT60M",
      "state": "available",
      "resources": [
        {
          "id": "staff_jane",
          "type": "staff",
          "name": "Jane Smith"
        }
      ],
      "location": {
        "id": "loc_main",
        "name": "Downtown Studio"
      }
    },
    {
      "id": "slot_20260315_1030",
      "service_id": "svc_haircut_001",
      "start": "2026-03-15T10:30:00-04:00",
      "end": "2026-03-15T11:30:00-04:00",
      "duration": "PT60M",
      "state": "available",
      "resources": [
        {
          "id": "staff_jane",
          "type": "staff",
          "name": "Jane Smith"
        }
      ],
      "location": {
        "id": "loc_main",
        "name": "Downtown Studio"
      }
    }
  ],
  "opening_hours": [
    {
      "day_of_week": [
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday"
      ],
      "opens": "09:00",
      "closes": "18:00"
    },
    {
      "day_of_week": [
        "saturday"
      ],
      "opens": "10:00",
      "closes": "16:00"
    }
  ],
  "pagination": {
    "cursor": null,
    "has_more": false
  }
}
```

**Response fields:**

| Field                          | Type            | Required | Description                                                                                                                                                                                           |
|--------------------------------|-----------------|----------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `service_id`                   | string          | **Yes**  | Echoes the queried service identifier.                                                                                                                                                                |
| `applied_date_bounds_timezone` | string          | **Yes**  | IANA timezone the business applied to date-only bounds: the request `date_bounds_timezone` when sent, otherwise `business_timezone`. Use it to confirm how date-only bounds were read and to request the adjacent window in the same zone. Do not use it to name the business's clock. See [Query Timezones](#query-timezones). |
| `business_timezone`            | string          | **Yes**  | The business's own IANA timezone, equal to `business.timezone` on its USP profile ([Section 8.2.1](#821-business-profile-fields)), whatever the request carried. Use it to show slot times on the business's clock, to compare that clock with the buyer's, and to read `opening_hours`. See [Query Timezones](#query-timezones). |
| `slots`                        | array           | **Yes**  | List of available time slots. See [Section 4.1](#41-time-slot) for the slot schema. Empty array when no slots match the query.                                                                        |
| `opening_hours`                | array           | No       | Regular business hours for the queried period. See table below. Special closures are reflected by the absence of slots, not by this field.                                                            |
| `messages`                     | array           | No       | Optional informational or warning messages about the result set (e.g., reduced availability due to staff absence, holiday hours in effect). See `messages[]` schema in [Section 9.1](#91-rest-binding). |
| `pagination`                   | object          | No       | Pagination state. See [Section 9.1.2](#912-pagination). `cursor`: opaque string for the next page (null when no more pages). `has_more`: boolean.                                                     |

**`opening_hours[]` fields:**

| Field         | Type            | Required | Description                                                                                                                                     |
|---------------|-----------------|----------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| `day_of_week` | array\[string\] | **Yes**  | Days this entry applies to. Values are lowercase English day names: `"monday"`, `"tuesday"`, `"wednesday"`, `"thursday"`, `"friday"`, `"saturday"`, `"sunday"`. |
| `opens`       | string          | **Yes**  | Opening time in `HH:MM` 24-hour format, local time in `business_timezone`.                                                                      |
| `closes`      | string          | **Yes**  | Closing time in `HH:MM` 24-hour format, local time in `business_timezone`. A value of `"00:00"` or `"24:00"` indicates midnight (end of day).   |

Slots are returned in ascending `start` order. For pagination behavior see [Section 9.1.2](#912-pagination).

#### 4.3.2 Hold Slot - `POST /availability/holds`

> **JSON Schema:** Response — [/$defs/Hold](schemas/availability.json)

> **Requires:** `"holds": true` on the `dev.usp-protocol.services.availability`
> capability. Platforms **MUST NOT** call this endpoint unless the business
> profile advertises hold support.

Creates a temporary hold on a time slot to prevent double-booking while the
buyer completes the booking flow.

When the booking questions extension is negotiated and the service has an
applicable required preflight set, the request **MUST** carry
`booking_question_assessment_token` from an `eligible` decision. The business
**MUST** revalidate the token's scope, expiry, and set revisions before
reserving capacity, and **MUST** reject a missing token with
`booking_eligibility_required` and an expired or stale one with
`booking_eligibility_expired`, creating no hold
([Section 11.4.4](#1144-preflight-eligibility-check)).

Request:

```json
{
  "slot_id": "slot_20260315_0900",
  "service_id": "svc_haircut_001",
  "spots": 1
}
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "hold": {
    "id": "hold_abc123",
    "slot_id": "slot_20260315_0900",
    "service_id": "svc_haircut_001",
    "spots": 1,
    "expires_at": "2026-03-15T08:10:00-04:00",
    "status": "active"
  }
}
```

If the slot is no longer available, the business **MUST** return HTTP 200 with a
`messages` array indicating the error:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {}
  },
  "messages": [
    {
      "type": "error",
      "code": "slot_unavailable",
      "content": "The requested slot is no longer available.",
      "severity": "recoverable"
    }
  ]
}
```

#### 4.3.3 Release Slot - `DELETE /availability/holds/{hold_id}`

> **Requires:** `"holds": true` on the `dev.usp-protocol.services.availability`
> capability.

Explicitly releases a hold before it expires. This frees the slot for other
buyers.

Request:

```
DELETE /availability/holds/hold_abc123
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "hold": {
    "id": "hold_abc123",
    "slot_id": "slot_20260315_0900",
    "service_id": "svc_haircut_001",
    "spots": 1,
    "expires_at": "2026-03-15T08:10:00-04:00",
    "status": "released"
  }
}
```

### 4.4 Caching Strategy

Availability data has an inverse relationship between freshness and usefulness:
near-term slots are the most actionable but change the fastest, while far-out
availability is stable but less immediately useful. Platforms **SHOULD** use a
tiered caching strategy:

| Tier                    | Source              | Date Range          | Recommended TTL                 | Use Case                                                                                               |
|-------------------------|---------------------|---------------------|---------------------------------|--------------------------------------------------------------------------------------------------------|
| **Hint**                | `availability_hint` (including `slot_bitmaps` when published) | General / near-term | Cached with the catalog; honor producer `valid_until` or a documented validity policy | Agent pre-filtering: "which date range should I even query?" See [Section 3.6](#36-availability-hint). |
| **Select**              | `slot` query        | 1-2 specific days   | 30-60 seconds                   | Time picker: "what times are available on Tuesday?"                                                    |
| **Commit** *(optional)* | Hold                | Single slot         | Real-time (no cache)            | Slot hold before booking. Only available when business advertises `"holds": true`.                     |

This creates a natural funnel that balances user experience with data freshness.
When holds are not supported, the flow skips directly from slot selection to
booking creation:

```mermaid
graph TD
    H["1. Availability Hint (catalog-cached, 1-6hr)"] -- "Agent narrows date range" --> S
    S["2. Slot Query (slot-level, short cache)"] --> D["Agent picks a slot"]
    D --> E{"3. Holds supported?"}
    E -- "Yes" --> F["Hold Slot (real-time)"]
    F --> G["4. Create Booking"]
    E -- "No" --> G
```

---

## 5. Booking Lifecycle

**Capability:** `dev.usp-protocol.services.bookings`

The bookings capability defines the **lifecycle of a service booking** from
creation through completion. For paid services, the bookings capability also
defines the `actions` array (including payment actions with `payment_context`)
and the `confirm-payment` operation for payment confirmation.

> **Single-service design:** USP bookings are single-service by design. Each `POST /bookings` creates exactly one booking for one service at one time slot. This reflects the reality of scheduling flows — buyers typically book one service at a time, and each service occupies a discrete resource (staff, room, equipment) for a specific time window. Multi-service coordination (e.g., a haircut followed by a color treatment, or a gym class plus a personal training session) is handled by the platform issuing separate bookings. A future multi-service booking extension is under consideration.

### 5.1 Booking Status Lifecycle

```
  pending ──────► confirmed ──────► in_progress ──────► completed
    │                │                    │
    │                │                    └──────────► no_show
    │                │
    ▼                ▼
  requires_action   canceled
    │
    ▼ (payment confirmed)
  confirmed
```

| Status            | Description                                                                                                                                                                                                                                                                                                                                                                                                                            |
|-------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `pending`         | Booking has been created and is awaiting confirmation. For `auto` confirmation mode, this state is transient - the booking moves to `confirmed` immediately (or to `requires_action` if payment is needed). For `manual` mode, the booking remains in `pending` until the business explicitly confirms it.                                                                                                                             |
| `requires_action` | One or more actions in the `actions` array have `status: pending`. Inspect `actions[]` for required tasks (e.g., payment, waiver signing). Each action has a `type` and a `status`, plus an `expires_at` when the action has a deadline. A handoff action also carries a `continue_url`; a negotiated extension action carries an `id` and `config` instead, with `continue_url` an optional fallback ([Section 5.2](#52-booking-schema)). The booking **MUST** have this status if and only if `actions[]` contains at least one pending action. When the last pending action completes, the business **MUST** transition the booking out of `requires_action`. |
| `confirmed`       | The booking is confirmed and the service will proceed at the scheduled time. This is reached after auto-confirmation, manual business approval, or successful payment completion (via `confirm-payment` or webhook).                                                                                                                                                                                                                   |
| `in_progress`     | The service is currently being delivered. Transitioned by the business when the appointment/session begins.                                                                                                                                                                                                                                                                                                                            |
| `completed`       | The service has been delivered. Terminal state.                                                                                                                                                                                                                                                                                                                                                                                        |
| `no_show`         | The client did not attend within the grace period defined in the no-show policy. Terminal state. Business **MAY** charge the no-show fee.                                                                                                                                                                                                                                                                                              |
| `canceled`        | The booking has been canceled. Can be reached from `pending`, `requires_action`, or `confirmed`. Terminal state. Cancellation fees may apply per the service's cancellation policy.                                                                                                                                                                                                                                                    |

#### 5.1.1 Permitted Transitions by Operation

The diagram above shows which statuses can follow which. It does not say which
**operation** is legal from a given status, and that is what a caller needs in
order to know whether a call will be accepted. This table is normative.

Rows are the booking's current status; columns are the operation. `Yes` means
the business **MUST** accept the call when all other preconditions hold. `No`
means the business **MUST** reject it with `invalid_transition`
([Section 9.4.2](#942-business-outcome-codes)).

| Current status    | `confirm` | `cancel` | `reschedule` | `confirm-payment` | `update` |
|-------------------|-----------|----------|--------------|-------------------|----------|
| `pending`         | Yes (manual) | Yes   | SHOULD       | No                | Yes      |
| `requires_action` | No        | Yes      | MAY          | Yes               | Yes      |
| `confirmed`       | Yes (idempotent) | Yes | Yes        | No                | Yes      |
| `in_progress`     | No        | No       | No           | No                | Yes      |
| `completed`       | No        | No       | No           | No                | No       |
| `no_show`         | No        | No       | No           | No                | No       |
| `canceled`        | No        | No       | No           | No                | No       |

Notes on the non-`Yes`/`No` cells, which are the cases implementations diverge
on today:

- **`reschedule` from `pending`** is `SHOULD`: businesses are encouraged to
  allow it, and a business that does not **MUST** reject with
  `invalid_transition` rather than silently succeeding.
- **`reschedule` from `requires_action`** is `MAY`, at the business's
  discretion, because an outstanding payment action may be priced against the
  original slot. A business that allows it **MUST** apply the price-change rules
  in [Section 5.3.6](#536-reschedule-booking---post-bookingsbooking_idreschedule).
- **`confirm` from `pending`** is `Yes` only when `confirmation_mode` is
  `manual`. For an `auto`-mode booking the operation does not apply: a business
  **MUST** return the current booking unchanged when it is already `confirmed`
  (idempotent), and **MUST** reject with `invalid_transition` otherwise. Flow
  vector `105-confirmation-mode-guard` pins the auto-mode rejection.
- **`confirm` from `confirmed`** is idempotent: it **MUST** return the current
  booking rather than an error, so a retried confirmation is safe.
- **`update` on terminal statuses** is `No` because the booking is a historical
  record at that point. Businesses **MUST NOT** accept contact or address edits
  on `completed`, `no_show`, or `canceled` bookings. When the booking questions
  extension is negotiated, this call-level `invalid_transition` governs: the
  business **MUST NOT** also return `booking_question_update_not_allowed`, which
  applies only where the Update Booking call is itself accepted
  ([Section 11.4.5](#1145-request-submission)).

**Status changes the business drives.** Transitions to `in_progress`,
`completed`, and `no_show` are business-initiated and have no platform-facing
operation. They are reported through `GET /bookings/{booking_id}` and the
`booking.updated` webhook ([Section 5.4.1](#541-booking-webhooks)).

**Terminal statuses.** `completed`, `no_show`, and `canceled` are terminal: no
operation moves a booking out of them. Rebooking after a cancellation is a new
booking with a new `id`.

**Why this is a business outcome, not a protocol error.** A request to cancel an
already-canceled booking is well-formed and authorized; the business understood
it and is reporting an application-level result. By the family test in
[Section 9.4.1](#941-choosing-the-error-family), that is a business outcome, so
`invalid_transition` is returned with HTTP `200 OK` in `messages[]`, not as a
`4xx` Problem Details response.

### 5.2 Booking Schema

> **JSON Schema:** [/$defs/Booking](schemas/booking.json)

The booking object represents a scheduled service instance for a specific buyer
at a specific time.

> **Deployment Mode Note:** In **UCP-Native Mode**
> ([Section 7](#7-ucp-native-mode)), the `payment` field is not present on the
> booking object (payment state is managed by the UCP checkout object). The
> `actions` array, if present, will not contain `payment`-type actions.
> Non-payment actions (e.g., waivers, intake forms) may still appear and follow
> the same status-actions invariant. Mandatory acceptances that cannot be
> collected in-band **SHOULD** use `requires_action` and `actions[].continue_url`
> (Standalone) or UCP checkout escalation (UCP-Native paid path); see
> [Section 7.5.1](#751-merchant-policy-parity-and-eligibility-ucp-overlay). In
> **Standalone Mode** ([Section 8](#8-standalone-mode)), the `payment` field is
> present as defined in [Section 8.5](#85-payment-integration), and `actions` may
> contain both payment and non-payment action types.

| Field               | Type            | Required    | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
|---------------------|-----------------|-------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `id`                | string          | **Yes**     | Unique booking identifier, generated by the business.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `service_id`        | string          | **Yes**     | The booked service.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `service_name`      | string          | **Yes**     | Service display name, captured at booking time. This is a snapshot - it does not change if the service name is later updated.                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `slot`              | object          | **Yes**     | `{id, start, end, duration}` - the booked time slot.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `buyer`             | Buyer           | **Yes**     | `{first_name, last_name, email, phone_number}` - the person making and paying for the booking. When no `recipient` is provided, the buyer is also the person receiving the service.                                                                                                                                                                                                                                                                                                                                                                       |
| `recipient`         | Buyer           | No          | `{first_name, last_name, email, phone_number}` - the person receiving the service, when different from the buyer (e.g., a parent booking for a child, an assistant booking for their employer, or a gift booking). When absent, the buyer is the recipient. Same schema as `buyer`; not all fields are required — `first_name` and `last_name` **SHOULD** be provided at minimum.                                                                                                                                                                         |
| `party_size`        | integer         | **Yes**     | Total number of attendees. For `appointment` types, this is typically `1`. For `group` and `reservation` types, this reflects the number of spots booked.                                                                                                                                                                                                                                                                                                                                                                                                 |
| `resources`         | Array\[object\] | No          | `{id, type, name}` - the specific resources assigned to this booking (e.g., which stylist, which room).                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `location`          | object          | No          | `{id, name}` - the business's location for this booking. Present when `channel.type` is `at_business_location` or `hybrid`. For `at_buyer_location`, see `delivery_address` instead.                                                                                                                                                                                                                                                                                                                                                                    |
| `delivery_address`  | DeliveryAddress | Conditional | The buyer's service delivery address, echoed from the create-booking request. **MUST** be present when the service's `channel.type` is `at_buyer_location`. **MAY** be present for other channels. See [Section 3.3](#33-service-schema) for channel types.                                                                                                                                                                                                                                                                                            |
| `status`            | string          | **Yes**     | Current booking status. See [Section 5.1](#51-booking-status-lifecycle).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `confirmation_mode` | string          | Conditional | `auto` or `manual`. The service's confirmation policy at the time the booking was created. **MUST** be present while `status` is `pending` or `requires_action`, where the buyer needs to know whether approval is outstanding. **MAY** be omitted once the booking has left those states. When present it **MUST** describe the policy in force at creation, not the service's current policy; a business that does not retain the original policy **MUST** omit the field rather than report the current one. See [Section 5.2.1](#521-confirmation-mode-and-booking-history).                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `payment`           | BookingPayment  | Conditional | Payment state. **MUST** be present when the service's `requires_payment` is `true` and `payment_timing` is `at_booking` or `deposit_required`. **MUST** be omitted when `requires_payment` is `false`. **MAY** be present with `status: not_required` when `payment_timing` is `at_service`. See [Section 8.5.1](#851-booking-payment-schema) (Standalone Mode).                                                                                                                                                                                          |
| `actions`           | Array\[Action\] | Conditional | Ordered array of pending tasks the buyer must complete. **MUST** be present and non-empty when `status` is `requires_action`; **MUST** be absent or empty otherwise. The booking has `status: requires_action` if and only if this array contains at least one action with `status: pending`. A legacy payment or unnegotiated handoff action has `type`, `status` and `continue_url`, plus an optional `message` and an `expires_at` when the action has a deadline. An action whose `type` is a reverse-domain Action type declared by an extension active in the negotiated intersection carries `id` and extension-owned `config`; its `continue_url` is then the optional fallback that extension defines (see [Negotiated extension Actions](#negotiated-extension-actions) below). The business places actions in recommended completion order; non-payment actions **SHOULD** precede payment actions. See [Section 8.5](#85-payment-integration). |
| `booking_question_state` | Array\[BookingQuestionState\] | No | Booking questions extension state for each applicable set ([Section 11.4.6](#1146-booking-question-state)). `before_service` sets live here, never in `actions`. Carries only the non-sensitive answer echo. |
| `notes`             | string          | No          | Buyer-provided special requests or notes.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `booking_url`       | string          | No          | Stable URL where the buyer can view and manage this booking. Provided by the business. Used in confirmation emails, calendar events, and buyer portals.                                                                                                                                                                                                                                                                                                                                                                                                   |
| `messages`          | Array\[Message\] | No         | Soft messages from the business providing context about the booking state (e.g., "Manual confirmation required — expect a response within 24 hours", "Free cancellation closes in 2 hours"). Informational only; do not block booking creation. Protocol errors are returned as HTTP error codes, not messages. See [Section 9.4](#94-error-code-mapping) for the distinction.                                                                                                                                                                                 |
| `dispute`           | Dispute         | No          | Present when a payment dispute has been opened for this booking. Opening a dispute does **NOT** change `payment.status` — the payment remains `paid`. Status **MAY** change to `refunded` or `partially_refunded` if the dispute resolves in the buyer's favor. See [Section 5.5.2](#552-dispute-resolution).                                                                                                                                                                                                                                             |
| `cancellation`      | object          | No          | `{reason, reason_code, canceled_by, fee, refund_amount, canceled_at}` - present when the booking has been canceled. `reason` is human-readable; `reason_code` is an open machine-readable vocabulary (well-known value: `checkout_abandoned`). See [Section 7.5](#75-checkout-flow-and-atomicity-guarantee) for the checkout-abandoned case.                                                                                                                                                                                                              |
| `created_at`        | string          | **Yes**     | RFC 3339 timestamp of when the booking was created.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `updated_at`        | string          | **Yes**     | RFC 3339 timestamp of the last status change or modification.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `expires_at`        | string          | No          | RFC 3339 expiration deadline. A business that does not hold slot capacity for a `pending` or `requires_action` booking **MAY** omit `expires_at`. A business that holds slot capacity for an unconfirmed booking **MUST** include `expires_at`. Advertising the field is a claim the business **MUST** honour (see Booking Expiry).                                                                                                                                                                                                                         |
| `revision`          | string          | No          | Opaque concurrency token for the booking's current state, used for conditional writes ([Section 5.6](#56-conditional-writes-and-concurrency)). Changes on every modification. Treat as opaque: do not parse it or infer recency from it. |

**Booking Expiry**

`expires_at` on Booking is an advertised deadline. Omitting it is conformant when the business does not hold slot capacity for that unconfirmed booking. The numbered rules below apply **only** when `expires_at` is present. A business that advertises `expires_at` **MUST** honour it.

When a `pending` or `requires_action` booking that includes `expires_at` reaches that deadline without being resolved:

1. The business **MUST** transition the booking to `status: canceled`.
2. The business **SHOULD** send a `booking.canceled` webhook so the platform can update its state.
3. The expired booking **MUST** remain retrievable via `GET /bookings/{booking_id}` with `status: canceled`. Platforms and businesses need this for audit and reconciliation.
4. The business **MUST** release any underlying slot hold when the booking expires, making the slot available for new bookings.

For hold-backed bookings that advertise `expires_at`, the hold's `expires_at` (see [Section 4.2](#42-hold)) **SHOULD** be aligned with or earlier than the booking's `expires_at` to prevent a race condition where the slot is released but the booking has not yet expired.

#### Negotiated Extension Actions

An entry in `actions[]` is one of two kinds, distinguished by whether it
carries `config`:

- **Handoff Action** (no `config`): a payment action or any action whose
  extension is not active in the negotiated intersection. `continue_url` is
  **REQUIRED**, and the buyer completes the work on the business surface.
- **Negotiated extension Action** (`config` present): `type` is a reverse-domain
  Action type declared by an extension that is active in the negotiated
  intersection ([Section 8.3](#83-capability-negotiation)), `id` is
  **REQUIRED**, and `config` carries the extension-owned processing
  configuration. `continue_url` is **OPTIONAL** and, when present, is the
  fallback the declaring extension defines.

These semantics are aligned with UCP's common Action contract. The declaring
extension defines how a Platform processes the Action, its trust and fallback
rules, and its outcome. A business **MUST** emit a negotiated extension Action
only when its declaring extension is active for the requesting platform, and
**MUST** keep the same `type` and `id` while the same work remains outstanding.
A Platform **MUST NOT** assume that the gated effect succeeded because an
Action surface closed or a submission returned transport success; the
business's later response is authoritative, and the business alone reports the
Action `completed` or removes it. A Platform that cannot or will not satisfy
the declaring extension's complete contract uses `continue_url` when present
and otherwise leaves the Action unresolved. The booking questions extension's
buyer-input Action is defined in [Section 11.4.8](#1148-buyer-input-action).

#### 5.2.1 Confirmation Mode and Booking History

`confirmation_mode` is a historical fact about a booking, not a live read of the
service. A business **MAY** change a service's confirmation policy at any time,
and doing so **MUST NOT** change the meaning of bookings already taken under the
previous policy.

This makes the field unanswerable for some bookings. A business that does not
store the policy alongside the booking has only two values available once the
booking is confirmed, and both are wrong:

- the service's **current** policy, which is not what the field means, and which
  silently changes for historical bookings every time the policy changes
- a fixed `auto`, which misreports every booking the merchant actually approved

The field is therefore **REQUIRED** only while `status` is `pending` or
`requires_action` — the states where a business necessarily knows the answer,
because the booking is sitting in the flow that policy selected, and the states
where the answer is actionable, because the buyer needs to know whether approval
is outstanding. Outside those states the field is **OPTIONAL**, and a business
that cannot answer truthfully **MUST** omit it.

Platforms **MUST** treat an absent `confirmation_mode` as unknown. In
particular, a platform **MUST NOT** infer `auto` from absence, and **MUST NOT**
present a confirmed booking as having been auto-confirmed on that basis. A
business that does retain the original policy **SHOULD** continue to publish the
field on confirmed and completed bookings, where it remains useful for audit and
for buyer-facing history.

### 5.3 Operations

#### 5.3.1 Create Booking - `POST /bookings`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

Creates a new booking for a service at a specific time slot. Resource selection
(e.g., which staff member or room) is encoded in the `slot_id` — the platform
selects resources by choosing the appropriate slot at availability query time,
not at booking time. When the business supports holds (`"holds": true`), the
platform **SHOULD** hold the slot before creating the booking to prevent race
conditions. When holds are not supported, the platform proceeds directly from
slot query to booking creation. When the person receiving the service is
different from the buyer, the platform **SHOULD** include a `recipient` object.
When the service's `channel.type` is `at_buyer_location`, the platform **MUST**
include `delivery_address`; the business **MUST** reject the request with
`validation_error` ([Section 9.4](#94-error-code-mapping)) if it is missing.

| Field                         | Type    | Required | Description                                                                                                                                                                                                                                 |
|-------------------------------|---------|----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `service_id`                  | string  | **Yes**  | The service to book.                                                                                                                                                                                                                        |
| `slot_id`                     | string  | **Yes**  | The selected time slot.                                                                                                                                                                                                                     |
| `hold_id`                     | string  | No       | Hold ID from a prior hold operation. Present only when the business supports holds.                                                                                                                                                         |
| `buyer`                       | object  | **Yes**  | Buyer contact information.                                                                                                                                                                                                                  |
| `recipient`                   | object  | No       | The person receiving the service, when different from the buyer.                                                                                                                                                                            |
| `party_size`                  | integer | No       | Number of participants. Default: 1.                                                                                                                                                                                                         |
| `delivery_address`            | DeliveryAddress | Conditional | The buyer's service delivery address. **MUST** be present when the service's `channel.type` is `at_buyer_location` ([Section 3.3](#33-service-schema)). Echoed back on the `Booking` object.                                     |
| `notes`                       | string  | No       | Free-text notes for the business.                                                                                                                                                                                                           |
| `post_payment_return_request` | object  | No       | The platform's return instruction for when `checkout_systems: redirect` is in use. The platform **SHOULD** always include this field when using the redirect checkout path — without it, the platform has no way to predict where the buyer will land after payment or cancellation. If present, the business **MUST** redirect the buyer's browser (via GET) to the specified URL — with the specified query parameters appended — after payment completes **or** after the buyer cancels or abandons payment. See [Section 8.5.5](#855-redirect-flow-and-post-payment-return). |
| `booking_question_submissions` | Array\[BookingQuestionSubmission\] | Conditional | Booking questions extension answers for each applicable in-band set at its live revision ([Section 11.4.5](#1145-request-submission)). |
| `booking_question_assessment_token` | string | Conditional | Assessment token from an eligible preflight check. **REQUIRED** when the service has an applicable required preflight set ([Section 11.4.4](#1144-preflight-eligibility-check)). |

> **Idempotency:** Duplicate booking submissions are a real concern — network retries can cause a buyer to be double-booked, which is a serious problem in scheduling (e.g., a patient booked twice for a medical appointment).
>
> - **With a hold:** When `hold_id` is present, the business **SHOULD** treat it as a natural idempotency key. Once the hold is converted, a later `POST /bookings` with the same `hold_id` and the same parameters ([Section 9.1.1](#911-idempotency)) as the request that converted it **MUST** return the existing booking rather than creating a duplicate. One with different parameters **MUST** be rejected with `idempotency_conflict`, with or without an `Idempotency-Key`, and the error **MUST** carry the existing booking's `booking_id`: as a `booking_id` member of the Problem Details on REST, and as `data.booking_id` on MCP. The business **MUST** be able to make that comparison for as long as it recognizes the `hold_id`; a `hold_id` it no longer recognizes is an unknown hold ([Section 4.2.1](#421-hold-conversion)). Test vector: [`110-hold-id-replayed-with-a-different-body`](tests/vectors/flow/110-hold-id-replayed-with-a-different-body.json).
>
>   Conversion is atomic, and the codes returned when it cannot proceed (`hold_expired`, `slot_unavailable`, `capacity_exceeded`) are specified in [Section 4.2.1](#421-hold-conversion), along with how `party_size` relates to the hold's `spots`.
> - **Without a hold:** Platforms **SHOULD** send an `Idempotency-Key` header per [Section 9.1.1](#911-idempotency). The business **MUST** honor it — a second request with the same key and the same parameters **MUST** return the same booking that was created by the first request.

Request (with hold):

```json
{
  "service_id": "svc_massage_001",
  "slot_id": "slot_20260316_1400",
  "hold_id": "hold_xyz789",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1,
  "notes": "First time visit"
}
```

Request (without hold - business does not support holds):

```json
{
  "service_id": "svc_massage_001",
  "slot_id": "slot_20260316_1400",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1,
  "notes": "First time visit"
}
```

Request (booking on behalf of another person):

```json
{
  "service_id": "svc_haircut_kids",
  "slot_id": "slot_20260316_1600",
  "hold_id": "hold_abc456",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "recipient": {
    "first_name": "Max",
    "last_name": "Williams"
  },
  "party_size": 1,
  "notes": "He is 7 years old"
}
```

Request (`field_service`, `channel.type: at_buyer_location`):

```json
{
  "service_id": "svc_hvac_repair_001",
  "slot_id": "slot_20260316_0900",
  "hold_id": "hold_def321",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1,
  "delivery_address": {
    "line1": "123 Main St",
    "line2": "Suite 4",
    "city": "Brooklyn",
    "region": "NY",
    "postal_code": "11201",
    "country": "US",
    "coordinates": { "lat": 40.6782, "lng": -73.9442 }
  },
  "notes": "Buzzer is broken, please call on arrival"
}
```

Request (paid service, with `post_payment_return_request`):

```json
{
  "service_id": "svc_massage_001",
  "slot_id": "slot_20260316_1400",
  "hold_id": "hold_xyz789",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1,
  "post_payment_return_request": {
    "url": "https://platform.example.com/booking/return",
    "params": {
      "session_id": "plat-sess-abc123"
    }
  }
}
```

Response (paid service, `payment_timing: at_booking`):

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "booking": {
    "id": "bkg_456def",
    "service_id": "svc_massage_001",
    "service_name": "Deep Tissue Massage",
    "slot": {
      "id": "slot_20260316_1400",
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00",
      "duration": "PT60M"
    },
    "buyer": {
      "first_name": "Alice",
      "last_name": "Williams",
      "email": "alice@example.com",
      "phone_number": "+12125551234"
    },
    "party_size": 1,
    "resources": [
      {
        "id": "staff_jane",
        "type": "staff",
        "name": "Jane Smith"
      }
    ],
    "status": "requires_action",
    "confirmation_mode": "auto",
    "payment": {
      "status": "pending",
      "timing": "at_booking",
      "amount": 12000,
      "currency": "USD",
      "amount_due": 12000
    },
    "actions": [
      {
        "type": "payment",
        "status": "pending",
        "continue_url": "https://business.example.com/pay/bkg_456def",
        "expires_at": "2026-03-16T13:10:00-04:00",
        "message": {
          "type": "info",
          "code": "payment_required",
          "content": "Payment of $120.00 is required to confirm this booking.",
          "severity": "requires_buyer_input"
        },
        "payment_context": {
          "amount_due": 12000,
          "currency": "USD",
          "description": "Deep Tissue Massage – Mar 16, 2:00 PM",
          "line_items": [
            {
              "label": "Deep Tissue Massage (60 min)",
              "amount": 12000,
              "quantity": 1,
              "item_id": "svc_massage_001"
            }
          ],
          "metadata": {
            "booking_id": "bkg_456def",
            "service_id": "svc_massage_001",
            "service_type": "appointment",
            "slot_start": "2026-03-16T14:00:00-04:00"
          }
        }
      }
    ],
    "created_at": "2026-03-14T22:05:00Z",
    "updated_at": "2026-03-14T22:05:00Z",
    "expires_at": "2026-03-16T13:10:00-04:00"
  }
}
```

Response (free service, `requires_payment: false`):

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "booking": {
    "id": "bkg_789ghi",
    "service_id": "svc_yoga_free",
    "service_name": "Community Yoga",
    "slot": {
      "id": "slot_20260318_1000",
      "start": "2026-03-18T10:00:00-04:00",
      "end": "2026-03-18T11:00:00-04:00",
      "duration": "PT60M"
    },
    "buyer": {
      "first_name": "Alice",
      "last_name": "Williams",
      "email": "alice@example.com"
    },
    "party_size": 1,
    "status": "confirmed",
    "confirmation_mode": "auto",
    "created_at": "2026-03-14T22:05:00Z",
    "updated_at": "2026-03-14T22:05:00Z"
  }
}
```

#### 5.3.2 Get Booking - `GET /bookings/{booking_id}`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

Returns the current state of a booking. Same structure as the booking object
above.

#### 5.3.3 Update Booking - `PUT /bookings/{booking_id}`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

Updates mutable fields on a booking. Only `buyer`, `recipient`, `delivery_address`,
and `notes` are mutable after creation, plus `booking_question_submissions` when
the booking questions extension ([Section 11.4](#114-booking-questions-extension))
is negotiated. Fields omitted from the request body are
left unchanged (partial update semantics). Returns the full updated booking
object.

| Field              | Type            | Required | Description                                                    |
|--------------------|-----------------|----------|-----------------------------------------------------------------|
| `buyer`            | object          | No       | Updated buyer contact information (`first_name`, `last_name`, `email`, `phone_number`). |
| `recipient`        | object          | No       | Updated recipient information, when different from the buyer.  |
| `delivery_address` | DeliveryAddress | No       | Updated service delivery address. Only meaningful when the service's `channel.type` is `at_buyer_location`. |
| `notes`            | string          | No       | Updated buyer-provided special requests or notes.              |
| `booking_question_submissions` | Array\[BookingQuestionSubmission\] | No | Booking questions extension answers ([Section 11.4.5](#1145-request-submission)). Include `action_id` when processing an outstanding buyer-input Action. |

When the booking questions extension is negotiated, update permission for
`booking_question_submissions` depends on `status`:

| Booking status | Booking-question submissions |
|----------------|------------------------------|
| `pending`, `requires_action` | The business **MUST** accept otherwise-valid submissions for any applicable set. |
| `confirmed` | The business **MUST** accept submissions for `before_service` sets and **MAY** reject edits to completed `before_confirmation` sets with `booking_question_update_not_allowed`. |
| `in_progress` | The business **MUST** accept the Update Booking call ([Section 5.1.1](#511-permitted-transitions-by-operation)) and **MUST** reject the submission with `booking_question_update_not_allowed`. |
| `completed`, `no_show`, `canceled` | The Update Booking call itself is rejected with `invalid_transition` ([Section 5.1.1](#511-permitted-transitions-by-operation)); that call-level outcome governs and `booking_question_update_not_allowed` is **NOT** returned. |

The rows are pinned by
[`bq-flow-update-states`](tests/vectors/flow/bq-flow-update-states.json) and
[`bq-flow-update-not-allowed`](tests/vectors/flow/bq-flow-update-not-allowed.json).

Response: the full updated `booking` object with `updated_at` reflecting the modification time.

```json
{
  "booking": {
    "id": "bkg_456def",
    "notes": "Please use hypoallergenic products",
    "buyer": {
      "first_name": "Alice",
      "last_name": "Williams",
      "email": "alice.new@example.com",
      "phone_number": "+12125551234"
    },
    "updated_at": "2026-03-15T10:00:00Z"
  }
}
```

#### 5.3.4 Confirm Booking - `POST /bookings/{booking_id}/confirm`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

Business-initiated confirmation for bookings with `confirmation_mode: manual`.
A platform or buyer agent **MUST NOT** call this operation, and a
`booking_scoped_credential` **MUST NOT** authorize it. Authentication of the
business caller is deployment-defined and is not a platform
`AuthorizationPolicy` mechanism.

When `confirmation_mode` is `manual` and the booking is `pending`, the business
**MUST** transition the booking to `confirmed`. When `confirmation_mode` is
`auto` and the booking is already `confirmed`, the business **MUST** return the
current booking unchanged (idempotent). When `confirmation_mode` is `auto` and
the booking is not already `confirmed` (including a UCP-Native unpaid booking
that remains `pending` while checkout is open or abandoned), the operation does
not apply: the business **MUST** reject with `invalid_transition`
([Section 9.4.2](#942-business-outcome-codes)) at HTTP `200 OK` in
`messages[]`. The same rejection applies from every status whose
[Section 5.1.1](#511-permitted-transitions-by-operation) `confirm` cell is
`No`. Flow vector `105-confirmation-mode-guard` records the auto-mode
`pending` rejection.

The business **SHOULD** send a `booking.confirmed` webhook after a successful
manual confirmation.

`confirmation_mode` is **MUST**-present on exactly the states this endpoint acts
on, so a caller always has the field it needs to decide whether to call. A
platform **MUST NOT** infer the mode from its absence on a booking in another
state: absence means the business did not retain the original policy, not that
the policy was `auto`.

| Field   | Type   | Required | Description                                         |
|---------|--------|----------|-----------------------------------------------------|
| `notes` | string | No       | Optional message from the business to the buyer (e.g., "Your appointment is confirmed. Please arrive 10 minutes early."). |

Response: the full updated `booking` object with `status: confirmed`.

```json
{
  "booking": {
    "id": "bkg_456def",
    "status": "confirmed",
    "confirmation_mode": "manual",
    "updated_at": "2026-03-15T09:00:00Z"
  }
}
```

#### 5.3.5 Cancel Booking - `POST /bookings/{booking_id}/cancel`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

Cancels a booking. Eligible from `pending`, `requires_action`, or `confirmed`
status. Cancellation fees are applied per the service's cancellation policy (see
[Section 3.9](#39-service-policies)). The business **SHOULD** send a
`booking.canceled` webhook after cancellation. The business **MUST** release the
underlying slot so it becomes available for new bookings.

| Field         | Type   | Required | Description                                                                                   |
|---------------|--------|----------|-----------------------------------------------------------------------------------------------|
| `reason`      | string | No       | Human-readable cancellation reason from the initiating party.                                 |
| `canceled_by` | string | No       | Who initiated the cancellation: `buyer`, `business`, or `system`. Default: `buyer`.           |

Response: the full updated `booking` object with `status: canceled` and the `cancellation` object populated.

```json
{
  "booking": {
    "id": "bkg_456def",
    "status": "canceled",
    "cancellation": {
      "reason": "Schedule conflict",
      "canceled_by": "buyer",
      "fee": 0,
      "refund_amount": 12000,
      "canceled_at": "2026-03-15T08:30:00Z"
    },
    "payment": {
      "status": "refunded",
      "timing": "at_booking",
      "amount": 12000,
      "currency": "USD",
      "amount_due": 0,
      "transaction_id": "txn_abc123"
    },
    "updated_at": "2026-03-15T08:30:00Z"
  }
}
```

#### 5.3.6 Reschedule Booking - `POST /bookings/{booking_id}/reschedule`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

Moves a booking to a different time slot. Rescheduling preserves the booking
`id` — this is not a cancel + rebook. The original slot is released and the new
slot is occupied. Rescheduling limits and fees are governed by the service's
rescheduling policy (see [Section 3.9](#39-service-policies)).

**Eligible statuses:** `confirmed` (**MUST** be supported). `pending`
**SHOULD** be allowed. `requires_action` is at the business's discretion.
Rescheduling a `canceled` or terminal-state booking **MUST** be rejected with
`invalid_transition` ([Section 5.1.1](#511-permitted-transitions-by-operation)).

When the business supports holds, the platform **SHOULD** hold the new slot
before rescheduling to prevent a race condition. When holds are not supported,
the platform provides only the new `slot_id`. The business **SHOULD** send a
`booking.rescheduled` webhook after the operation.

**Reschedule is atomic.** Acquiring the new slot and releasing the original
**MUST** be atomic: either the booking moves and the original slot is released,
or the booking is left entirely unchanged on its original slot. A business
**MUST NOT** release the original slot before the new slot is secured, because a
failure in between would leave the buyer with no booking at all, which is worse
than a rejected reschedule.

When the new slot cannot be secured, the business **MUST** leave the booking on
its original slot and return the code matching the cause:

| Cause | Code |
|---|---|
| New slot is taken or not bookable | `slot_unavailable` |
| `hold_id` was supplied for the new slot but has lapsed | `hold_expired` |
| New slot lacks capacity for the booking's `party_size` | `capacity_exceeded` |
| New slot violates the service's booking window | `booking_window_violated` |
| The service's rescheduling policy limit is reached | `reschedule_limit_reached` |
| Booking is in a status that cannot be rescheduled | `invalid_transition` |

When a `hold_id` is supplied, the conversion rules in
[Section 4.2.1](#421-hold-conversion) apply to the new slot, including the
requirement that a failed reschedule **MUST NOT** release a still-valid hold.

| Field     | Type   | Required | Description                                                              |
|-----------|--------|----------|--------------------------------------------------------------------------|
| `slot_id` | string | **Yes**  | The new slot to reschedule to.                                           |
| `hold_id` | string | No       | Hold ID for the new slot. Present only when the business supports holds. |

Response: the full updated `booking` object with `slot` updated to the new time.

**Credential expiry on reschedule:** A `booking_scoped_credential` is issued at
creation and its `expires_at` is chosen against the slot the booking occupied at
that moment. Rescheduling to a later slot does not move it. A business whose
credential lifetime is derived from the slot **SHOULD** therefore re-issue on the
reschedule response — as a sibling of `booking`, exactly as on creation — whenever
the existing credential would otherwise expire before the new slot. Section 5.6
already permits re-issuing to the same bound key, and the previous credential
**MAY** be left to expire on its own so an agent still in flight with the old
value is not cut off. Without this the platform is handed a booking it will stop
being able to read, reschedule or cancel *before the appointment occurs*, holding
only a proof of possession and no way to obtain a fresh credential — the
mechanism issues them on creation, not on demand.

**Price changes on reschedule:** When slot-level pricing differs between the
original and new slot (e.g., rescheduling from an off-peak to a peak slot), the
business **SHOULD** update `payment.amount` to reflect the new price. If
additional payment is required, the business **MUST** set a new
`payment.amount_due` and add a new `payment`-type action to `actions[]`,
transitioning the booking to `requires_action` until the additional payment is
collected.

#### 5.3.7 Confirm Payment - `POST /bookings/{booking_id}/confirm-payment`

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json)

The universal callback that the platform calls after payment succeeds. This
completes the payment action in the booking's `actions` array. Per the
status-actions invariant, if no pending actions remain after the payment action
is completed, the booking transitions to `confirmed`. If other actions remain
pending, the booking stays in `requires_action` with updated `actions[]`.

The business **MAY** reject this call if non-payment actions are still pending,
returning a response-level `messages[]` error with code `actions_pending`.

Request:

```json
{
  "payment_result": {
    "status": "paid",
    "provider": "stripe",
    "transaction_id": "txn_abc123",
    "amount_paid": 12000,
    "currency": "USD",
    "order_reference": "ord_xyz789"
  }
}
```

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "booking": {
    "id": "bkg_456def",
    "status": "confirmed",
    "payment": {
      "status": "paid",
      "timing": "at_booking",
      "amount": 12000,
      "currency": "USD",
      "amount_due": 0,
      "transaction_id": "txn_abc123",
      "order_reference": "ord_xyz789"
    },
    "updated_at": "2026-03-14T22:06:00Z"
  }
}
```

The `payment_result` fields:

| Field             | Type    | Required | Description                                                                                      |
|-------------------|---------|----------|--------------------------------------------------------------------------------------------------|
| `status`          | string  | **Yes**  | Payment outcome. `paid`: full amount collected. `deposit_paid`: deposit amount collected.        |
| `provider`        | string  | No       | Payment provider identifier (e.g., `stripe`, `adyen`, `paypal`). Informational.                  |
| `transaction_id`  | string  | **Yes**  | Transaction identifier from the payment provider. Used for reconciliation and refund processing. |
| `amount_paid`     | integer | **Yes**  | Amount paid in minor currency units.                                                             |
| `currency`        | string  | **Yes**  | ISO 4217 currency code.                                                                          |
| `order_reference` | string  | No       | External order identifier from the checkout system. Used for cross-system reconciliation.        |

If the booking has already been confirmed (idempotent call) or has expired, the
business **MUST** return the current booking state. The **response** includes a
`messages[]` entry indicating the condition.

**Confirmations the business cannot complete.** The platform calls this
operation after it has collected the payment. Two conditions leave the buyer
nothing to act on and no confirmed booking to return, so they are protocol
errors ([Section 9.4.1](#941-choosing-the-error-family)), not business outcomes:

- `payment_unverifiable`: the business cannot verify `payment_result` because
  it has no price to check it against. Examples: the booking's service no
  longer exists, or a payable service states no price. This differs from
  `payment_amount_mismatch` ([Section 9.4.2](#942-business-outcome-codes)),
  where the business has a price and the payment disagrees with it.
- `confirmation_failed`: the business accepted the payment, but the booking did
  not reach the status [Section 5.1](#51-booking-status-lifecycle) requires once
  the payment action completes.

For either condition the business **MUST** answer `409 Conflict` with the
matching Problem Details response ([Section 9.4.3](#943-protocol-errors)). It
**MUST NOT** transition the booking to `confirmed`, and **MUST NOT** answer
`200 OK` or `500`. A `200` would let a client that checks only the HTTP status
treat a paid but unconfirmed booking as confirmed. A `500` would invite a retry
that cannot succeed. The Problem Details `detail` **SHOULD** state that the
booking was not confirmed.

A platform that receives either code **MUST NOT** report the booking to the
buyer as confirmed. It **SHOULD** reverse or refund the payment through the
checkout system that collected it, and **SHOULD NOT** retry the same request
unchanged.

See [Section 7](#7-ucp-native-mode) (UCP-Native Mode)
and [Section 8.5.6](#856-acp-booking-extension) (ACP Booking Extension) for
checkout-specific payment flows.

### 5.4 Webhooks

Businesses **SHOULD** notify platforms of state changes via webhooks. Webhook
payloads **MUST** be signed (see [Section 10.1.1](#1011-webhook-security)).

#### 5.4.1 Booking Webhooks

> **JSON Schema:** [`schemas/webhook_event.json`](schemas/webhook_event.json) (`$defs/BookingEvent`). OpenAPI: [`openapi/usp-rest.json`](openapi/usp-rest.json) `webhooks.bookingEvent`.

| Event                      | Trigger                                                  |
|----------------------------|----------------------------------------------------------|
| `booking.confirmed`        | Business confirms (manual mode) or payment completes     |
| `booking.canceled`         | Business or system cancels the booking                   |
| `booking.rescheduled`      | Business reschedules the booking                         |
| `booking.reminder`         | Upcoming appointment reminder (e.g., 24 hours before)    |
| `booking.completed`        | Service has been delivered                               |
| `booking.no_show`          | Client did not attend within the grace period            |
| `booking.refund_issued`    | A full or partial refund has been issued                 |
| `booking.dispute_opened`   | A dispute or chargeback has been opened for this booking |
| `booking.dispute_resolved` | A dispute has been resolved                              |
| `booking.service_started`  | Service delivery has begun (e.g., rental pickup, appointment check-in) |
| `booking.service_updated`  | Service details changed during delivery (e.g., extended rental, additional treatment) |

**Webhook payload schema:**

| Field          | Type    | Required | Description                                                                                                                                                                                                               |
|----------------|---------|----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `event`        | string  | **Yes**  | Event type (e.g., `booking.confirmed`, `booking.canceled`).                                                                                                                                                               |
| `event_id`     | string  | **Yes**  | Unique event identifier. Platforms **MUST** use this for idempotent processing ([Section 9.2.3](#923-webhook-notifications)).                                                                                        |
| `booking_id`   | string  | **Yes**  | The booking this event relates to.                                                                                                                                                                                        |
| `order_id`     | string  | No       | UCP order ID. **SHOULD** be included when the booking was created via [UCP-Native Mode](#7-ucp-native-mode) checkout, and **SHOULD** equal the completed checkout's `order.id` ([Section 7.5](#75-checkout-flow-and-atomicity-guarantee)). |
| `timestamp`    | string  | **Yes**  | RFC 3339 timestamp of when the event occurred.                                                                                                                                                                            |
| `data`         | object  | No       | Full booking object (same schema as [Section 5.2](#52-booking-schema)). **SHOULD** be included for `confirmed`, `canceled`, `rescheduled`, `completed`, `no_show`, `refund_issued`, `dispute_opened`, and `dispute_resolved` events. **MAY** be omitted for `reminder` events (the `booking_id` is sufficient to fetch current state). For informational `service_started` and `service_updated` events ([Section 5.5.3](#553-service-delivery-events)), **MAY** be omitted or included as needed. |

```json
{
  "event": "booking.confirmed",
  "event_id": "evt_789abc",
  "booking_id": "bkg_456def",
  "order_id": "ord_ucp_001",
  "timestamp": "2026-03-15T09:00:00Z",
  "data": {
    "id": "bkg_456def",
    "service_id": "svc_massage_001",
    "service_name": "Deep Tissue Massage",
    "slot": {
      "id": "slot_20260316_1400",
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00",
      "duration": "PT60M"
    },
    "buyer": {
      "first_name": "Alice",
      "last_name": "Williams",
      "email": "alice@example.com"
    },
    "party_size": 1,
    "status": "confirmed",
    "confirmation_mode": "manual",
    "created_at": "2026-03-14T22:05:00Z",
    "updated_at": "2026-03-15T09:00:00Z"
  }
}
```

#### 5.4.2 Catalog Change Webhooks

> **JSON Schema:** [`schemas/webhook_event.json`](schemas/webhook_event.json) (`$defs/CatalogEvent`). OpenAPI: [`openapi/usp-rest.json`](openapi/usp-rest.json) `webhooks.catalogEvent`.

Businesses **SHOULD** notify platforms of catalog changes via webhooks. This
provides a push-based complement to the pull-based service catalog
feed ([Section 3.1](#31-service-catalog-feed)). Catalog webhooks ride on the
same webhook infrastructure (RFC 9421 signing, `keys` / transition
`signing_keys`, verification flow) defined in [Section 10.1.1](#1011-webhook-security).

| Event               | Trigger                                                                         |
|---------------------|---------------------------------------------------------------------------------|
| `service.created`   | A new service has been added to the catalog                                     |
| `service.updated`   | Service details have changed (pricing, policies, resources, availability, etc.) |
| `service.deleted`   | A service has been permanently removed from the catalog                         |
| `service.suspended` | A service is temporarily unavailable (e.g., seasonal, staffing shortage)        |

**Webhook payload schema:**

| Field             | Type    | Required | Description                                                                                                                        |
|-------------------|---------|----------|------------------------------------------------------------------------------------------------------------------------------------|
| `event`           | string  | **Yes**  | Event type (e.g., `service.created`, `service.updated`, `service.deleted`, `service.suspended`).                                   |
| `event_id`        | string  | **Yes**  | Unique event identifier for idempotent processing.                                                                                  |
| `service_id`      | string  | **Yes**  | The service this event relates to.                                                                                                 |
| `subscription_id` | string  | **Yes**  | The subscription that triggered this notification.                                                                                 |
| `timestamp`       | string  | **Yes**  | RFC 3339 timestamp of when the event occurred.                                                                                     |
| `data`            | object  | No       | Full service object for `service.created` and `service.updated` (same schema as [Section 3.3](#33-service-schema)). **SHOULD** be included for create/update events. For `service.deleted` and `service.suspended`, **MAY** be omitted (the `service_id` is sufficient). |

```json
{
  "event": "service.updated",
  "event_id": "evt_catalog_001",
  "service_id": "svc_haircut_001",
  "subscription_id": "sub_feed_001",
  "timestamp": "2026-03-15T14:30:00Z",
  "data": {
    "id": "svc_haircut_001",
    "business_id": "biz_glamour_salon_nyc",
    "name": "Women's Haircut & Style",
    "pricing": {
      "model": "fixed",
      "amount": 8000,
      "currency": "USD"
    },
    "...": "full service object"
  }
}
```

Platforms receiving catalog webhooks **SHOULD** update their cached catalog data
accordingly. Catalog webhooks are complementary to - not a replacement for - the
feed endpoint. Platforms that rely solely on polling **MAY** ignore catalog
webhooks.

### 5.5 Post-Booking Lifecycle

After a booking reaches a terminal state (`completed`, `no_show`, `canceled`),
additional lifecycle events may occur.

#### 5.5.1 Refund Tracking

When a refund is issued, the booking's `payment` object **MUST** be updated:

| `payment.status`     | Description                                                                                                 |
|----------------------|-------------------------------------------------------------------------------------------------------------|
| `refunded`           | Full refund issued. `refund_amount` equals `amount` (or `deposit_amount` for deposit bookings).             |
| `partially_refunded` | Partial refund issued. `refund_amount` is less than the collected amount (e.g., cancellation fee withheld). |

The business **MUST** send a `booking.refund_issued` webhook when a refund is
processed. Refund processing is handled through the checkout system that
originally processed the payment. The `order_reference` field on the booking's
payment object links back to the checkout system's order for refund operations.

#### 5.5.2 Dispute Resolution

When a payment dispute (chargeback) is opened against a booking, the business
**SHOULD** update the booking with dispute information and notify the platform
via the `booking.dispute_opened` webhook.

> **JSON Schema:** [/$defs/Dispute](schemas/booking.json)

The `dispute` object on the booking:

| Field         | Type   | Required | Description                                                                                                            |
|---------------|--------|----------|------------------------------------------------------------------------------------------------------------------------|
| `status`      | string | **Yes**  | `opened`, `under_review`, `resolved_buyer` (resolved in buyer's favor), `resolved_business` (resolved in business's favor). |
| `reason`      | string | **Yes**  | Machine-readable reason code. Well-known values: `service_not_provided`, `quality_issue`, `unauthorized`, `duplicate`. |
| `opened_at`   | string | **Yes**  | RFC 3339 timestamp of when the dispute was opened.                                                                     |
| `resolved_at` | string | No       | RFC 3339 timestamp of when the dispute was resolved. Present only when `status` is `resolved_buyer` or `resolved_business`. |

**Payment status and disputes:** Opening a dispute does **NOT** change
`payment.status` — the payment remains `paid` while the dispute is under review.
`payment.status` **MAY** change to `refunded` or `partially_refunded` only if
the dispute resolves in the buyer's favor (i.e., `dispute.status:
resolved_buyer`). If the dispute resolves in the business's favor, `payment.status`
remains `paid`. The business **MUST** send a `booking.dispute_resolved` webhook
when the dispute is resolved.

#### 5.5.3 Service Delivery Events

For complex services (e.g., multi-step healthcare, ongoing rentals), businesses
**MAY** emit intermediate delivery events:

| Event                     | Trigger                                                                               |
|---------------------------|---------------------------------------------------------------------------------------|
| `booking.service_started` | The service delivery has begun (e.g., rental pickup, appointment check-in)            |
| `booking.service_updated` | Service details changed during delivery (e.g., extended rental, additional treatment) |

These events are informational and do not change the booking's primary status.
They use the standard booking webhook payload (`BookingEvent`) defined in
[Section 5.4.1](#541-booking-webhooks).


---

### 5.6 Conditional Writes and Concurrency

A `booking_scoped_credential` authorizes a *resource*, not a session, and a
business **MAY** re-issue one to the same bound key. Nothing stops two agents -
or the same agent on two devices - from holding a valid credential for the same
booking at once. Without a concurrency control, the second write silently
overwrites the first and neither caller learns that anything was lost.

`Booking` and `WaitlistEntry` therefore carry an **OPTIONAL opaque `revision`**.

**Semantics.** A business that supports conditional writes **MUST** return
`revision` on every representation of the resource, **MUST** change it whenever
any part of the resource changes, and **MUST NOT** reuse a value for a different
state. Businesses **SHOULD NOT** derive it from `updated_at` alone: two
modifications inside a single timestamp tick would produce the same value and
defeat the check. Platforms **MUST** treat the value as opaque - it may be a row
version, an entity tag, or a hash, and parsing it or inferring recency from it is
never valid.

**Presence is the advertisement.** There is no capability flag for this. A
business that returns `revision` supports conditional writes and **MUST** honour
preconditions; one that does not return it does not, and a platform then writes
unconditionally. This is deliberately the same contract as an absent HTTP
`ETag`, and it is what keeps the feature non-breaking for businesses that
already exist.

**Carriage.** The precondition mirrors how idempotency is already carried
([Section 9.1.1](#911-idempotency)):

| | REST | MCP |
|---|---|---|
| Precondition | `If-Match: <revision>` | `_meta.usp.if_match` |
| Stale precondition | `412 Precondition Failed` | `revision_mismatch` (`-32002`) |

When the precondition is present and does not match, the business **MUST**
reject the request and **MUST NOT** apply the write. On rejection a platform
re-reads the resource, reconciles, and retries with the current `revision`.

**`412` is not `409`.** This specification already uses `409 Conflict` for
idempotency-key conflicts - the same key replayed with different parameters.
A stale precondition is a different failure with a different remedy, and
returning `409` for it leaves a platform unable to tell "your key was reused
wrongly" from "someone else edited this booking."

**Interaction with `Idempotency-Key` (MUST).** An idempotent **replay** returns
the stored original response **without** re-evaluating the precondition. The
ordering matters and is not merely an optimization: the caller's `revision` was
current when the original request succeeded, and that request changed it, so
re-checking on retry would fail a call that had already been applied - turning a
dropped response into a permanent error.

**Test vector:** [`108-stale-revision-rejected`](tests/vectors/flow/108-stale-revision-rejected.json)
pins both rules.

**Applicability.** Conditional writes are defined for **bookings and waitlist
entries** - the two resource types that carry `revision`, and the same pair
[Section 10.1.6](#1016-platform-authentication-for-privileged-operations)
requires per-resource authorization for. Holds are excluded deliberately: a hold
has no update operation, only release, and releasing an already-released hold is
idempotent, so there is no lost update to prevent. `usp_availability_release`
shares the MCP metadata wrapper that carries `if_match`; a business **MUST**
ignore the field there.

> **On MCP the precondition is tamper-evident; on REST it is not.** The `usp_p`
> digest of a `platform_key_pop` proof covers the canonicalized `params` with
> only `_meta.usp.authorization` removed, so `_meta.usp.if_match` falls **inside**
> the signed digest and an intermediary cannot rewrite it. The REST `If-Match`
> header has no equivalent protection unless [RFC 9421] request signing is also
> in use. This is the same asymmetry that already applies to method arguments.

## 6. Discovery Registry (Optional)

**Capability:** `dev.usp-protocol.discovery.registry` (optional extension)

This section defines **catalog discovery** via an optional registry: how a
platform finds USP-enabled businesses and services when it does not already
know a business's domain. **Profile discovery** (fetching `/.well-known/usp` or
`/.well-known/ucp` for a known business) is defined in
[Section 8.2](#82-business-profile-well-knownusp) and
[Section 7.2](#72-profile-registration-in-well-knownucp). See
[Section 1.2](#12-terminology) for normative definitions of catalog discovery,
profile discovery, and platform onboarding.

Once a business is known, platforms fetch its profile (`/.well-known/usp` in
Standalone Mode or `/.well-known/ucp` in UCP-Native Mode). This section defines
an optional registry mechanism for the **cold-start problem**: how does a
platform discover USP-enabled businesses when it does not yet have a domain?

A USP registry is a centralized or federated **directory** that maintains a
searchable list of USP-enabled businesses, regardless of their deployment mode.
Registries enable platforms to discover businesses by location, vertical,
category, or keyword.

**Registry operations are not platform onboarding.** Registering a business in
a discovery registry is a **directory listing** (publication of search metadata
and a `profile_url`). It is **not** credential exchange, OAuth/DCR, checkout-path
binding, or any other platform-business relationship setup. Those activities are
**platform onboarding** ([Section 1.2](#12-terminology)) and occur out-of-band.

### 6.1 Business Registration - `POST /registry/businesses`

> **JSON Schema:** Request — [/$defs/RegistrationRequest](schemas/registry.json) · Response `registration` — [/$defs/RegistryEntry](schemas/registry.json) · **REST:** [openapi/usp-rest.json](openapi/usp-rest.json) (`POST /registry/businesses`) · **MCP:** [openrpc/usp-mcp.json](openrpc/usp-mcp.json) (`usp_registry_register`)

Request:

```json
{
  "profile_url": "https://sunrisewellness.com/.well-known/usp",
  "deployment_mode": "standalone",
  "name": "Sunrise Wellness Studio",
  "description": "Full-service wellness studio offering massage, facials, and yoga classes.",
  "verticals": [
    "appointment",
    "group"
  ],
  "categories": [
    "cat_wellness",
    "cat_beauty",
    "cat_fitness"
  ],
  "location": {
    "address": "123 Main St, New York, NY 10001",
    "coordinates": {
      "lat": 40.7484,
      "lng": -73.9967
    }
  },
  "timezone": "America/New_York"
}
```

| Field             | Type            | Required    | Description                                                                                                                                                    |
|-------------------|-----------------|-------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `profile_url`     | string (URL)    | **Yes**     | The URL of the business's USP profile. For Standalone Mode businesses, this is `/.well-known/usp`. For UCP-Native Mode businesses, this is `/.well-known/ucp`. |
| `deployment_mode` | string          | **Yes**     | The deployment mode of the business. **MUST** be one of `standalone` or `ucp_native`.                                                                          |
| `name`            | string          | **Yes**     | Human-readable business name.                                                                                                                                  |
| `description`     | string          | No          | Brief human-readable description of the business (e.g., for discovery cards and search snippets).                                                              |
| `verticals`       | Array\[string\] | **Yes**     | Service verticals offered by the business (e.g., `appointment`, `group`).                                                                                      |
| `categories`      | Array\[string\] | **Yes**     | Opaque business category IDs for search and filtering. Values are IDs, not display labels.                                                                      |
| `location`        | object          | Conditional | Physical location with `address` (string) and `coordinates` (`{lat, lng}`). **REQUIRED** when the business offers any `at_business_location` or `hybrid` channel services. **MAY** be omitted for businesses offering only `at_buyer_location`, `virtual`, or `phone` services. |
| `timezone`        | string          | **Yes**     | IANA timezone identifier (e.g., `America/New_York`).                                                                                                           |

Registries indexing virtual-only businesses (no `location`) **MUST** exclude them from location-filtered search results and **SHOULD** return them only when no geographic filter is applied.

Business category IDs are registry filter tokens, not a universal taxonomy. A
registry **MUST** preserve the registered `categories[]` values in
`RegistryEntry.categories`. Every ID returned there **MUST** be accepted by the
business-search `categories[]` filter and match that entry when all other
filters are unchanged.

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.discovery.registry": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "registration": {
    "id": "reg_sunrise_001",
    "profile_url": "https://sunrisewellness.com/.well-known/usp",
    "deployment_mode": "standalone",
    "name": "Sunrise Wellness Studio",
    "description": "Full-service wellness studio offering massage, facials, and yoga classes.",
    "verticals": [
      "appointment",
      "group"
    ],
    "categories": [
      "cat_wellness",
      "cat_beauty",
      "cat_fitness"
    ],
    "location": {
      "address": "123 Main St, New York, NY 10001",
      "coordinates": {
        "lat": 40.7484,
        "lng": -73.9967
      }
    },
    "timezone": "America/New_York",
    "status": "active",
    "created_at": "2026-03-14T10:00:00Z"
  }
}
```

The `usp` envelope in registry responses describes the **registry's own** protocol and capability declaration, not the registered business's capabilities. It follows the standard USP response envelope ([Section 9](#9-transport-bindings)).

The registry **MUST** validate that the `profile_url` is reachable and returns a
valid USP or UCP profile (depending on the declared `deployment_mode`) before
accepting the registration.

Registration failures (e.g., unreachable `profile_url`, invalid `deployment_mode`) **MUST** be reported using the error model defined in [Section 9.4](#94-error-code-mapping). The `profile_unreachable` and `validation_error` codes apply.

### 6.2 Business Search - `POST /registry/search_business`

> **JSON Schema:** [/$defs/BusinessSearchRequest](schemas/registry.json) · **REST:** [openapi/usp-rest.json](openapi/usp-rest.json) (`POST /registry/search_business`) · **MCP:** [openrpc/usp-mcp.json](openrpc/usp-mcp.json) (`usp_registry_search_business`)

Request:

```json
{
  "location": {
    "coordinates": {
      "lat": 40.7484,
      "lng": -73.9967
    },
    "radius_km": 10
  },
  "verticals": [
    "appointment"
  ],
  "categories": [
    "cat_wellness"
  ],
  "query": "massage",
  "deployment_mode": "standalone",
  "context": {
    "locale": "en-US",
    "currency": "USD"
  },
  "pagination": {
    "limit": 20,
    "cursor": null
  }
}
```

| Field             | Type            | Required | Description                                                                 |
|-------------------|-----------------|----------|-----------------------------------------------------------------------------|
| `location`        | object          | No       | Geographic filter: `coordinates` (`{lat, lng}`) and `radius_km` (kilometers). See [Section 6.3.1](#631-filter-matching-semantics). |
| `verticals`       | Array\[string\] | No       | Filter by service verticals (OR within field). See [Section 6.3.1](#631-filter-matching-semantics). |
| `categories`      | Array\[string\] | No       | Business category IDs, not display labels (OR within field, exact case-sensitive matching). See [Section 6.3.1](#631-filter-matching-semantics). |
| `query`           | string          | No       | Free-text search across business names and categories.                      |
| `deployment_mode` | string          | No       | Filter by `standalone` or `ucp_native`. When omitted, returns both modes. |
| `context`         | object          | No       | Localization hints: `locale` (BCP 47) and `currency` (ISO 4217). See below. |
| `pagination`      | object          | No       | Cursor-based pagination. See [Section 9.1.2](#912-pagination).                 |

**`context` object (optional):**

| Field      | Type   | Description                                                                 |
|------------|--------|-----------------------------------------------------------------------------|
| `locale`   | string | BCP 47 language tag (e.g., `en-US`). Influences result ranking and display. |
| `currency` | string | ISO 4217 currency code (e.g., `USD`). Display/ranking hint; may supply the resolved match currency when `price_range.currency` is omitted on service search ([Section 6.3.1](#631-filter-matching-semantics)). |

The request **MUST** contain at least one search filter (`location`, `verticals`, `categories`, `query`, or `deployment_mode`). A request containing only `pagination` and/or `context` is invalid.

Registries **MUST** reject a request with no search filter as a `validation_error` protocol error ([Section 9.4.3](#943-protocol-errors)): HTTP `422 Unprocessable Entity` with an [RFC 9457] Problem Details body in the REST binding, or a JSON-RPC `error` with `data.code: "validation_error"` in the MCP binding. The rejection **MUST NOT** be returned as a `messages[]` entry on an HTTP 200 response, because the request was not processed. The same applies to every other `validation_error` that [Section 6](#6-discovery-registry-optional) requires.

Search operations that match no results **MUST** return HTTP 200 with an empty `businesses[]` array and no error messages. Invalid or malformed requests **MUST** use the error codes from [Section 9.4](#94-error-code-mapping).

Filter matching for `location`, `verticals`, and `categories` follows [Section 6.3.1](#631-filter-matching-semantics).

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.discovery.registry": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "businesses": [
    {
      "id": "reg_sunrise_001",
      "profile_url": "https://sunrisewellness.com/.well-known/usp",
      "deployment_mode": "standalone",
      "name": "Sunrise Wellness Studio",
      "description": "Full-service wellness studio offering massage, facials, and yoga classes.",
      "verticals": [
        "appointment",
        "group"
      ],
      "categories": [
        "cat_wellness",
        "cat_beauty",
        "cat_fitness"
      ],
      "location": {
        "address": "123 Main St, New York, NY 10001",
        "coordinates": {
          "lat": 40.7484,
          "lng": -73.9967
        }
      },
      "timezone": "America/New_York",
      "status": "active",
      "created_at": "2026-03-01T10:00:00Z"
    },
    {
      "id": "reg_serenity_002",
      "profile_url": "https://serenityspa.example.com/.well-known/usp",
      "deployment_mode": "standalone",
      "name": "Serenity Spa & Massage",
      "description": "Boutique spa and massage therapy in Manhattan.",
      "verticals": [
        "appointment"
      ],
      "categories": [
        "cat_wellness",
        "cat_beauty"
      ],
      "location": {
        "address": "456 Oak Ave, New York, NY 10002",
        "coordinates": {
          "lat": 40.7521,
          "lng": -73.9812
        }
      },
      "timezone": "America/New_York",
      "status": "active",
      "created_at": "2026-03-05T14:30:00Z"
    }
  ],
  "pagination": {
    "cursor": "cursor_abc123",
    "has_more": true
  }
}
```

### 6.3 Service Search - `POST /registry/search_services`

A platform can search the registry for specific **services** offered by
registered businesses. This enables more granular discovery -- rather than
finding businesses and then querying each one for services, the platform can
directly search across all registered businesses' services.

> **JSON Schema:** Request — [/$defs/ServiceSearchRequest](schemas/registry.json) · Response items — [/$defs/ServiceSearchResult](schemas/registry.json) · Pricing aligns with [/$defs/Pricing](schemas/catalog.json) · Availability hint aligns with [/$defs/AvailabilityHint](schemas/catalog.json) · **REST:** [openapi/usp-rest.json](openapi/usp-rest.json) (`POST /registry/search_services`) · **MCP:** [openrpc/usp-mcp.json](openrpc/usp-mcp.json) (`usp_registry_search_services`)

Request:

```json
{
  "location": {
    "coordinates": {
      "lat": 40.7484,
      "lng": -73.9967
    },
    "radius_km": 10
  },
  "verticals": [
    "appointment"
  ],
  "categories": [
    "cat_wellness"
  ],
  "query": "deep tissue massage",
  "price_range": {
    "min": 5000,
    "max": 20000,
    "currency": "USD",
    "match": "overlap"
  },
  "duration_range": {
    "min_minutes": 30,
    "max_minutes": 90,
    "match": "overlap"
  },
  "context": {
    "locale": "en-US",
    "currency": "USD"
  },
  "pagination": {
    "limit": 20,
    "cursor": null
  }
}
```

| Field            | Type            | Required | Description                                                                   |
|------------------|-----------------|----------|-------------------------------------------------------------------------------|
| `location`       | object          | No       | Geographic filter: `coordinates` (`{lat, lng}`) and `radius_km` (kilometers). See [Section 6.3.1](#631-filter-matching-semantics). |
| `verticals`      | Array\[string\] | No       | Filter by service verticals (OR within field). See [Section 6.3.1](#631-filter-matching-semantics). |
| `categories`     | Array\[string\] | No       | Service category IDs, not display labels (OR within field, exact case-sensitive matching against `ServiceSearchResult.category_ids`). See [Section 6.3.1](#631-filter-matching-semantics). |
| `query`          | string          | No       | Free-text search across service names, descriptions, and categories.            |
| `price_range`    | object          | No       | Price filter: `{min, max, currency, match?}`. Amounts in minor currency units. See [Section 6.3.1](#631-filter-matching-semantics). |
| `duration_range` | object          | No       | Duration filter: `{min_minutes, max_minutes, match?}`. See [Section 6.3.1](#631-filter-matching-semantics). |
| `desired_service_time_ranges` | array | No | Ranking context only: buyer time preferences (`moment`, bounded `range`, or open `from`). Not a hard filter. Registries **MAY** ignore it. See [Section 6.3.2](#632-availability-ranking-context-and-response-signals). |
| `prefer_sooner_availability_slots` | boolean | No | Default `true`. When `false`, registry default ordering ignores soonness. Registries **MAY** ignore it. See [Section 6.3.2](#632-availability-ranking-context-and-response-signals). |
| `context`        | object          | No       | Localization hints: `locale` (BCP 47) and `currency` (ISO 4217). See [Section 6.2](#62-business-search---post-registrysearch_business). |
| `pagination`     | object          | No       | Cursor-based pagination. See [Section 9.1.2](#912-pagination).                     |

The request **MUST** contain at least one search filter (`location`, `verticals`, `categories`, `query`, `price_range`, or `duration_range`). `desired_service_time_ranges` and `prefer_sooner_availability_slots` do not satisfy this rule. A request containing only `pagination` and/or `context` is invalid. A `price_range` or `duration_range` that is present **MUST** carry at least one bound (`min` or `max`, `min_minutes` or `max_minutes`); a range with no bound, such as `"duration_range": {}`, is invalid and does not count as a search filter.

Registries **MUST** reject a request with no search filter, or with a range filter that has no bound, as a `validation_error` protocol error: HTTP `422 Unprocessable Entity` with Problem Details in the REST binding, or a JSON-RPC `error` with `data.code: "validation_error"` in the MCP binding ([Section 6.2](#62-business-search---post-registrysearch_business), [Section 9.4.3](#943-protocol-errors)). It **MUST NOT** be returned in `messages[]` at HTTP 200.

Search operations that match no results **MUST** return HTTP 200 with an empty `services[]` array and no error messages. Invalid or malformed requests **MUST** use the error codes from [Section 9.4](#94-error-code-mapping).

Filter matching semantics for all registry search filters are defined in [Section 6.3.1](#631-filter-matching-semantics).

Response:

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.discovery.registry": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  },
  "services": [
    {
      "service_id": "svc_deep_tissue_60",
      "service_name": "Deep Tissue Massage - 60 min",
      "business": {
        "id": "reg_sunrise_001",
        "profile_url": "https://sunrisewellness.com/.well-known/usp",
        "deployment_mode": "standalone",
        "name": "Sunrise Wellness Studio"
      },
      "category": "Wellness",
      "category_ids": [
        "cat_wellness"
      ],
      "duration_minutes": 60,
      "pricing": {
        "model": "fixed",
        "amount": 12000,
        "currency": "USD"
      },
      "location": {
        "address": "123 Main St, New York, NY 10001",
        "coordinates": {
          "lat": 40.7484,
          "lng": -73.9967
        }
      },
      "timezone": "America/New_York",
      "last_indexed_at": "2026-03-14T08:00:00Z",
      "availability_hint": {
        "summary": "Good availability this week, especially Tuesday and Wednesday afternoons.",
        "generated_at": "2026-03-14T07:00:00Z",
        "valid_until": "2026-03-15T07:00:00Z",
        "next_available_date": "2026-03-15",
        "slot_bitmaps": [
          {
            "duration": "PT60M",
            "starts_at": "2026-03-14T09:00:00-04:00",
            "start_interval": "PT30M",
            "slot_count": 17,
            "encoding": "roaring32-portable-base64",
            "bitmap": "OjAAAAEAAAAAAAcAEAAAAAAAAQACAAYACgAOAA8AEAA="
          }
        ]
      },
      "rank_signals": {
        "relevance": 0.78,
        "coverage": null,
        "density": 0.47,
        "soonness": 0.92,
        "hint_usable": true
      }
    },
    {
      "service_id": "svc_massage_90",
      "service_name": "Therapeutic Deep Tissue - 90 min",
      "business": {
        "id": "reg_serenity_002",
        "profile_url": "https://serenityspa.example.com/.well-known/usp",
        "deployment_mode": "standalone",
        "name": "Serenity Spa & Massage"
      },
      "category": "Wellness",
      "category_ids": [
        "cat_wellness"
      ],
      "duration_minutes": 90,
      "pricing": {
        "model": "variable",
        "currency": "USD",
        "price_range": {
          "min": 15000,
          "max": 22000
        }
      },
      "location": {
        "address": "456 Oak Ave, New York, NY 10002",
        "coordinates": {
          "lat": 40.7521,
          "lng": -73.9812
        }
      },
      "timezone": "America/New_York",
      "last_indexed_at": "2026-03-14T07:30:00Z",
      "rank_signals": {
        "relevance": 0.78,
        "coverage": null,
        "density": null,
        "soonness": null,
        "hint_usable": false
      }
    }
  ],
  "pagination": {
    "cursor": "cursor_svc_xyz",
    "has_more": true
  }
}
```

The `query` field performs a full-text search across service names, descriptions,
and categories.

`ServiceSearchResult.category` is display text projected from the catalog
service's primary `categories[]` entry. Pick order: primary `name`, else primary
`value`, else primary `id`, else the first entry's `value`, else the service
`type`. It is not a category filter token.

Every service search result **MUST** include `category_ids`, projected from the
indexed catalog `categories[].id` values that the registry exposes for
filtering. The array **MAY** be empty when the service has no category IDs.
Every emitted ID **MUST** be accepted by the service-search `categories[]`
filter and match the same service when all other filters are unchanged.

Registries **SHOULD** index services from registered businesses by subscribing to catalog changes via feed subscriptions ([Section 3.12.2](#3122-feed-subscriptions---post-servicesfeedsubscriptions)) where the business supports them, rather than relying solely on periodic polling. For businesses that do not support feed subscriptions, registries **SHOULD** re-index at most every 24 hours. Registry search results are **non-authoritative snapshots**; platforms **MUST** fetch the business's live profile and catalog for booking-time decisions. Registries **SHOULD** include `last_indexed_at` (ISO 8601 datetime) on each service search result so platforms can assess data freshness. When the indexed catalog service includes an `availability_hint` ([Section 3.6](#36-availability-hint)), registries **SHOULD** pass it through on each `ServiceSearchResult` so agents can reason about near-term availability without an extra catalog fetch. Platforms **MUST NOT** treat the hint as authoritative or use it as a hard availability filter; it is an approximate, cached signal for ranking context and date-range scoping only.

#### 6.3.1 Filter Matching Semantics

Filters are hard constraints (yes/no). Ranking and free-text `query` scoring **MAY** differ across registries; match predicates **MUST** follow this section so federated registries return the same inclusion set for identical filters. Canonical schema descriptions (including worked examples) live in [`schemas/registry.json`](schemas/registry.json) (`PriceRangeFilter`, `DurationRangeFilter`, `RangeMatchMode`, `RegistrySearchLocation`).

**Composition**

- Distinct filter fields combine with **AND**.
- `verticals[]` and `categories[]` use **OR within the field** (match any listed value).
- Zero matches **MUST** return HTTP 200 with an empty result array (never an error for "no hits"). Requests with no real search filter **MUST** be rejected with a `validation_error` protocol error (HTTP 422 Problem Details in REST) ([Section 6.2](#62-business-search---post-registrysearch_business), [Section 6.3](#63-service-search---post-registrysearch_services)).

**Category IDs (`categories`)**

- Both registry search operations use opaque category IDs, not display labels. Matching is exact and case-sensitive.
- Business search matches against `RegistryEntry.categories`.
- Service search matches against `ServiceSearchResult.category_ids`. `ServiceSearchResult.category` is display text and **MUST NOT** be interpreted as a filter token.
- Every category ID emitted by a search result **MUST** round-trip through that operation's `categories[]` filter and match the same result when all other filters are unchanged.

**Geographic (`location`)**

- `radius_km` is kilometers.
- Businesses or services with no coordinates (virtual/phone only) **MUST** be excluded when any location filter is present, and **SHOULD** appear only when no geographic filter is applied. This rule applies to search as well as registration indexing ([Section 6.1](#61-business-registration---post-registrybusinesses)).

**Range filters (`price_range`, `duration_range`)**

Optional `match` compares service interval **S** to filter interval **F**:

| `match` | Predicate | Default |
|---------|-----------|---------|
| `overlap` | S ∩ F ≠ ∅ | **Yes** (when `match` omitted) |
| `contained` | S ⊆ F | |
| `contains` | S ⊇ F | |
| `equals` | S = F | |

Omitted bounds on F are unbounded on that side, but at least one bound **MUST** be present ([Section 6.3](#63-service-search---post-registrysearch_services)). Point intervals (min = max) are valid.

Worked duration example: service offered **30–90 min**, filter `{ min_minutes: 60, max_minutes: 60 }` → `overlap` yes, `contained` no, `contains` yes, `equals` no.

Worked price example: service **$50–$150**, filter `{ min: 8000, max: 10000 }` (minor units) → `overlap` yes, `contained` no, `contains` yes, `equals` no.

**Building S (duration)**

- Fixed duration → `[d, d]` minutes.
- Range duration → `[min, max]` minutes (ISO 8601 durations converted to minutes for comparison).
- `duration.undetermined: true` (or no indexable duration) → no duration interval; any `duration_range` filter **MUST** exclude the service; with no duration filter the service **MAY** appear.

**Building S (price) and currency**

- Matching is **within-currency only**. Registries **MUST NOT** convert via FX.
- Resolved match currency: `price_range.currency` if present; else `context.currency` if present; else registries **MUST** reject with `validation_error` (omitting both is ambiguous). When both are present and differ, `price_range.currency` is authoritative for matching; `context.currency` remains a display/ranking hint.
- `pricing.model: free` → treat as amount **0** (degenerate `[0, 0]` in the service currency). Free services match filters that include 0 under the selected `match` mode, and are excluded when `min > 0` under `overlap`/`contained`/`equals` as the intervals dictate.
- Fixed amount → `[amount, amount]`. Variable / hourly / per_person with published `price_range` → that interval. Services with no indexable price interval **MUST** be excluded when a `price_range` filter is present.

#### 6.3.2 Availability Ranking Context and Response Signals

A platform or agent **MAY** convert a buyer's preferred start time or time ranges into `desired_service_time_ranges` on `POST /registry/search_services`. This field is ranking context. It is **not** a hard filter. It does **not** satisfy the requirement that a search request contain at least one search filter (`location`, `verticals`, `categories`, `query`, `price_range`, or `duration_range`). A request that contains only `desired_service_time_ranges`, `prefer_sooner_availability_slots`, `pagination`, and/or `context` **MUST** be rejected with a `validation_error` protocol error ([Section 6.3](#63-service-search---post-registrysearch_services)).

**Availability ranking is optional.** A registry **MAY** ignore `desired_service_time_ranges` and `prefer_sooner_availability_slots`. A registry that ignores them **MUST** still accept the request, **MUST NOT** treat them as filters, and omits `rank_signals` from its results. A client **MUST NOT** assume that sending time preferences caused availability ranking; omitted `rank_signals` means none was applied.

The request **MAY** include `prefer_sooner_availability_slots`, a boolean whose default is `true`. When a registry applies availability ranking and the value is true, earlier acceptable available starts rank above later acceptable starts within the availability signal. When false, time direction contributes no ranking preference. A preference for a future period **MUST** be expressed with `desired_service_time_ranges`, not by interpreting `false` as "later is better."

**Request shapes.** Each element of `desired_service_time_ranges` **MUST** be exactly one of the following shapes. JSON has no infinity sentinel, and `null` as "this is a moment" is ambiguous, so the three cases are distinct objects:

```json
{ "at": "2026-03-14T10:00:00-04:00" }
```

```json
{ "start": "2026-03-14T10:00:00-04:00", "end": "2026-03-14T11:30:00-04:00" }
```

```json
{ "start": "2026-03-14T16:00:00-04:00" }
```

- `at` is a moment: the first candidate start at or after that instant.
- `start` and `end` is a bounded range. Both bounds are inclusive. `end` is the latest acceptable **start**, not the latest acceptable occupancy.
- `start` alone is open-ended: every candidate start at or after that instant, bounded by what the service actually published.

All bounds are instants (RFC 3339). Equal instants with different offsets **MUST** compare equal. Agents **SHOULD** express a strict latest acceptable start as a bounded range rather than a moment, because a moment resolves to the next candidate start and can therefore fall after the buyer's limit. Agents **SHOULD** normalize date-only intents in the service timezone. An open-ended preference **MUST NOT** be read as a claim of availability beyond the horizon a producer published.

**Observable guarantees (normative).** USP does not standardize how a registry derives an availability ranking key. Projection details, formulas, horizons, weights, duration selection, and score composition are registry-specific. The following properties are observable to clients and **MUST** hold in any conforming registry:

- Availability data is non-authoritative ranking context only. A hint that is missing, summary-only, expired, malformed, internally inconsistent, or non-overlapping **MUST NOT** remove a hit that hard-filter recall admitted, and **MUST NOT** be used as a hard time filter. Platforms **MUST** confirm live availability ([Section 4](#4-availability)) before claiming that a time can or cannot be booked.
- Unusable or absent availability data is neutral, never favorable. Registries **MUST NOT** convert unknown availability into maximum soonness or into an earliest-opening claim, and **MUST NOT** parse a missing or empty `next_available_date` as epoch 0.
- Freshness decides usability, not quality. A hint is usable before a producer-declared `valid_until`, or under a registry-documented fallback validity policy when `valid_until` is absent. While a hint remains usable, its `generated_at` age **MUST NOT** continuously decay its availability contribution or the hit's final rank.
- Availability is applied after hard-filter recall as a bounded secondary signal, and baseline relevance (text, geography, and other registry-specific signals) **MUST** remain dominant. Registries **MUST NOT** order results by raw counts of hinted openings, because raw counts reward a longer published horizon, a finer `start_interval`, or more duration variants without proving a better buyer match.
- Ranking **MUST** run before pagination. The scoring instant and the index snapshot **MUST** be frozen for a cursor sequence, so later pages are not rescored, and remaining ties **MUST** break deterministically, for example by ascending `service_id`.
- A registry that advertises availability ranking **SHOULD** document its availability inputs, its normalization ranges, the maximum contribution availability can make relative to baseline relevance, and its refresh cadence. A registry **SHOULD NOT** advertise availability ranking unless it actually refreshes hints inside their validity policy; the conforming alternative is neutral availability ranking, not ranking from stale snapshots.

**Rank signals on each result (normative).** `rank_signals` reports what the registry concluded about a hit so an agent can inspect it, or re-order **the returned page** when its policy differs from the registry default. It is not a substitute for a new search with different `desired_service_time_ranges` or `prefer_sooner_availability_slots`.

When a registry applies availability ranking, every `ServiceSearchResult` in that response **MUST** include `rank_signals`, including hits with no hint and hits with a summary-only hint. The presence of `desired_service_time_ranges` or `prefer_sooner_availability_slots` in the request does not by itself require `rank_signals`. When `rank_signals` is present it **MUST** contain all five members:

| Field | Type | Meaning |
| --- | --- | --- |
| `relevance` | number in `[0, 1]` | How well this hit matches the request **apart from availability**: text `query`, categories, geography, and other registry relevance. Higher means a closer topical or location match. The scale is registry-specific. Compare values only among hits in this same response. |
| `coverage` | number in `[0, 1]` or `null` | When `desired_service_time_ranges` is present: how much of the buyer's requested time has a hinted opening. `1` means the requested time is fully covered by hinted openings. `0` means the requested time was represented in the structured snapshot and no opening overlapped it. `null` means coverage was not computed: no time preference was sent, no usable structured hint, or the requested time falls outside what the service published. Comparable only within one vertical and within one entry's grid. |
| `density` | number in `[0, 1]` or `null` | How packed the published start-time ruler is with openings, ignoring when those openings fall. `1` means every represented candidate start is open. `0` means the grid was sampled and is known empty. `null` means density is unknown because there is no usable structured hint. Density is not "sooner is better" and is not "matches Thursday afternoon." It is a fraction of that entry's own `slot_count`, so it is comparable only within one vertical and within one entry's grid. |
| `soonness` | number in `[0, 1]` or `null` | How soon the earliest **acceptable** opening is, relative to the request anchor and the registry's documented horizon. `1` means that opening is at the anchor (now, or the start of the requested window). `0` means there is no acceptable opening inside the horizon. `null` means soonness is unknown because there is no usable structured hint. This field is still populated when `prefer_sooner_availability_slots` is `false`, so an agent can apply soonness even if the registry did not. Comparable only within one vertical and within one entry's grid. |
| `hint_usable` | boolean | Whether this hit's `availability_hint` was trusted enough to contribute availability ranking. `true` means the non-null availability numbers come from a structured snapshot inside producer-declared or registry-documented validity. `false` means the registry treated availability as unknown for ranking: omitted hint, summary-only hint, expired snapshot, malformed bitmap, or invariant failure. `false` is not "a worse service." |

`rank_signals` **MUST NOT** include a continuous freshness, age-decay, or confidence score. Snapshot recency is not a quality of the service. Agents that need expiry data **MUST** read `availability_hint.generated_at`, `availability_hint.valid_until`, and `last_indexed_at`.

Values **MUST NOT** be compared across registries, across requests, across snapshots, across scoring instants, across verticals, or across bitmap entries that do not share the same grid (`starts_at`, `start_interval`, and `slot_count`). Two numbers that look similar can reflect different horizons, different relevance engines, different snapshots, different service types, or different ruler denominators.

**Response-state semantics (normative).** An agent that sent time preferences **MUST NOT** treat a missing or summary-only hint as proof that the requested time cannot be satisfied. That state means the registry had no structured evidence; live availability remains the authority. Clients distinguish the following states:

| Response state | Meaning | Required client handling |
| --- | --- | --- |
| `rank_signals` omitted | The registry did not apply availability ranking on this response. | Do not infer anything about availability from the response ordering. |
| `hint_usable: false`, with `coverage`, `density`, and `soonness` all `null` | Unknown. Covers an omitted hint, a summary-only hint, an expired or malformed structured hint, and an invariant failure. | Keep the hit. **MUST NOT** be treated as unavailable, and **MUST NOT** be treated as maximum soonness or as a failed time match. |
| `hint_usable: true` and `coverage: null` | Coverage was not computed even though the snapshot was usable: no time preference was sent, or the requested time falls outside what this service published. `density` and `soonness` **MAY** still be populated. | Do not read this as a time match or a time mismatch. |
| `hint_usable: true` and `coverage: 0` | Known non-overlap on this registry's structured snapshot. | Still not a hard exclusion. Confirm with live availability before telling a user the time cannot be booked. |
| `hint_usable: true` and `coverage` in `(0, 1]` | Structured evidence that the requested time overlaps hinted openings. | Still confirm with live availability before booking. |
| Mixed states within one page | Some hits had usable structured evidence and others did not. | Time preferences remain ranking context only; comparing a known value against a `null` is not a ranking or exclusion decision. |

`null` means unknown. `0` means known empty or known non-overlap. Agents **MUST NOT** collapse those states when re-sorting. `summary` **MAY** inform conversation with a user; it **MUST NOT** be turned into `coverage`, `density`, or `soonness`.

Agents **MAY** re-sort the current `services[]` array using any function of these fields, for example density-first or coverage-only. They **SHOULD** keep `hint_usable: false` hits in the list and **SHOULD NOT** drop them. They **MUST NOT** assume that re-sorting page 1 produces the globally best N hits, because later pages were selected under the registry's original order. A different global policy requires a new search, not a client-side shuffle of one page.

### 6.4 Get Registration - `GET /registry/businesses/{id}`

Returns the full registration record for a previously registered business.

> **JSON Schema:** [/$defs/RegistryEntry](schemas/registry.json) · **REST:** [openapi/usp-rest.json](openapi/usp-rest.json) (`GET /registry/businesses/{id}`) · **MCP:** [openrpc/usp-mcp.json](openrpc/usp-mcp.json) (`usp_registry_get`)

| Parameter | Type   | Location | Description                          |
|-----------|--------|----------|--------------------------------------|
| `id`      | string | path     | Registration identifier (`reg_*`). |

The response body matches the `registration` object in [Section 6.1](#61-business-registration---post-registrybusinesses), wrapped in the standard `usp` envelope. If no registration exists for `id`, the registry **MUST** return `404 Not Found` with Problem Details ([Section 9.1](#91-rest-binding)).

### 6.5 Update Registration - `PUT /registry/businesses/{id}`

Updates an existing registration. The request body is the same as [Section 6.1](#61-business-registration---post-registrybusinesses) (registration fields only; the path supplies `id`).

> **JSON Schema:** Request — [/$defs/RegistrationRequest](schemas/registry.json) · Response — [/$defs/RegistryEntry](schemas/registry.json) · **REST:** [openapi/usp-rest.json](openapi/usp-rest.json) (`PUT /registry/businesses/{id}`) · **MCP:** [openrpc/usp-mcp.json](openrpc/usp-mcp.json) (`usp_registry_update`)

The registry **MUST** re-validate that `profile_url` is reachable and returns a valid profile when `profile_url` or `deployment_mode` changes. Successful responses return HTTP 200 with the updated `registration` object.

### 6.6 Delete Registration - `DELETE /registry/businesses/{id}`

Removes a business from the registry.

> **REST:** [openapi/usp-rest.json](openapi/usp-rest.json) (`DELETE /registry/businesses/{id}`) · **MCP:** [openrpc/usp-mcp.json](openrpc/usp-mcp.json) (`usp_registry_delete`)

| Parameter | Type   | Location | Description                          |
|-----------|--------|----------|--------------------------------------|
| `id`      | string | path     | Registration identifier (`reg_*`). |

On success the registry **MUST** return `204 No Content`. Registries **SHOULD** remove cached service metadata for the deleted business.

### 6.7 Registry Governance

Registries are **independent** from USP-enabled businesses and from deployment
mode. Multiple registries **MAY** coexist (federated model). A business **MAY**
register with multiple registries. Registries **SHOULD** periodically validate
that registered businesses still serve a valid profile at their declared
`profile_url`.

## 7. UCP-Native Mode

This section defines the deployment mode for platforms that already support
the [Universal Commerce Protocol (UCP)][UCP]. In UCP-Native Mode, USP scheduling
capabilities register directly in the UCP profile, giving agents a single
profile-discovery endpoint for everything. Paid bookings use UCP's atomic checkout.

### 7.1 Overview and When to Use

Use UCP-Native Mode when:

- Your platform already supports UCP for commerce
- You want single-endpoint profile discovery via `/.well-known/ucp`
- You want atomic payment-plus-booking confirmation (no two-phase
  `confirm-payment`)
- You want to inherit UCP's infrastructure (negotiation, versioning, error
  model, security)

In this mode, there is no `/.well-known/usp` profile. All capabilities -
shopping, services, scheduling - are registered in the UCP profile. The
scheduling domain ([Sections 3-5](#3-service-catalog)) works identically; only
the profile discovery and payment paths differ from Standalone Mode.

Paid checkout uses UCP `payment_handlers` on the same profile and on checkout
responses, per the [UCP payment architecture](https://ucp.dev/latest/specification/overview/#payment-architecture)
(not the Standalone `checkout_systems` field used at profile discovery in [Section 8.2](#82-business-profile-well-knownusp)).

### 7.2 Profile Registration in /.well-known/ucp

Businesses register USP scheduling capabilities in their UCP profile alongside
other UCP capabilities.

**Scope of this requirement.** USP defines conformance for the capability
namespaces it owns. It does **not** define what makes a UCP profile valid as a
whole; that is UCP's to specify, and a future UCP release may change it.
Accordingly the requirement below is scoped to USP-declared entries, and USP
states only a *processing* rule for entries owned by other specifications.

Every entry under `ucp.capabilities` whose key is in the
`dev.usp-protocol.services.*` namespace, and every entry under `ucp.services`
whose key is `dev.usp-protocol.services`, **MUST** include `version` and **MUST**
include `spec` and `schema` URLs identifying the capability's specification and
JSON Schema. A USP entry that omits any of the three is **malformed** and
**MUST** be rejected per the per-entry rule in
[Section 2.5](#25-namespace-governance). Rejecting a malformed USP entry
**MUST NOT** cause the consumer to reject the profile as a whole, and **MUST
NOT** cause it to reject entries in namespaces USP does not own.

For entries in namespaces USP does not own, including `dev.ucp.*`, the owning
specification is normative as to what that entry must contain. A USP consumer
**MUST NOT** treat such an entry as malformed merely because it lacks `spec` or
`schema`. Where USP depends on another specification's capability, it depends on
the capability being *present and usable*, not on any particular metadata: a
consumer that cannot resolve `dev.ucp.shopping.checkout` well enough to run a
checkout **MUST** fail closed for checkout-backed services
([Section 2.2.1](#221-commerce-modes)) rather than attempt a booking it cannot
collect payment for, and **MAY** still book checkout-free services from the same
profile.

A discovery registry ([Section 6](#6-discovery-registry-optional)) **MAY** warn
when these URLs are unreachable. Booking-time capability negotiation **SHOULD**
reject USP capability entries missing this metadata.

An example profile:

```json
{
  "ucp": {
    "version": "2026-08-25",
    "services": {
      "dev.ucp.shopping": [
        {
          "version": "2026-08-25",
          "spec": "https://ucp.dev/latest/specification/overview/",
          "transport": "rest",
          "endpoint": "https://business.example.com/ucp/v1",
          "schema": "https://ucp.dev/latest/services/shopping/rest.openapi.json"
        }
      ],
      "dev.usp-protocol.services": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification",
          "transport": "rest",
          "endpoint": "https://business.example.com/usp/v1",
          "schema": "https://usp-protocol.dev/schemas/openapi/usp-rest.json",
          "config": {
            "authorization": {
              "privileged_operations_require_authentication": true,
              "accepted_mechanisms": [
                "http_message_signature",
                "booking_scoped_credential"
              ]
            }
          }
        }
      ]
    },
    "capabilities": {
      "dev.ucp.shopping.checkout": [
        {
          "version": "2026-08-25",
          "spec": "https://ucp.dev/latest/specification/shopping/checkout/",
          "schema": "https://ucp.dev/latest/schemas/shopping/checkout.json"
        }
      ],
      "dev.ucp.shopping.order": [
        {
          "version": "2026-08-25",
          "spec": "https://ucp.dev/latest/specification/shopping/order",
          "schema": "https://ucp.dev/latest/schemas/shopping/order.json"
        }
      ],
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#3-service-catalog",
          "schema": "https://usp-protocol.dev/schemas/services/catalog.json"
        }
      ],
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20",
          "holds": true,
          "spec": "https://usp-protocol.dev/specification#4-availability",
          "schema": "https://usp-protocol.dev/schemas/services/availability.json"
        }
      ],
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#5-booking-lifecycle",
          "schema": "https://usp-protocol.dev/schemas/services/booking.json"
        }
      ],
      "dev.usp-protocol.services.paid_bookings": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#7-ucp-native-mode",
          "schema": "https://usp-protocol.dev/schemas/services/paid_bookings.json",
          "extends": "dev.ucp.shopping.checkout"
        }
      ],
      "dev.ucp.common.payment.terms": [
        {
          "version": "2026-08-25",
          "extends": ["dev.ucp.shopping.checkout", "dev.ucp.shopping.order"],
          "spec": "https://ucp.dev/latest/specification/payment/extensions/terms/",
          "schema": "https://ucp.dev/2026-08-25/schemas/common/payment_terms.json"
        }
      ],
      "dev.usp-protocol.services.pay_at_service": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#pay-at-service-settlement-extension",
          "schema": "https://usp-protocol.dev/schemas/services/pay_at_service.json",
          "extends": "dev.ucp.shopping.checkout"
        }
      ]
    },
    "payment_handlers": {
      "com.stripe.payments": [
        {
          "id": "stripe_payments",
          "version": "2026-06-25",
          "spec": "https://docs.stripe.com/agentic-commerce/ucp/stripe-payments-handler",
          "schema": "https://ucp.stripe.com/payments/2026-06-25/schema.json",
          "available_instruments": [
            {
              "type": "link",
              "config": {
                "network_id": "profile_demo_not_for_production"
              }
            }
          ],
          "config": {
            "environment": "sandbox",
            "merchant_id": "acct_demo_not_for_production",
            "publishable_key": "pk_test_demo_not_for_production"
          }
        }
      ]
    },
    "business": {
      "name": "Sunrise Wellness Studio",
      "timezone": "America/New_York",
      "currency": "USD"
    }
  }
}
```

**Conditional entries.** `dev.ucp.common.payment.terms` and
`dev.usp-protocol.services.pay_at_service` are shown above because this business
offers every payment timing. They are required only for the timings named in
[Section 7.6.1](#761-payment-timings-other-than-at_booking): a business whose
services are all `at_booking` or free omits both, and a business that offers
`deposit_required` but not `at_service` declares only the first.

**Free-service-only profile:** Businesses offering only free services omit
`dev.ucp.shopping.checkout` and `dev.usp-protocol.services.paid_bookings`:

```json
{
  "ucp": {
    "version": "2026-08-25",
    "services": {
      "dev.usp-protocol.services": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification",
          "transport": "rest",
          "endpoint": "https://business.example.com/usp/v1",
          "schema": "https://usp-protocol.dev/schemas/openapi/usp-rest.json",
          "config": {
            "authorization": {
              "privileged_operations_require_authentication": true,
              "accepted_mechanisms": ["http_message_signature"]
            }
          }
        }
      ]
    },
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#3-service-catalog",
          "schema": "https://usp-protocol.dev/schemas/services/catalog.json"
        }
      ],
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#4-availability",
          "schema": "https://usp-protocol.dev/schemas/services/availability.json"
        }
      ],
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#5-booking-lifecycle",
          "schema": "https://usp-protocol.dev/schemas/services/booking.json"
        }
      ]
    },
    "business": {
      "name": "Sunrise Wellness Studio",
      "timezone": "America/New_York",
      "currency": "USD"
    }
  }
}
```

**Mixed product and service checkout:** A single UCP checkout session contains
exactly one `booking` object (this extension). The checkout **MAY** include
additional product-only `line_items` (UCP shopping) alongside the line item that
corresponds to the booked service. The service line item in `line_items` **MUST**
match `booking.service_id`. This supports mixed carts (e.g., retail product plus
a scheduled service). See [`schemas/paid_bookings.json`](schemas/paid_bookings.json)
and [UCP checkout `line_items`](https://ucp.dev/latest/specification/shopping/checkout/#line-item).

### 7.3 Inherited Infrastructure

In UCP-Native Mode, the following infrastructure is inherited from UCP. USP does
not redefine these concerns:

| Concern                | Provided By                        | UCP Reference             |
|------------------------|------------------------------------|---------------------------|
| Discovery              | `/.well-known/ucp`                 | UCP Profile Specification |
| Capability Negotiation | UCP negotiation protocol           | UCP Negotiation           |
| Versioning             | UCP version format and negotiation | UCP Versioning            |
| Error Model            | UCP error handling + RFC 9457      | UCP Error Handling        |
| Idempotency            | UCP idempotency key support        | UCP Idempotency           |
| Webhook Signing        | UCP webhook infrastructure         | UCP Webhooks              |
| Identity Linking       | UCP identity linking               | UCP Identity              |
| Buyer Consent          | UCP consent mechanism              | UCP Consent               |
| Transport Security     | UCP TLS requirements               | UCP Security              |
| Authentication (transport mechanics) | UCP OAuth 2.0 / signature support | UCP Auth |
| Rate Limiting          | UCP rate limiting framework        | UCP Rate Limiting         |

> **Reading guidance:** In UCP-Native Mode, read Sections 9.1-9.5 and 10.1 for
> USP-specific details (error codes, method mappings, webhook payload schemas).
> **Skip [Sections 9.6](#96-transport-infrastructure-for-standalone-mode)
> and [10.2](#102-security-infrastructure-for-standalone-mode)** — these are
> infrastructure requirements for Standalone Mode that UCP already provides.
>
> **Do not skip [Section 10.1.6](#1016-platform-authentication-for-privileged-operations).**
> UCP inherits transport mechanics (how a token or signature is carried), but
> USP's requirement that privileged operations **MUST** be authenticated is a
> USP-level floor layered on top of UCP, not something UCP-Native Mode
> supplies on its own; UCP's own posture on platform authentication is
> optional (`SHOULD`). Section 10.1.6 applies to UCP-Native checkout and
> booking-extension operations exactly as it does to Standalone Mode.
>
> In UCP-Native Mode the policy required by Section 10.1.6 is published as
> `config.authorization` on the `dev.usp-protocol.services` service binding in
> `/.well-known/ucp` ([Section 7.2](#72-profile-registration-in-well-knownucp)),
> **not** as a top-level member of the UCP profile: USP declares only under its
> own `dev.usp-protocol.*` namespace authority
> ([Section 2.5](#25-namespace-governance)), and `config` is the member [UCP]
> reserves for entity-specific settings.
> Key publication and request signing likewise reuse UCP's own key array and
> covered components ([Section 9.1.4](#914-request-signing)), so a UCP-Native
> business adds a policy declaration rather than any new UCP-facing surface.
>
> That single declaration is what authorises privileged operations on the UCP
> endpoints too — a booking created through `POST /checkout-sessions` included.
> The UCP bindings carry no USP policy of their own and **MUST NOT**; see
> [Section 10.1.6](#1016-platform-authentication-for-privileged-operations).

### 7.4 Paid Bookings Extension Schema

> **JSON Schema:** [schemas/paid_bookings.json](schemas/paid_bookings.json)

**Capability:** `dev.usp-protocol.services.paid_bookings` (extends
`dev.ucp.shopping.checkout`)

The paid bookings extension adds a `booking` object to the UCP checkout. This
object carries the scheduling context - the slot, service, hold, resources, and
booking status - as a first-class, schema-validated extension field.

The extension schema uses `allOf` composition with `$defs` keyed by
`dev.ucp.shopping.checkout`, consistent with UCP's schema composition model.
See [`schemas/paid_bookings.json`](schemas/paid_bookings.json).

That same composition is how a checkout response carries an issued
`booking_scoped_credential` in UCP-Native Mode, as a **sibling of `booking`**
([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)). Two
points about that placement are deliberate. It is not a member of `booking`,
because `BookingContext` is scheduling data that platforms persist and
re-display, and a credential must never flow there. And it is not an invented
member of the [UCP] checkout root either: it is declared inside USP's own
registered extension, by the same mechanism that already contributes `booking`,
so it needs no governance rule beyond the one this extension already relies on.

**The `create_checkout` request with the paid bookings extension:**

```json
{
  "line_items": [
    {
      "id": "li_1",
      "item": {
        "id": "svc_massage_001",
        "title": "Deep Tissue Massage",
        "price": 12000
      },
      "quantity": 1
    }
  ],
  "currency": "USD",
  "buyer": {
    "email": "alice@example.com",
    "first_name": "Alice",
    "last_name": "Williams"
  },
  "booking": {
    "service_id": "svc_massage_001",
    "service_type": "appointment",
    "slot": {
      "id": "slot_20260316_1400",
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00",
      "duration": "PT60M"
    },
    "hold_id": "hold_xyz789",
    "resources": [
      {
        "id": "staff_jane",
        "type": "staff",
        "name": "Jane Smith"
      }
    ],
    "party_size": 1,
    "confirmation_mode": "auto",
    "notes": "First time visit"
  }
}
```

**The checkout response with the paid bookings extension:**

```json
{
  "ucp": {
    "version": "2026-08-25",
    "capabilities": {
      "dev.ucp.shopping.checkout": [
        {
          "version": "2026-08-25",
          "spec": "https://ucp.dev/latest/specification/shopping/checkout/",
          "schema": "https://ucp.dev/latest/schemas/shopping/checkout.json"
        }
      ],
      "dev.usp-protocol.services.paid_bookings": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#7-ucp-native-mode",
          "schema": "https://usp-protocol.dev/schemas/services/paid_bookings.json",
          "extends": "dev.ucp.shopping.checkout"
        }
      ]
    },
    "payment_handlers": {
      "com.stripe.payments": [
        {
          "id": "stripe_payments",
          "version": "2026-06-25",
          "spec": "https://docs.stripe.com/agentic-commerce/ucp/stripe-payments-handler",
          "schema": "https://ucp.stripe.com/payments/2026-06-25/schema.json",
          "available_instruments": [
            {
              "type": "link",
              "config": {
                "network_id": "profile_demo_not_for_production"
              }
            }
          ],
          "config": {
            "environment": "sandbox",
            "merchant_id": "acct_demo_not_for_production"
          }
        }
      ]
    }
  },
  "id": "chk_abc123",
  "status": "ready_for_complete",
  "line_items": [
    {
      "id": "li_1",
      "item": {
        "id": "svc_massage_001",
        "title": "Deep Tissue Massage",
        "price": 12000
      },
      "quantity": 1
    }
  ],
  "links": [
    {
      "type": "cancellation_policy",
      "url": "https://business.example.com/cancellation-policy"
    },
    {
      "type": "terms_of_service",
      "url": "https://business.example.com/terms"
    }
  ],
  "booking": {
    "booking_id": "bkg_456def",
    "service_id": "svc_massage_001",
    "service_type": "appointment",
    "slot": {
      "id": "slot_20260316_1400",
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00",
      "duration": "PT60M"
    },
    "hold_id": "hold_xyz789",
    "resources": [
      {
        "id": "staff_jane",
        "type": "staff",
        "name": "Jane Smith"
      }
    ],
    "booking_status": "pending",
    "confirmation_mode": "auto"
  },
  "totals": [
    { "type": "subtotal", "amount": 12000 },
    { "type": "total", "amount": 12000 }
  ]
}
```

#### Payment handlers and instruments (UCP)

UCP-Native paid bookings reuse UCP `payment_handlers` as defined in the
[UCP payment architecture](https://ucp.dev/latest/specification/overview/#payment-architecture).

**Wire shape:** `ucp.payment_handlers` is an object whose property names are
**reverse-domain handler identifiers**. Each property value is an
**array** of **handler instance** objects. Each instance **MUST** include an `id`
(string) and `version` (string), and **MAY** include `spec`, `schema`, `config`,
and `available_instruments` as required by that handler's specification.
Processor-specific identifiers, instrument types, config fields, and credential
types are defined by the handler specification in use. The examples in this
section illustrate one published handler; they are not additional USP
requirements.

**Profile vs checkout:** The business UCP profile **MAY** include
`payment_handlers` so platforms can discover integrations early. At payment
time, **`create_checkout` and `get_checkout` responses are authoritative:** the
business intersects platform capability, cart context, and its own policies,
then returns resolved handler instances and `available_instruments` for that
checkout. Platforms **MUST** treat `available_instruments` on the **checkout
response** as authoritative when present and **MUST** acquire credentials only
for instruments the checkout allows. Profile `payment_handlers` alone **MUST
NOT** override or replace checkout-time `available_instruments` resolution.
When a handler's specification places acquisition inputs on an instrument
`config` object, platforms **MUST** read those inputs from the checkout
`available_instruments` entry, not from profile-only handler `config`.

**`complete_checkout`:** The request body follows UCP [Complete Checkout](https://ucp.dev/latest/specification/shopping/checkout/#complete-checkout).
Each object in `payment.instruments[]` includes a `handler_id` that **MUST**
equal the `id` of one of the handler **instances** returned on the checkout the
platform is completing (the same checkout object from `create_checkout` or the
latest `get_checkout`), not the reverse-domain key under `payment_handlers`.
Credential `type` and token fields **MUST** match the selected instrument as
defined by that handler's specification.

The `totals` field follows the [UCP Total](https://ucp.dev/latest/specification/shopping/checkout/#total)
shape and [UCP checkout](https://ucp.dev/latest/schemas/shopping/checkout.json) schema.
The `links` array follows the [Link](https://ucp.dev/latest/specification/shopping/checkout/#link)
type; see [Well-Known Link Types](https://ucp.dev/latest/specification/shopping/checkout/#well-known-link-types).

**Price consistency:** `line_items[].item.price` **MUST** match the service's
current catalog price from [Section 3](#3-service-catalog). If the business
detects a mismatch at `create_checkout` or `update_checkout`, it **MUST** return
a business outcome message with code `price_mismatch` and severity `recoverable`
([Section 9.4](#94-error-code-mapping)).

**Booking object fields within checkout:**

| Field               | Type            | Required                | Description                                                                            |
|---------------------|-----------------|-------------------------|----------------------------------------------------------------------------------------|
| `booking_id`        | string          | **Yes** (response only) | Unique booking identifier, generated by the business when the checkout is created.     |
| `service_id`        | string          | **Yes**                 | The service being booked.                                                              |
| `service_type`      | string          | **Yes**                 | The service vertical (e.g., `appointment`, `group`, `reservation`, `rental`).          |
| `slot`              | object          | **Yes**                 | `{id, start, end, duration}` - the booked time slot.                                   |
| `hold_id`           | string          | No                      | The hold ID if a slot was held.                                                        |
| `resources`         | Array\[object\] | No                      | `{id, type, name}` - requested resources.                                              |
| `party_size`        | integer         | No                      | Number of participants. Default: 1.                                                    |
| `confirmation_mode` | string          | No                      | `auto` or `manual`.                                                                    |
| `booking_status`    | string          | **Yes** (response only, when `booking` is present) | Checkout-scoped status: `pending`, `confirmed`, or `canceled`. Derived from the UCP checkout status per [Section 7.5](#75-checkout-flow-and-atomicity-guarantee). Not the same as full [`Booking.status`](#51-booking-status-lifecycle). Required when the checkout response includes the `booking` object; the business **MAY** omit `booking` entirely after `cancel_checkout` (see [Section 7.5](#75-checkout-flow-and-atomicity-guarantee)). |
| `actions`           | Array\[Action\] | No                      | Non-payment actions (e.g., waiver). **MAY** appear when [`create_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#create-checkout) requires buyer steps before payment. Payment is via UCP only. See [Section 5.2](#52-booking-schema). |
| `notes`             | string          | No                      | Buyer-provided special requests.                                                       |
| `delivery_address`  | DeliveryAddress | Conditional             | The buyer's service delivery address. **MUST** be present when the service's `channel.type` is `at_buyer_location` ([Section 3.3](#33-service-schema)). **MAY** be present for other channels. Same shape as [`Booking.delivery_address`](#52-booking-schema), so a UCP-Native checkout carries what a Standalone `create_booking` carries. |
| `recipient`         | object          | No                      | `{first_name, last_name, email, phone_number}` - the person receiving the service when that is not the buyer. When absent, the buyer is the recipient. |
| `booking_question_submissions` | Array\[BookingQuestionSubmission\] | No | Request-side. Booking questions extension answers ([Section 11.4.5](#1145-request-submission)). Resent in full on every Update Checkout. |
| `booking_question_assessment_token` | string | Conditional | Request-side. Assessment token from an eligible preflight check; **REQUIRED** when the service has an applicable required preflight set ([Section 11.4.4](#1144-preflight-eligibility-check)). |
| `booking_question_state` | Array\[BookingQuestionState\] | No | Response-only. Booking questions extension set state for this checkout ([Section 11.4.6](#1146-booking-question-state)). |

### 7.5 Checkout Flow and Atomicity Guarantee

**`BookingContext.booking_status` vs `Booking.status`:** The `booking_status`
field inside the checkout's `booking` object ([Section 7.4](#74-paid-bookings-extension-schema),
[`schemas/paid_bookings.json`](schemas/paid_bookings.json)) is a **checkout-scoped**
summary with values `pending`, `confirmed`, or `canceled`. It is **not** the same
as the full [`Booking.status`](#51-booking-status-lifecycle) lifecycle in
[Section 5.1](#51-booking-status-lifecycle) (`pending`, `requires_action`,
`confirmed`, `in_progress`, `completed`, `no_show`, `canceled`). Non-payment
actions are represented by the `actions` array on the booking context; the
protocol **SHOULD** resolve them before payment ([step 5](#75-checkout-flow-and-atomicity-guarantee) and
[`actions_pending`](#94-error-code-mapping)). After checkout completes, the
retrieved booking from `GET /bookings/{booking_id}` uses the full Section 5.1
lifecycle.

**Derivation from UCP checkout status:** `BookingContext.booking_status` is
derived from the UCP checkout `status` (see [UCP Checkout Status Lifecycle](https://ucp.dev/latest/specification/shopping/checkout/#checkout-status-lifecycle)
and [UCP Status Values](https://ucp.dev/latest/specification/shopping/checkout/#status-values)):

1. When the checkout reaches **`completed`**: `booking_status` becomes `confirmed`
   when `confirmation_mode` is `auto`, or remains `pending` awaiting business
   approval when `confirmation_mode` is `manual`.
2. When the checkout reaches **`canceled`**: `booking_status` becomes `canceled`.
   This rule constrains the checkout-scoped `BookingContext.booking_status`
   summary only; it does **not** by itself change
   [`Booking.status`](#51-booking-status-lifecycle).
3. **For all other checkout statuses**: `booking_status` remains `pending`.

Only the terminal UCP checkout statuses `completed` and `canceled` change
`booking_status`; any intermediate status (current or future UCP values) maps to
`pending` under rule 3.

*Informational (non-normative): As of UCP version 2026-08-25, statuses that map to
`pending` via rule 3 include `incomplete`, `ready_for_complete`,
`requires_escalation`, and `complete_in_progress`. See [UCP Status Values](https://ucp.dev/latest/specification/shopping/checkout/#status-values)
for the authoritative list.*

When the platform detects `dev.usp-protocol.services.paid_bookings` in the business's UCP
profile, it uses this flow:

1. **[USP] Discover services** via `POST /services/list`.
2. **[USP] Query availability** via `POST /availability/query`.
3. *(If business supports holds)* **[USP] Hold the slot** via
   `POST /availability/holds`.
4. **[UCP] Create checkout** with the booking extension (including `hold_id` if
   step 3 was performed). The business validates the booking context, creates a
   pending booking, and returns the checkout with payment handlers. No separate
   `create_booking` call. The booking inside the checkout response **MAY** include
   an `actions` array with non-payment actions (e.g., a liability waiver).

   When `create_checkout` includes all required buyer, line item, and booking
   fields, the business **SHOULD** return checkout `status: ready_for_complete`
   so the platform can proceed without an extra round-trip. When required fields
   are missing or [UCP `messages`](https://ucp.dev/latest/specification/shopping/checkout/#error-handling)
   have severity `recoverable` or `requires_buyer_input`, the business **MAY**
   return `status: incomplete`; the platform **MUST** then use
   [`update_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#update-checkout)
   to supply missing data. [`get_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#get-checkout)
   **MAY** be used to poll checkout state (for example after buyer-side
   escalation completes).
5. *(If non-payment actions are present)* **[USP] Complete non-payment actions.
   ** The platform presents actions to the buyer in array order and calls the
   appropriate action-completion endpoints. Non-payment actions **SHOULD** be
   resolved before proceeding to payment (see Action Ordering below).
6. **[UCP] Acquire payment token** from the PSP using the handler instances and
   resolved `available_instruments` from the **checkout response** (see
   [Section 7.4](#74-paid-bookings-extension-schema)); profile `payment_handlers`
   are not authoritative for instrument choice when the checkout supplies
   `available_instruments`.
7. **[UCP] Complete checkout** with the payment token. The business
   atomically: (a) processes the payment with the PSP, (b) transitions
   `BookingContext.booking_status` per the derivation rules above (to `confirmed`
   when `confirmation_mode` is `auto` and no non-payment actions remain pending;
   payment collected with `booking_status` remaining `pending` when
   `confirmation_mode` is `manual`), and (c) returns the completed checkout with
   the UCP `order` object (`order.id`) and updated `booking_status` (see
   [`order.id` vs `order_id`](#orderid-vs-order_id) below).

8. **[USP] Webhook notification.** The business sends a `booking.confirmed`
   webhook (when the booking becomes confirmed) or defers it until manual
   confirmation when `confirmation_mode` is `manual`. The webhook payload
   **SHOULD** include the UCP order identifier — the checkout's `order.id` — in an
   `order_id` field alongside `booking_id` so platforms can correlate USP bookings
   with UCP orders. Webhook delivery is best-effort and asynchronous; it is **not**
   part of the atomic `complete_checkout` transaction. Platforms **SHOULD** use
   [`get_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#get-checkout)
   or `GET /bookings/{booking_id}` as the source of truth rather than relying
   solely on webhooks. See [Section 5.4.1](#541-booking-webhooks).

##### `order.id` vs `order_id`

The UCP `complete_checkout` (and `get_checkout`) response exposes the order
identifier as **`order.id`** inside the `order` object, per the
[UCP checkout response](https://ucp.dev/latest/specification/shopping/checkout/). USP
correlation — including the `booking.confirmed` webhook
([Section 5.4.1](#541-booking-webhooks)) — uses a top-level **`order_id`** field,
which **SHOULD** equal that `order.id`. Adapters bridging UCP and USP **MUST** map
between the two; agents **MUST NOT** assume a root-level `order_id` on a UCP
checkout response unless the binding documents one.

The completed UCP checkout carries the order object:

```json
"order": { "id": "ord_ucp_001" }
```

while the USP `booking.confirmed` webhook carries the aliased top-level field:

```json
"order_id": "ord_ucp_001"
```

For the full specification of `create_checkout`, `complete_checkout`, and
payment handlers, see the [UCP Specification](https://ucp.dev/latest/specification/overview/)
and [Complete Checkout](https://ucp.dev/latest/specification/shopping/checkout/#complete-checkout).

**Atomicity guarantee:** When `complete_checkout` succeeds, the business **MUST**
have atomically:

1. Processed the payment with the PSP.
2. Updated `BookingContext.booking_status` per the derivation rules: to
   `confirmed` when `confirmation_mode` is `auto` (and no non-payment actions
   remain pending), or retained `pending` with payment collected when
   `confirmation_mode` is `manual` (the business confirms the booking later via
   `POST /bookings/{booking_id}/confirm` or cancels).
3. Released the slot hold (if any).

When `confirmation_mode` is `manual`, after successful payment the business
**MUST** allow the buyer's booking to be completed or rejected via USP booking
operations; the business **SHOULD** send `booking.confirmed` upon approval.

##### Making the guarantee operable

A PSP charge and a booking write live in different systems, so a business cannot
literally commit both in one transaction. "Atomic" here is a statement about what
a platform may **observe**, not about the business's internal transaction
manager. The rules below define that observable contract and are testable from
the platform side.

**A1. Check before charge.** The business **MUST** re-validate slot availability,
hold validity, capacity, and booking-window constraints **before** initiating the
PSP charge. If any check fails, the business **MUST NOT** initiate the charge and
**MUST** return the corresponding business outcome code (`slot_unavailable`,
`hold_expired`, `capacity_exceeded`, or `booking_window_violated`) per
[Section 9.4.2](#942-business-outcome-codes). This is what makes the common
failure cheap: the buyer is not charged for a slot that is already gone.

**A2. Never leave a charge without a booking.** If the charge succeeds but the
business cannot durably record the confirmed booking, the business **MUST NOT**
return success. It **MUST** either (a) retry the booking write until it succeeds,
or (b) reverse the charge through the PSP (void or refund) and then fail the
checkout. Until one of those completes, the business **MUST NOT** report the
checkout as `completed`. A business that charges a buyer and returns a failure
without reversing the charge is non-conformant.

**A3. Failure leaves no partial state.** If `complete_checkout` returns an error,
the platform **MUST** be able to assume that, once any in-flight compensating
action from A2 has settled, the buyer has not been charged and no confirmed
booking exists. Businesses **SHOULD** complete compensation before returning the
error. When compensation is still in flight, the business **MUST** keep
`booking_status` at `pending` and **MUST NOT** report the checkout as
`completed`.

**A4. Unknown outcomes are retryable, and retries are idempotent.** A platform
whose `complete_checkout` call fails in a way that does not reveal the outcome
(connection reset, timeout, 5xx) **MUST NOT** assume failure. It **MUST** either
retry `complete_checkout` with the **same** idempotency key or call
[`get_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#get-checkout) to
learn the settled state. The business **MUST** treat a repeated
`complete_checkout` carrying an idempotency key it has already settled as a
request to return the original outcome, and **MUST NOT** charge the buyer or
create a booking a second time. A key replayed with a different request body
**MUST** be rejected with `idempotency_conflict`
([Section 9.4.3](#943-protocol-errors)). Without this rule the single most
common real failure, a timeout on the one call that moves money, is
unrecoverable.

**A5. Hold disposition on failure.** When `complete_checkout` fails, the business
**MUST NOT** release a still-valid hold, so the platform can retry or let the
buyer choose a different instrument within the hold window. The hold expires
normally per its own `expires_at`. When `complete_checkout` succeeds, the hold is
consumed per guarantee item 3 above.

**A6. Reconciliation.** Businesses **MUST** be able to resolve a charge that has
no corresponding confirmed booking, and **SHOULD** do so by refunding it. The
UCP order identifier (`order.id`, aliased as `order_id`) is the correlation key
between the payment record and the booking; see
[`order.id` vs `order_id`](#orderid-vs-order_id). A platform **MAY** surface an
unmatched charge to the buyer, but resolution is the business's responsibility
because only the business can see both sides.

> **Test vectors.** [`101-hold-expiry-during-checkout`](tests/vectors/flow/101-hold-expiry-during-checkout.json)
> works the A1 case end to end: the hold lapses between `create_checkout` and
> `complete_checkout` while the slot itself stays free.
> [`104-charge-without-booking`](tests/vectors/flow/104-charge-without-booking.json)
> works the A2 case: the PSP charge succeeds and the booking write then fails,
> which is the failure the old wording could not describe because there is no
> single transaction to roll back.
> [`105-cancel-checkout-abandoned-booking`](tests/vectors/flow/105-cancel-checkout-abandoned-booking.json)
> works the cancel-checkout invariant: after `cancel_checkout`, the USP-visible
> booking is terminal with `reason_code: checkout_abandoned`, a subsequent
> `confirm` is refused with `invalid_transition` at HTTP 200, and a later read
> returns the same `canceled_at`. Each records the permitted resolutions, the
> forbidden intermediate state, and the plausible wrong answers.

**Checkout `expires_at` and holds:** The checkout session's `expires_at`
**SHOULD** be no later than the slot hold's `expires_at` when a hold is in use,
so the checkout cannot outlive the reservation it depends on.

If the hold expires before `complete_checkout` settles, the business **MUST NOT**
process payment (guarantee A1) and **MUST** return one of two codes, chosen by
whether the underlying slot is still bookable:

| Situation after the hold lapses | Code | Why the distinction matters |
|---|---|---|
| The slot still has capacity; only the reservation lapsed | `hold_expired` | The platform can re-hold the same slot and retry without re-querying availability. |
| The slot was taken or is otherwise no longer bookable | `slot_unavailable` | The platform must return the buyer to slot selection. |

Earlier drafts required `slot_unavailable` in both cases, which told the platform
to discard a slot that was in fact still free.

**Buyer-side escalation and `continue_url`:** When the UCP checkout requires
buyer-side intervention after [`complete_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#complete-checkout)
(e.g., 3-D Secure), the response **MAY** include a [`continue_url`](https://ucp.dev/latest/specification/shopping/checkout/#continue-url);
the platform **MUST** present it to the buyer. `BookingContext.booking_status`
remains `pending` until the checkout reaches a terminal status. After the buyer
completes the external step, the platform **SHOULD** call
[`get_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#get-checkout)
to refresh state. If escalation fails or times out, the platform **MAY** call
[`cancel_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#cancel-checkout).

**Cancel checkout:** When the business processes
[`cancel_checkout`](https://ucp.dev/latest/specification/shopping/checkout/#cancel-checkout)
(see [UCP Checkout REST](https://ucp.dev/latest/specification/shopping/checkout/rest/)),
it **MUST** atomically: transition the checkout to `canceled`, and release the
slot hold if any.

On the cancel response itself, the business **MUST NOT** return
`booking_status: pending` when the checkout `status` is `canceled`. The
business **MAY** omit the `booking` object entirely; the platform already
holds the booking id from create.

This section places no requirement on [`Booking.status`](#51-booking-status-lifecycle)
for a booking that never reached `confirmed`. A business **MAY** leave such a
booking `pending`, and **SHOULD** send a `booking.canceled` webhook if it does
transition it to a terminal status.

**Non-payment actions and `complete_checkout`:** The business **MAY** reject
`complete_checkout` if non-payment actions are still pending. The rejection is
returned as a business outcome error with code `actions_pending`, indicating
which actions must be completed first. This enforces the recommended ordering
server-side.

**Action ordering rationale:** Non-payment actions may cause the buyer to decide
not to proceed. For example, a spa requires a liability waiver before a deep
tissue massage. If the buyer reads the waiver and decides they are not
comfortable with the risks, they should be able to walk away without having
already paid. Placing non-payment actions before payment ensures the buyer has
full information and has consented to all requirements before committing
financially.

#### 7.5.1 Merchant Policy Parity and Eligibility (UCP Overlay)

When a business requires the buyer to see merchant policies, mandatory notices,
or affirmative acceptance before a booking is confirmed, UCP-Native deployments
**SHOULD** rely on the [UCP checkout](https://ucp.dev/latest/specification/shopping/checkout/)
and [UCP overview](https://ucp.dev/latest/specification/overview/) mechanisms
below rather than adding parallel USP fields. Core USP defines no catalog field
for merchant-mandated checkboxes, minimum age, audience tiers, or recurring
enrollment. Business-defined questions, acknowledgments, and eligibility checks
are carried by the optional booking questions extension
([Section 11.4](#114-booking-questions-extension)), which composes with the
mechanisms below and follows the UCP `2026-08-25` Action contract exactly.

**Merchant-mandated acceptance (UCP-Native money path):**

1. Publish policy documents on checkout [`links[]`](https://ucp.dev/latest/specification/shopping/checkout/)
   (well-known types include `privacy_policy`, `terms_of_service`, and
   `refund_policy`; custom types are allowed). Service and provider
   [`links[]`](#33-service-schema) (including `waiver`) **SHOULD** be surfaced
   before the buyer commits.
2. When terms are structured, emit UCP core [`policies[]`](https://ucp.dev/latest/specification/overview/#policies)
   (open reverse-DNS `type`, human-readable `description`, optional
   `applies_to`). Custom policy types are allowed.
3. When a notice **MUST** be shown and cannot be hidden, emit a checkout warning
   with `presentation: "disclosure"` (see [UCP Warning Presentation](https://ucp.dev/latest/specification/shopping/checkout/)).
   Disclosure controls rendering only; it does not by itself collect a checkbox.
4. When the buyer must **affirmatively accept** (required checkbox, signed
   waiver, or other input the checkout API cannot collect programmatically),
   the business **MUST NOT** return checkout `status: ready_for_complete` until
   acceptance is satisfied. The business **SHOULD** use checkout
   `status: requires_escalation` with a message whose `severity` is
   `requires_buyer_review` or `requires_buyer_input`, together with a live
   [`continue_url`](https://ucp.dev/latest/specification/shopping/checkout/#continue-url),
   or an outstanding checkout [`actions`](https://ucp.dev/latest/specification/shopping/checkout/#actions)
   entry declared by an active extension. Platforms **MUST NOT** accept on the
   buyer's behalf (see [UCP checkout trusted UI](https://ucp.dev/latest/specification/shopping/checkout/)).
   When `requires_escalation` is used, `continue_url` is **REQUIRED** and the
   platform hands the buyer off; there is no in-band bypass.
5. If a platform skips a mandatory acceptance, the business **MUST** reject
   booking creation or checkout completion rather than treat the requirement as
   satisfied. A bare `accepted: true` (or any self-asserted flag) outside a
   negotiated Action contract has **no** acceptance semantics, and a business
   **MUST NOT** treat it as acceptance. An active extension **MAY** define an
   Action type whose contract lets a Platform process buyer input in a
   contract-conforming buyer-facing surface, as the booking questions buyer-input
   Action does ([Section 11.4.8](#1148-buyer-input-action)). Under such a
   contract the buyer, not the agent, supplies the response; the Platform
   submits it bound to the outstanding Action `id`; and the business's later
   response is authoritative for whether the Action is resolved. USP requires
   neither a business redirect where the negotiated contract permits platform
   processing, nor less than UCP requires where it mandates disclosure
   rendering, escalation, authoritative business confirmation, or trusted
   manual finalization.
6. Complete Checkout remains a manual buyer action through a trusted
   deterministic UI unless the negotiated `dev.ucp.common.payment.ap2_mandate`
   extension applies, independently of where any preceding Action was
   processed.

**Merchant-mandated acceptance (Standalone and free UCP-Native paths):**
When acceptance must occur before payment or before a free booking is confirmed,
the business **MAY** use booking `status: requires_action` with non-payment
entries in [`actions[]`](#52-booking-schema): a handoff Action with a
`continue_url`, or, when the booking questions extension is negotiated, a
buyer-input Action that the Platform may process under its contract
([Negotiated Extension Actions](#negotiated-extension-actions)). The checkout
finalization and AP2 rules above do not apply because there is no UCP checkout,
but the same extension-defined processing, fallback, and business-authoritative
outcome boundary does. The same fail-closed rule applies: the business **MUST
NOT** confirm the booking while a mandatory acceptance remains unsatisfied.

**Not covered by [Section 10.1.4](#1014-buyer-consent):** Buyer consent
categories (`analytics`, `marketing`, `preferences`, `sale_of_data`,
`health_data`) communicate privacy choices. They are **not** merchant-mandated
acceptance artifacts and **MUST NOT** be used as a substitute for the UCP or
USP mechanisms above.

**Eligibility (minimum age, audience, geography):**

- Core USP **does not** define catalog fields such as `min_age` or audience
  tiers. Discovery and catalog responses are not authorization to book.
- When the booking questions extension is negotiated, a business **SHOULD**
  publish eligibility rules as `purpose: eligibility` sets with
  `completion_timing: preflight` and decide them through the preflight
  eligibility check ([Section 11.4.4](#1144-preflight-eligibility-check))
  before the buyer selects a slot. For an unnegotiated platform the
  booking-time, fail-closed guidance below continues to apply.
- **Geographic availability** uses existing service and business location data
  (`locations[]`, `channel.service_area`; registry geo filters in
  [Section 6.3.1](#631-filter-matching-semantics)). The business **MUST NOT**
  confirm a booking outside the area where the service is offered.
- **Minimum age and audience restrictions** are enforced at booking or checkout
  time. The business **MAY** omit a service from catalog or registry responses
  when it already knows the buyer is ineligible. When age or membership proof is
  required, the business **SHOULD** use the same escalation path as mandatory
  acceptance (`continue_url` / `requires_action`). Platforms **MUST NOT**
  fabricate eligibility or acceptance on the buyer's behalf.

**Recurring and auto-renewing arrangements:** This version of USP covers
one-shot bookings only. [`cancel_booking`](#531-create-booking---post-bookings)
applies to a single confirmed booking. Recurring enrollment, subscription
renewal terms, and cancel-as-easy-as-enroll flows are out of scope for this
version (see [Section 11](#11-extensions) and the roadmap). Businesses that
sell auto-renewing arrangements through other channels **MUST NOT** expose them
through USP as ordinary one-shot services unless the business can honor the
same terms on the agent path.

#### 7.5.2 Agent Host Signal

UCP checkout requests carry a `signals` object: environment data that the
platform observes directly, never buyer assertions. UCP defines
`dev.ucp.buyer_ip` (the buyer's client IP address) and `dev.ucp.user_agent`.
An agent platform does not always run on the buyer's device. When it runs on a
hosted machine, the public IP address it can observe is that machine's, and
many buyers can share it. Sending that address as `dev.ucp.buyer_ip` would
misstate the buyer's IP to the business's fraud checks and dispute evidence.

USP defines one additional signal key, under its `dev.usp-protocol` namespace
([Section 2.5](#25-namespace-governance)):

| Key | Type | Description |
|-----|------|-------------|
| `dev.usp-protocol.agent_host_ip` | string | Public IPv4 or IPv6 address of the machine the agent platform runs on, as observed by that platform. |

The schema is `$defs/Signals` in
[`schemas/paid_bookings.json`](schemas/paid_bookings.json), composed into the
checkout extension.

- Platforms **SHOULD** send `dev.usp-protocol.agent_host_ip` on every UCP
  checkout create, update, and complete request for a USP booking.
- Platforms **MUST** send `dev.ucp.buyer_ip` only when its value is the IP
  address of the buyer's own device: the platform runs on that device, or the
  surface the buyer uses relays that address to the platform. A platform
  **MUST NOT** send its host's address as `dev.ucp.buyer_ip` otherwise. When the
  platform runs on the buyer's device, it sends the same address in both keys.
- Businesses **MUST NOT** treat `dev.usp-protocol.agent_host_ip` as the buyer's
  IP address, in fraud scoring or in dispute evidence. Businesses **MAY** use it
  to rate-limit or detect abuse from an agent host.
- `dev.usp-protocol.agent_host_ip` carries the same personal-data handling as
  the UCP signals: businesses **SHOULD NOT** persist it beyond the operational
  needs of the transaction.

Example `signals` object from an agent platform running on a hosted machine
that has not received the buyer's device address:

```json
{
  "signals": {
    "dev.ucp.user_agent": "example-agent/1.4.0",
    "dev.usp-protocol.agent_host_ip": "198.51.100.20"
  }
}
```

### 7.6 Free Services in UCP-Native Mode

For businesses that only offer free services (no `requires_payment: true`
services), the UCP-Native Mode profile omits `dev.ucp.shopping.checkout` and
`dev.usp-protocol.services.paid_bookings` (
see [Section 7.2](#72-profile-registration-in-well-knownucp)). Bookings are
created via `POST /bookings` and are immediately confirmed (for `auto`
confirmation mode) without any checkout involvement.

The same path is available to `at_service` services, which collect no money
digitally even though `requires_payment` is `true`
([Section 7.6.1](#761-payment-timings-other-than-at_booking)). A business whose
services are all free or all `at_service` therefore **MAY** omit
`dev.ucp.shopping.checkout` entirely. Requiring a checkout from a business that
will never charge anything through one would put checkout infrastructure in
front of precisely the businesses least equipped to run it.

#### 7.6.1 Payment Timings Other Than `at_booking`

All three payment timings from [Section 2.2.1](#221-commerce-modes) are
specified for UCP-Native Mode. Only `at_booking` is settled by base UCP checkout
alone ([Section 7.5](#75-checkout-flow-and-atomicity-guarantee)). The other two
require additional capabilities, and a business **MUST** declare them before
offering a service with that timing.

| `payment_timing`   | Standalone Mode | UCP-Native Mode | Capabilities required beyond base checkout |
|--------------------|-----------------|-----------------|--------------------------------------------|
| `at_booking`       | Specified ([Section 8.5](#85-payment-integration)) | Specified ([Section 7.5](#75-checkout-flow-and-atomicity-guarantee)) | None |
| `deposit_required` | Specified ([Section 8.5](#85-payment-integration)) | Specified (below) | `dev.ucp.common.payment.terms` |
| `at_service`       | Specified ([Section 8.5](#85-payment-integration)) | Specified (below) | None on the direct path; `dev.ucp.common.payment.terms` and `dev.usp-protocol.services.pay_at_service` on the checkout path |

Where a checkout is involved, both of the non-`at_booking` timings are, at
bottom, statements about *when* money is due, and UCP already has a capability
for that: the payment terms extension `dev.ucp.common.payment.terms`. It models
a term as a set of *schedules*, where each schedule is one payment carrying an
amount, a timing class, an optional `due_at`, and a buyer-facing description of
when it is due. The selected term's schedule amounts sum to the checkout total,
and the accepted term is carried onto the order, so the outstanding amount
survives checkout as machine-readable state rather than as prose in a
confirmation email.

##### `deposit_required`

`deposit_required` is expressible in base UCP plus the payment terms extension,
with no USP-specific machinery. The business offers a term with two schedules:
an `immediate` schedule for the deposit, which is charged when the checkout
completes, and a later schedule for the balance, whose `due_at` is the start of
the booked slot. The instrument the buyer supplies funds both, which is why UCP
requires that instrument to be capable of every schedule on the selected term.

A business offering `deposit_required` in UCP-Native Mode **MUST** declare
`dev.ucp.common.payment.terms` in its profile
([Section 7.2](#72-profile-registration-in-well-knownucp)), **MUST** set the
balance schedule's `due_at` to the slot start, and **MUST** carry the accepted
term onto the order. The deposit amount and the refundability of that deposit on
cancellation are business policy, surfaced through the cancellation policy
([Section 7.5.1](#751-merchant-policy-parity-and-eligibility-ucp-overlay)) and
UCP's disclosure mechanism, not through new USP fields.

The checkout `totals` entry of type `total` is the full obligation. Exactly one
term is selected. That term has one positive `immediate` schedule (the amount
collected at `complete_checkout`) and one later schedule whose amount is the
balance due at the booked slot start. Platforms **MUST** spend the immediate
amount and **MUST NOT** send `split_payments`. For a percentage deposit, the
immediate amount is the business-computed integer on the schedule; the platform
**MUST NOT** multiply a catalog percentage itself.

> **Test vectors.** [`106-ucp-native-fixed-deposit`](tests/vectors/flow/106-ucp-native-fixed-deposit.json)
> and [`107-ucp-native-percentage-deposit`](tests/vectors/flow/107-ucp-native-percentage-deposit.json)
> pin both shapes, including order `accepted_term` projection.

###### Fixed deposit

A 100.00 USD appointment with a 10.00 USD fixed deposit due now. The remaining
90.00 USD is due at the slot start. `complete_checkout` collects 10.00 USD only.

```json
{
  "checkout": {
    "id": "checkout_fixed_deposit_001",
    "status": "ready_for_complete",
    "currency": "USD",
    "totals": [
      { "type": "subtotal", "amount": 10000 },
      { "type": "total", "amount": 10000 }
    ],
    "payment": {
      "selected_term_id": "pt_fixed_deposit",
      "terms": [
        {
          "id": "pt_fixed_deposit",
          "title": "Deposit now, balance at the appointment",
          "schedules": [
            {
              "id": "sched_deposit",
              "type": "immediate",
              "description": {
                "plain": "1000 USD cents due now to hold the appointment."
              },
              "amount": 1000
            },
            {
              "id": "sched_balance",
              "type": "at_service",
              "description": {
                "plain": "9000 USD cents due at your appointment on 14 October 2026 at 10:00 AM EDT."
              },
              "due_at": "2026-10-14T10:00:00-04:00",
              "amount": 9000
            }
          ]
        }
      ]
    },
    "booking": {
      "service_id": "svc_install_deposit",
      "service_type": "appointment",
      "slot": {
        "id": "slot_20261014_1000",
        "start": "2026-10-14T10:00:00-04:00",
        "end": "2026-10-14T11:00:00-04:00",
        "duration": "PT1H"
      }
    }
  },
  "order": {
    "id": "ord_fixed_deposit_001",
    "checkout_id": "checkout_fixed_deposit_001",
    "permalink_url": "https://business.example.com/orders/ord_fixed_deposit_001",
    "currency": "USD",
    "totals": [
      { "type": "total", "amount": 10000 }
    ],
    "payment": {
      "accepted_term": {
        "id": "pt_fixed_deposit",
        "title": "Deposit now, balance at the appointment",
        "schedules": [
          {
            "id": "sched_deposit",
            "type": "immediate",
            "description": {
              "plain": "1000 USD cents due now to hold the appointment."
            },
            "amount": 1000
          },
          {
            "id": "sched_balance",
            "type": "at_service",
            "description": {
              "plain": "9000 USD cents due at your appointment on 14 October 2026 at 10:00 AM EDT."
            },
            "due_at": "2026-10-14T10:00:00-04:00",
            "amount": 9000
          }
        ]
      }
    }
  }
}
```

###### Percentage deposit

A 200.00 USD appointment with a 20 percent deposit. The business computed the
immediate amount as 40.00 USD (4000 minor units). The platform copies that
integer; it does not compute 20 percent of the total itself.

```json
{
  "checkout": {
    "id": "checkout_percent_deposit_001",
    "status": "ready_for_complete",
    "currency": "USD",
    "catalog_deposit": {
      "type": "percentage",
      "value": 20
    },
    "totals": [
      { "type": "subtotal", "amount": 20000 },
      { "type": "total", "amount": 20000 }
    ],
    "payment": {
      "selected_term_id": "pt_percent_deposit",
      "terms": [
        {
          "id": "pt_percent_deposit",
          "title": "20 percent deposit now, balance at the appointment",
          "schedules": [
            {
              "id": "sched_deposit",
              "type": "immediate",
              "description": {
                "plain": "4000 USD cents due now. This is the business-computed 20 percent deposit."
              },
              "amount": 4000
            },
            {
              "id": "sched_balance",
              "type": "at_service",
              "description": {
                "plain": "16000 USD cents due at your appointment on 14 October 2026 at 10:00 AM EDT."
              },
              "due_at": "2026-10-14T10:00:00-04:00",
              "amount": 16000
            }
          ]
        }
      ]
    },
    "booking": {
      "service_id": "svc_consult_deposit",
      "service_type": "appointment",
      "slot": {
        "id": "slot_20261014_1000",
        "start": "2026-10-14T10:00:00-04:00",
        "end": "2026-10-14T11:00:00-04:00",
        "duration": "PT1H"
      }
    }
  },
  "order": {
    "id": "ord_percent_deposit_001",
    "checkout_id": "checkout_percent_deposit_001",
    "permalink_url": "https://business.example.com/orders/ord_percent_deposit_001",
    "currency": "USD",
    "totals": [
      { "type": "total", "amount": 20000 }
    ],
    "payment": {
      "accepted_term": {
        "id": "pt_percent_deposit",
        "title": "20 percent deposit now, balance at the appointment",
        "schedules": [
          {
            "id": "sched_deposit",
            "type": "immediate",
            "description": {
              "plain": "4000 USD cents due now. This is the business-computed 20 percent deposit."
            },
            "amount": 4000
          },
          {
            "id": "sched_balance",
            "type": "at_service",
            "description": {
              "plain": "16000 USD cents due at your appointment on 14 October 2026 at 10:00 AM EDT."
            },
            "due_at": "2026-10-14T10:00:00-04:00",
            "amount": 16000
          }
        ]
      }
    }
  }
}
```

##### `at_service`

`at_service` collects no money digitally, so it has two conforming paths in
UCP-Native Mode, and a business **MUST** use one of them.

**The direct path.** No checkout at all. The booking is created with
`POST /bookings` and confirmed exactly as a free service is
([Section 7.6](#76-free-services-in-ucp-native-mode)), with the price carried in
the catalog and presented to the buyer as due at the appointment. A business
whose services are all free or all `at_service` **MAY** declare no checkout
capability whatsoever. This is the path most independent businesses want,
because nothing about a cash transaction at a counter requires a checkout
system.

**The checkout path.** A business that already runs UCP checkout **MAY** route
`at_service` through it instead, and **MUST** do so when the service shares a
checkout with something that is charged, such as a product line item in a mixed
cart. Routing it through a checkout also puts the obligation on the resulting
order, where an agent can read what the buyer will owe rather than inferring it
from a catalog price.

That checkout path is the one UCP does not reach on its own, and the gap is
narrow and specific. Payment terms can *disclose* that the whole price falls due
after completion. What it assumes is that a stored instrument will eventually be
charged for it: UCP requires the funding instrument to be capable of every
schedule of the selected term, and forbids advertising one that is not. A buyer
paying cash at the counter supplies no instrument at all, so a checkout that
will never charge anything has no specified way to complete.

USP closes that gap with the pay-at-service settlement extension
`dev.usp-protocol.services.pay_at_service`
([Section 11.3](#113-pay-at-service-settlement-extension)). It adds one thing:
a declaration that a named term is settled offline, which is what lets a
business offer the term with no payment handler and lets a platform complete the
checkout with no instrument. Everything else about the obligation, the amount,
the due time, and the buyer-facing statement of it, comes from the UCP payment
term. A business that routes `at_service` through a checkout **MUST** declare
both that extension and `dev.ucp.common.payment.terms`; a checkout that cannot
be completed and does not say why is worse than no checkout path at all.

**Fail closed.** A business operating in UCP-Native Mode **MUST NOT** advertise
a service whose `payment_timing` is `deposit_required`, or an `at_service`
service it intends to route through a checkout, unless it declares every
capability that path requires in the table above. A platform **MUST NOT** route
an `at_service` service through a checkout when the business has not declared
the pay-at-service extension; it uses the direct path instead. A platform that
encounters a `deposit_required` service without `dev.ucp.common.payment.terms`
**MUST NOT** attempt to book it, and **MUST** treat it as unbookable in that
mode rather than guessing a payment path. The platform **SHOULD** surface the
reason to the operator, because this is a business configuration error rather
than a buyer error.

Failing closed is deliberate. The alternative, letting a platform improvise,
produces the worst outcome in scheduling: a booking that looks confirmed to the
buyer while the business has no record of how it will be paid.

**Standalone Mode remains available.** A business that does not want to take on
the UCP payment terms dependency **MAY** operate in Standalone Mode
([Section 8](#8-standalone-mode)), where all three timings are specified without
it, or offer those services only through a Standalone catalog while using
UCP-Native Mode for its `at_booking` and free services.

### 7.7 End-to-End Flows

The subsections below use the same structure as [Section 8.6](#86-end-to-end-flows)
(Standalone Mode): preamble with preconditions, sequence diagram, then request and
response JSON for each protocol step. UCP-Native Mode differs from Standalone Mode
only in profile discovery and payment: scheduling operations ([Sections 3-5](#3-service-catalog))
are identical. USP REST and MCP bindings are in [`openapi/usp-rest.json`](openapi/usp-rest.json)
and [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json); UCP checkout operations follow
the [UCP shopping API](https://ucp.dev/latest/specification/shopping/checkout/rest/).

#### 7.7.1 Free Service Flow (UCP-Native)

This flow applies when the booked service has `requires_payment: false` and the
business profile at [`/.well-known/ucp`](#72-profile-registration-in-well-knownucp)
does not require UCP checkout for scheduling (no paid-bookings checkout path).

> **Applies when:** Deployment mode: UCP-Native. Service: `requires_payment: false`.
> Business UCP profile: includes `dev.usp-protocol.services.bookings` but **not**
> `dev.ucp.shopping.checkout` / `dev.usp-protocol.services.paid_bookings` for free-only
> merchants ([Section 7.2](#72-profile-registration-in-well-knownucp),
> [Section 7.6](#76-free-services-in-ucp-native-mode)).

> **JSON Schema:** Response — [/$defs/Booking](schemas/booking.json). See
> [Section 5.3.1](#531-create-booking---post-bookings) for the create-booking
> request and response field tables.

```mermaid
sequenceDiagram
    participant P as Platform / Agent
    participant B as Business

    P->>B: 1. List Services (type: group)
    B-->>P: Service Catalog (Community Yoga, requires_payment: false)
    P->>B: 2. Query Availability (svc_yoga_free, March 18)
    B-->>P: Available Slots (10:00 AM, 6 spots remaining)
    Note over P: User selects 10:00 AM slot
    opt Business supports holds
    P->>B: 3. Hold Slot (slot_20260318_1000, spots: 1)
    B-->>P: Hold (hold_id: hold_free_001, expires_at: +10min)
    end
    P->>B: 4. Create Booking (service, slot, buyer, hold_id if held)
    B-->>P: Booking (status: confirmed)
    Note over P,B: Done. No payment step needed.
```

**1. `POST /bookings` — request (with hold):**

```json
{
  "service_id": "svc_yoga_free",
  "slot_id": "slot_20260318_1000",
  "hold_id": "hold_free_001",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1
}
```

**2. `POST /bookings` — response (`201 Created`, free service):**

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.bookings": [{ "version": "2026-08-20" }]
    }
  },
  "booking": {
    "id": "bkg_789ghi",
    "service_id": "svc_yoga_free",
    "service_name": "Community Yoga",
    "slot": {
      "id": "slot_20260318_1000",
      "start": "2026-03-18T10:00:00-04:00",
      "end": "2026-03-18T11:00:00-04:00",
      "duration": "PT60M"
    },
    "buyer": {
      "first_name": "Alice",
      "last_name": "Williams",
      "email": "alice@example.com"
    },
    "party_size": 1,
    "status": "confirmed",
    "confirmation_mode": "auto",
    "created_at": "2026-03-14T22:05:00Z",
    "updated_at": "2026-03-14T22:05:00Z"
  }
}
```

#### 7.7.2 Paid Service Flow (UCP Checkout)

This flow applies when the business advertises UCP checkout with the paid bookings
extension. The platform uses UCP `create_checkout` and `complete_checkout` instead
of Standalone `POST /bookings` + `confirm-payment`. See [Section 7.4](#74-paid-bookings-extension-schema)
and [Section 7.5](#75-checkout-flow-and-atomicity-guarantee).

> **Applies when:** Deployment mode: UCP-Native. Service: `requires_payment: true`,
> `payment_timing: at_booking`, `confirmation_mode: auto`. Business UCP profile:
> `dev.ucp.shopping.checkout` and `dev.usp-protocol.services.paid_bookings` registered
> at [`/.well-known/ucp`](#72-profile-registration-in-well-knownucp).

> **JSON shapes:** Booking context in checkout — [schemas/paid_bookings.json](schemas/paid_bookings.json).
> UCP checkout request/response — [UCP checkout](https://ucp.dev/latest/schemas/shopping/checkout.json)
> and [Section 7.4](#74-paid-bookings-extension-schema) examples. The steps below
> illustrate the paid bookings extension fields; full UCP checkout fields follow
> the UCP specification.

```mermaid
sequenceDiagram
    participant P as Platform
    participant B as Business
    participant PSP as Payment Service Provider

    rect rgb(230, 245, 255)
    Note over P,PSP: USP - Catalog & Availability
    P->>B: 1. List Services
    B-->>P: Service Catalog
    P->>B: 2. Query Availability (service_id, date range)
    B-->>P: Available Slots
    Note over P: User selects a slot
    opt Business supports holds
    P->>B: 3. Hold Slot (slot_id)
    B-->>P: Hold (hold_id, expires_at)
    end
    end

    rect rgb(255, 243, 224)
    Note over P,PSP: UCP Checkout with Paid Bookings Extension
    P->>B: 4. create_checkout (line items + booking context)
    B-->>P: checkout (checkout_id, booking_id, handlers)
    P->>PSP: 5. request payment token
    PSP-->>P: payment token
    P->>B: 6. complete_checkout (payment.instruments with credential)
    Note over B: Atomic: payment + booking confirmation
    B->>PSP: process payment token
    PSP-->>B: payment processed
    B-->>P: checkout complete (order_id, booking confirmed)
    end

    rect rgb(230, 245, 255)
    Note over P,PSP: USP — Post-Booking
    B-->>P: 7. webhook: booking.confirmed
    end
```

**1. `create_checkout` (UCP) — request body (excerpt, paid bookings extension):**

The full shape matches [Section 7.4](#74-paid-bookings-extension-schema). Example:

```json
{
  "line_items": [
    {
      "id": "li_1",
      "item": {
        "id": "svc_massage_001",
        "title": "Deep Tissue Massage",
        "price": 12000
      },
      "quantity": 1
    }
  ],
  "currency": "USD",
  "buyer": {
    "email": "alice@example.com",
    "first_name": "Alice",
    "last_name": "Williams"
  },
  "booking": {
    "service_id": "svc_massage_001",
    "service_type": "appointment",
    "slot": {
      "id": "slot_20260316_1400",
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00",
      "duration": "PT60M"
    },
    "hold_id": "hold_xyz789",
    "party_size": 1,
    "confirmation_mode": "auto"
  }
}
```

**2. `create_checkout` (UCP) — response (excerpt):**

```json
{
  "id": "chk_abc123",
  "status": "ready_for_complete",
  "booking": {
    "booking_id": "bkg_456def",
    "service_id": "svc_massage_001",
    "service_type": "appointment",
    "booking_status": "pending",
    "confirmation_mode": "auto"
  },
  "ucp": {
    "payment_handlers": {
      "com.stripe.payments": [
        {
          "id": "stripe_payments",
          "version": "2026-06-25",
          "available_instruments": [
            {
              "type": "link",
              "config": {
                "network_id": "profile_demo_not_for_production"
              }
            }
          ],
          "config": {
            "environment": "sandbox",
            "merchant_id": "acct_demo_not_for_production"
          }
        }
      ]
    }
  }
}
```

**3. `complete_checkout` (UCP) — request body (illustrative):**

Payment fields follow [UCP Complete Checkout](https://ucp.dev/latest/specification/shopping/checkout/#complete-checkout).
Shape is processor-specific; `handler_id` **MUST** match the handler instance `id`
from the checkout response (see [Section 7.4](#74-paid-bookings-extension-schema)):

```json
{
  "payment": {
    "instruments": [
      {
        "id": "instr_1",
        "handler_id": "stripe_payments",
        "type": "link",
        "selected": true,
        "credential": {
          "type": "stripe_payment_token",
          "token": "spt_demo_not_for_production"
        }
      }
    ]
  }
}
```

**4. `complete_checkout` (UCP) — response (excerpt, terminal success):**

```json
{
  "id": "chk_abc123",
  "status": "completed",
  "order": { "id": "ord_ucp_001" },
  "booking": {
    "booking_id": "bkg_456def",
    "booking_status": "confirmed",
    "confirmation_mode": "auto"
  }
}
```

This is a **UCP checkout** response, so the order identifier appears as
`order.id`. The USP `booking.confirmed` webhook aliases the same value to a
top-level `order_id` ([`order.id` vs `order_id`](#orderid-vs-order_id)).

**5. Webhook:** The business **MAY** send `booking.confirmed`; the payload **SHOULD**
include `order_id` alongside `booking_id` ([Section 5.4.1](#541-booking-webhooks),
[Section 7.5](#75-checkout-flow-and-atomicity-guarantee)).

> See [Section 8.7](#87-payment-path-comparison) for a comparison of all payment
> paths across both deployment modes.

---

## 8. Standalone Mode

This section defines the deployment mode for platforms that do not use UCP. In
Standalone Mode, USP operates as an independent protocol with its own discovery,
negotiation, and payment infrastructure. Businesses publish a `/.well-known/usp`
profile, and payment is handled via the payment action's `payment_context` +
`confirm-payment` pattern.

### 8.1 Overview and When to Use

Use Standalone Mode when:

- Your platform does not support UCP
- You want a self-contained scheduling protocol
- You want to support any checkout system via generic payment handoff
- You want independence from any specific commerce protocol

In this mode, the business publishes a `/.well-known/usp` profile and implements
USP's own infrastructure for negotiation, versioning, and security (Sections 9.6
and 10.2).

### 8.2 Business Profile (/.well-known/usp)

> **JSON Schemas:** [`schemas/profile.json`](schemas/profile.json) (see
> `$defs/BusinessProfile`) and [`schemas/usp.json`](schemas/usp.json) (see
> `$defs/business_schema`)

Businesses publish their USP profile at `/.well-known/usp`. This document is
the single source of truth for **profile discovery** (endpoint and capability
resolution), capability negotiation, and webhook verification key distribution.
Platforms fetch this document to determine which transports, capabilities, and
checkout systems the business supports before initiating any scheduling
interactions.

```json
{
  "usp": {
    "version": "2026-08-20",
    "services": {
      "dev.usp-protocol.services": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification",
          "transport": "rest",
          "endpoint": "https://business.example.com/usp/v1",
          "schema": "https://usp-protocol.dev/schemas/openapi/usp-rest.json"
        },
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification",
          "transport": "mcp",
          "endpoint": "https://business.example.com/usp/mcp",
          "schema": "https://usp-protocol.dev/schemas/openrpc/usp-mcp.json"
        }
      ]
    },
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#3-service-catalog",
          "schema": "https://usp-protocol.dev/schemas/services/catalog.json"
        }
      ],
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20",
          "holds": true,
          "spec": "https://usp-protocol.dev/specification#4-availability",
          "schema": "https://usp-protocol.dev/schemas/services/availability.json"
        }
      ],
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#5-booking-lifecycle",
          "schema": "https://usp-protocol.dev/schemas/services/booking.json"
        }
      ]
    },
    "checkout_systems": [
      "acp",
      "redirect"
    ],
    "business": {
      "name": "Sunrise Wellness Studio",
      "timezone": "America/New_York",
      "currency": "USD"
    }
  },
  "keys": [
    {
      "kid": "usp-webhook-key-2026-02",
      "kty": "EC",
      "crv": "P-256",
      "x": "...",
      "y": "...",
      "use": "sig",
      "alg": "ES256"
    }
  ],
  "signing_keys": [
    {
      "kid": "usp-webhook-key-2026-02",
      "kty": "EC",
      "crv": "P-256",
      "x": "...",
      "y": "...",
      "use": "sig",
      "alg": "ES256"
    }
  ]
}
```

#### 8.2.1 Business Profile Fields

The business profile document has the following top-level fields:

| Field          | Type              | Required    | Description                                                                                                                 |
|----------------|-------------------|-------------|-----------------------------------------------------------------------------------------------------------------------------|
| `usp`          | object            | **Yes**     | The USP metadata object. Contains version, services, capabilities, checkout systems, business identity, and backward-compatibility declarations. |
| `keys`         | Array[SigningKey] | Conditional | [UCP]-canonical public keys for webhook signature verification (top-level JWK Set [RFC 7517]). **MUST** be present when the business sends signed webhooks. Dual-publish with identical `signing_keys` is **RECOMMENDED** during transition. See [Section 10.1.1](#1011-webhook-security). |
| `signing_keys` | Array[SigningKey] | No          | Transition alias for `keys`. **MAY** be published while consumers still read `signing_keys`. When both are present they **MUST** list the same keys; verifiers resolve against `keys` first. See [Section 10.1.1](#1011-webhook-security). |
| `authorization`| AuthorizationPolicy | Conditional | How this business authenticates platforms for privileged operations. **MUST** be present when the business exposes privileged operations. In UCP-Native Mode this policy is published as `config.authorization` on the `dev.usp-protocol.services` service binding instead. See [Section 10.1.6](#1016-platform-authentication-for-privileged-operations). |

The `usp` object fields:

| Field               | Type   | Required | Description                                                                                                                   |
|---------------------|--------|----------|-------------------------------------------------------------------------------------------------------------------------------|
| `version`           | string | **Yes**  | USP protocol version implemented by this business (`YYYY-MM-DD`).                                                            |
| `services`          | object | **Yes**  | Service endpoint registry. Keys are reverse-domain service names (e.g., `dev.usp-protocol.services`). Values are arrays of **ServiceBinding** objects, one per supported transport. |
| `capabilities`      | object | **Yes**  | Capability registry. Keys are reverse-domain capability names (e.g., `dev.usp-protocol.services.catalog`). Values are arrays of **ProfileCapabilityEntry** objects. See [`schemas/usp.json`](schemas/usp.json) (`$defs/ProfileCapabilityEntry`). |
| `checkout_systems`  | array  | No       | Checkout systems integrated for paid bookings: `acp`, `redirect`, `embedded`. Omit for free or pay-at-service services.       |
| `business`          | object | **Yes**  | Business identity: `name` (string, required), `timezone` (IANA identifier, required), `currency` (ISO 4217, required), `locations` (array, optional). |
| `supported_versions`| object | No       | Backward-compatibility map. Keys are older protocol versions (`YYYY-MM-DD`); values are URIs to version-specific profiles. See [Section 8.2.4](#824-backward-compatibility). |

Each **ServiceBinding** (an entry in a `services` value array) has:

| Field      | Type       | Required    | Description                                                                                                    |
|------------|------------|-------------|----------------------------------------------------------------------------------------------------------------|
| `version`  | string     | **Yes**     | Protocol version implemented at this endpoint (`YYYY-MM-DD`).                                                 |
| `transport`| string     | **Yes**     | Transport protocol: `rest`, `mcp`, `a2a`, or `embedded`.                                                      |
| `endpoint` | string URI | Conditional | Base URL of the endpoint. **REQUIRED** for `rest`, `mcp`, and `a2a` transports (for `a2a`, the Agent Card URL). |
| `spec`     | string URI | **Yes**     | URL to the human-readable specification.                                                                      |
| `schema`   | string URI | Conditional | URL to the machine-readable schema (OpenAPI for `rest`, OpenRPC for `mcp` and `embedded`). **REQUIRED** for `rest`, `mcp`, and `embedded`; not applicable to `a2a`. |
| `id`       | string     | No          | Disambiguates multiple instances of the same service. Mirrors the [UCP] service definition field.             |
| `config`   | object     | No          | Binding-specific settings, following [UCP]'s convention of carrying entity-specific configuration under `config`. Carries `authorization` in UCP-Native Mode (see below). |

These requirements mirror [UCP]'s service definition, so the same binding
object is conformant when it is published inside `/.well-known/ucp` in
UCP-Native Mode. The `spec` and `schema` origins **MUST** match the namespace
authority of the service key: `https://usp-protocol.dev/...` for `dev.usp-protocol.*`
([Section 2.5](#25-namespace-governance)).

The `config` object carries binding-specific settings:

| Field           | Type                | Required    | Description                                                                                                   |
|-----------------|---------------------|-------------|-----------------------------------------------------------------------------------------------------------------|
| `authorization` | AuthorizationPolicy | Conditional | Authentication policy governing privileged operations at this endpoint. This is where UCP-Native deployments publish the policy, since USP does not add top-level members to a [UCP] profile and `config` is the slot [UCP] defines for entity-specific settings. **REQUIRED** in UCP-Native Mode when the endpoint exposes privileged operations. See [Section 10.1.6](#1016-platform-authentication-for-privileged-operations). |

A ServiceBinding **MUST NOT** carry `authorization` as a direct member; the
policy belongs under `config`. Consumers **MUST** reject a binding that
declares a direct `authorization` member rather than reading it, and **MUST
NOT** treat it as a published policy. This is the one exception to the
forward-compatibility rule in
[Section 10.1.6](#1016-platform-authentication-for-privileged-operations) that
otherwise requires consumers to ignore unrecognized profile fields: silently
ignoring a misplaced policy would leave a business believing it had advertised
an authentication requirement that no conforming platform reads, and silently
honoring it would keep the non-idiomatic placement alive in deployed profiles.
[`schemas/usp.json`](schemas/usp.json) enforces this.

Each **ProfileCapabilityEntry** (an entry in a `capabilities` value array) has:

| Field     | Type              | Required | Description                                                                                    |
|-----------|-------------------|----------|------------------------------------------------------------------------------------------------|
| `version` | string            | **Yes**  | Capability version (`YYYY-MM-DD`).                                                            |
| `spec`    | string URI        | **Yes**  | URL to the capability specification.                                                          |
| `schema`  | string URI        | **Yes**  | URL to the capability JSON Schema.                                                            |
| `extends` | string or array   | No       | Base capability name(s) this capability extends, in reverse-domain format.                    |

The base [`$defs/CapabilityEntry`](schemas/usp.json) type omits required `spec`/`schema` for response metadata; profiles **MUST** use **ProfileCapabilityEntry** (see [Section 2.4](#24-core-constructs)).

Capability keys **MUST** use reverse-domain notation. The `dev.usp-protocol.*` namespace
is reserved for the USP governing body. Vendor-defined capabilities **MUST**
use the vendor's own reverse-domain prefix (e.g., `com.example.services.loyalty`).

The `checkout_systems` field is an **OPTIONAL** array that declares which
checkout systems the business has integrated for paid bookings. Platforms use
this field during **profile discovery** or **platform onboarding**
([Section 1.2](#12-terminology)) to determine compatibility - it is not
consulted per-transaction.

| Value      | Description                                                                                                                       |
|------------|-----------------------------------------------------------------------------------------------------------------------------------|
| `acp`      | Business supports ACP checkout sessions. See [Section 8.5.6](#856-acp-booking-extension) and [Section 8.6.4](#864-acp-payment-flow-paid-service). |
| `redirect` | Business provides a `continue_url` on the payment action for buyer-facing payment. See [Section 8.5.5](#855-redirect-flow-and-post-payment-return) and [Section 8.6.3](#863-redirect-payment-flow-paid-service). |
| `embedded` | Business supports platform-processed payment via `confirm-payment`. See [Section 8.5.4](#854-embedded-and-generic-payment-flow) and [Section 8.6.2](#862-embedded-payment-flow-paid-service). |

> **Design note (UCP-Native vs Standalone payment advertisement):** In **Standalone
> Mode**, USP uses a flat `checkout_systems` array for **profile-discovery-time**
> compatibility only (which checkout paths the business supports). Per-transaction
> amounts, line items, and metadata are in [`PaymentContext`](#852-payment-context)
> on the payment action; detailed PSP configuration is often agreed out of band.
> In **UCP-Native Mode**, payment handler advertisement and execution follow UCP
> `payment_handlers` on the profile and on checkout responses (reverse-domain
> keys, handler arrays, `available_instruments`), per the [UCP payment architecture](https://ucp.dev/latest/specification/overview/#payment-architecture)
> and [Section 7.4](#74-paid-bookings-extension-schema). Businesses that need to
> advertise richer payment configuration in Standalone Mode **MAY** add
> vendor-defined entries under `capabilities` (see [Section 2.5](#25-namespace-governance)).

A business offering only free or pay-at-service services **MAY** omit
`checkout_systems` entirely.

> **Note:** USP does not define how a platform-business relationship is
> established. The `checkout_systems` field and `/.well-known/usp` profile provide
> the information needed for compatibility assessment during profile discovery,
> but **platform onboarding** ([Section 1.2](#12-terminology)) - OAuth, DCR,
> credential storage, and related integration - occurs out-of-band.

#### 8.2.2 Profile Hosting Requirements

Business profiles **MUST** comply with the following hosting requirements:

| Requirement      | Rule                                                                                                                                                        |
|------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Transport**    | **MUST** be served over HTTPS. Plaintext HTTP **MUST** be rejected.                                                                                        |
| **Redirects**    | **MUST NOT** issue HTTP 3xx redirects on the profile URL.                                                                                                  |
| **Cache-Control**| **MUST** include `Cache-Control: public, max-age=<N>` where N ≥ 60. The directives `no-store`, `no-cache`, and `private` are prohibited.                  |
| **Content-Type** | **MUST** return `Content-Type: application/json`.                                                                                                          |
| **Schema**       | **MUST** conform to [`schemas/profile.json`](schemas/profile.json) `$defs/BusinessProfile`.                                                               |

Platforms fetching business profiles:

- **MUST** reject profile URLs that do not use the `https://` scheme and treat
  them as `invalid_profile_url` errors (see [Section 9.4](#94-error-code-mapping)).
- **MUST NOT** follow HTTP redirects when fetching profiles.
- **SHOULD** cache the fetched profile for the TTL given in the `Cache-Control`
  header, with a minimum floor of 60 seconds regardless of origin headers.
- **MAY** refresh profiles asynchronously using stale-while-revalidate semantics.
- **SHOULD** force-refresh the cached profile when a signed webhook arrives with
  an unknown `kid`, but **MUST NOT** do so more than once per TTL floor per origin.

#### 8.2.3 Platform Profile

Platforms publish a machine-readable profile document at a stable HTTPS URI
and advertise that URI on every API request:

- **REST:** via the `USP-Agent` header (see [Section 9.1](#91-rest-binding)):
  `USP-Agent: profile="https://agent.example/profiles/scheduling-agent.json"`
- **MCP:** via the `_meta.usp.profile` JSON-RPC field (see
  [Section 9.2](#92-mcp-binding)):
  `"_meta": {"usp": {"profile": "https://agent.example/profiles/scheduling-agent.json"}}`

The platform profile document describes which capabilities the platform can
consume. Businesses fetch this document and compute the capability intersection
to determine which capabilities to activate for responses — without any
round-trip negotiation handshake.

> **JSON Schemas:** [`schemas/profile.json`](schemas/profile.json) (see
> `$defs/PlatformProfile`) and [`schemas/usp.json`](schemas/usp.json) (see
> `$defs/platform_schema`)

**Example platform profile document:**

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#3-service-catalog",
          "schema": "https://usp-protocol.dev/schemas/services/catalog.json"
        }
      ],
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#4-availability",
          "schema": "https://usp-protocol.dev/schemas/services/availability.json"
        }
      ],
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20",
          "spec": "https://usp-protocol.dev/specification#5-booking-lifecycle",
          "schema": "https://usp-protocol.dev/schemas/services/booking.json"
        }
      ]
    },
    "services": {
      "dev.usp-protocol.services": [
        { "transport": "rest" },
        { "transport": "mcp" }
      ]
    }
  }
}
```

The `usp` object in a platform profile has the following fields:

| Field          | Type   | Required | Description                                                                                                                              |
|----------------|--------|----------|------------------------------------------------------------------------------------------------------------------------------------------|
| `version`      | string | **Yes**  | The highest USP protocol version the platform supports (`YYYY-MM-DD`).                                                                  |
| `capabilities` | object | **Yes**  | Capabilities the platform can consume. Same key/value format as the business profile: reverse-domain keys → arrays of **ProfileCapabilityEntry**. See [`schemas/usp.json`](schemas/usp.json) (`$defs/ProfileCapabilityEntry`).  |
| `services`     | object | No       | Service consumption preferences. Keys are reverse-domain service names; values list preferred transports in preference order.            |

A platform profile also carries members **at the document root, as siblings of
`usp`** rather than inside it. These are defined in
[`schemas/profile.json`](schemas/profile.json) `$defs/PlatformProfile` and were
previously documented only there:

| Field          | Type   | Required        | Description                                                                                                                              |
|----------------|--------|-----------------|------------------------------------------------------------------------------------------------------------------------------------------|
| `keys`         | object | **Conditional** | [UCP]-canonical [RFC 7517] JWK Set used to verify HTTP Message Signatures on this platform's requests. **MUST** be present when the platform signs privileged REST requests **or privileged MCP-over-HTTP requests** ([Section 9.1.4](#914-request-signing)). Multiple keys **MUST** be supported, for zero-downtime rotation. |
| `signing_keys` | object | No              | Transition alias for `keys`. Dual-publishing an identical array is **RECOMMENDED** during transition; when both are present they **MUST** list the same keys, and verifiers resolve `keys` first.  |
| `webhook_url`  | string | No              | Callback URL for webhook delivery to this platform ([Section 10.1.1](#1011-webhook-security)).                                            |

**A platform that signs nothing publishes no `keys`, and is conformant.** Both
halves of that condition matter, and an implementer reading only the first would
get it wrong: a proof-of-possession proof rides *in-band* - on the `DPoP` header
over REST, and inside `_meta.usp.authorization` over MCP - and is **not** request
signing in the sense above. So a platform authenticating solely with
`platform_key_pop` publishes a **keyless** profile on **both** bindings, and a
business **MUST NOT** require `keys` from it. This is what lets a single shared
platform profile serve every instance of a personal agent.

Platform profile hosting requirements are identical to business profile
requirements: HTTPS, no redirects, `Cache-Control: public, max-age≥60`,
`Content-Type: application/json`.

Businesses fetching platform profiles:

- **MUST** reject profile URLs that do not use the `https://` scheme.
- **MUST NOT** follow redirects.
- **SHOULD** fetch and cache the platform profile lazily — on the first request
  from a given profile URI — and refresh it according to the `Cache-Control` TTL
  with a minimum floor of 60 seconds.
- **MUST** treat platform profile fetch failures as protocol errors. See the
  `profile_unreachable` and `profile_malformed` error codes in
  [Section 9.4](#94-error-code-mapping).

**Fetch hardening (MUST/SHOULD).** A platform profile URI is supplied by the
caller, so fetching it is an outbound request that an unauthenticated party
chooses. Businesses therefore:

- **MUST** reject profile URLs that resolve to special-use IP addresses
  [RFC 6890] (loopback, link-local including the cloud metadata address
  `169.254.169.254`, private, and other reserved ranges), except a loopback
  target when the verifier itself runs on that loopback interface for local
  development. Verifiers **SHOULD** validate the resolved address rather than
  the hostname alone, to resist DNS rebinding.
- **SHOULD** enforce connect and response timeouts, and **SHOULD** bound the
  response body size. A profile is an identity and capability manifest, not a
  data payload; a bound of no less than 128 KiB does not reject conformant
  profiles.
- **SHOULD** keep the cost of resolving unrecognized platforms constant
  regardless of how many distinct platforms call, for example with a
  fixed-size (LRU) profile cache, a global rate limit on discovery fetches,
  backoff on repeated failures, and negative caching of unresolvable URIs.
  This matters specifically for the personal-agent population
  ([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)),
  where the number of distinct profile URIs is large.
- **SHOULD** force-refresh a cached profile at most once per TTL floor per
  origin when signature verification fails with an unknown `keyid`.

These requirements match [UCP]'s profile fetching rules; a UCP-Native business
inherits them from UCP and need not implement them twice.

#### 8.2.4 Backward Compatibility

The optional `supported_versions` field in the business profile enables
businesses that have upgraded their USP implementation to continue serving older
platforms that only understand a prior protocol version:

```json
{
  "usp": {
    "version": "2026-08-20",
    "supported_versions": {
      "2026-02-21": "https://business.example.com/.well-known/usp-2026-02-21"
    },
    "services": { ... },
    "capabilities": { ... },
    "business": { ... }
  }
}
```

Each key is an older protocol version string (`YYYY-MM-DD`). Each value is a
URI pointing to a profile document that conforms to that older version's schema.
Businesses that upgrade to a new USP version **SHOULD** advertise prior
supported versions in `supported_versions` for at least 90 days to allow older
platforms to continue discovering a compatible profile.

### 8.3 Capability Negotiation

USP uses a **server-selects** negotiation model. There is no handshake — the
business computes the intersection of its own capabilities and the platform's
capabilities and activates only shared capabilities silently on every response.

**Negotiation algorithm:**

1. **Platform advertises its profile URI** on every request via the `USP-Agent`
   header (REST) or `_meta.usp.profile` field (MCP). See
   [Section 8.2.3](#823-platform-profile) for the platform profile structure.
2. **Business fetches and caches the platform profile** lazily on first contact
   from a given URI, then refreshes it per its `Cache-Control` TTL (minimum 60
   seconds). Fetch failures **MUST** be returned as `profile_unreachable` or
   `invalid_profile_url` protocol errors (see
   [Section 9.4](#94-error-code-mapping)).
3. **Business computes the capability intersection**: the set of capability keys
   that appear in both the business profile's `capabilities` map and the platform
   profile's `capabilities` map. For each shared key, the business selects the
   highest mutually supported version.
4. **Business responds using only capabilities in the intersection.** If a
   capability depends on an extension that the platform does not support, the
   business **MUST** prune the orphaned extension from the response.
5. **Every response includes a `usp` object** declaring the active version and
   the negotiated capabilities (see [Section 9.2.2](#922-requestresponse-format)
   for the MCP example and REST envelope structure).
6. **If the intersection is empty** (no shared capabilities), the business
   **MUST** return a `capabilities_incompatible` error.

**Example response `usp` object** (the negotiated intersection for a
standard scheduling request):

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [
        {
          "version": "2026-08-20"
        }
      ],
      "dev.usp-protocol.services.availability": [
        {
          "version": "2026-08-20"
        }
      ],
      "dev.usp-protocol.services.bookings": [
        {
          "version": "2026-08-20"
        }
      ]
    }
  }
}
```

Businesses **SHOULD** include in the response `usp.capabilities` only the
capabilities relevant to the specific operation type. For example, a response
to `POST /availability/query` need not include `dev.usp-protocol.services.bookings` in
the `usp.capabilities` map.

**Multi-parent extensions.** An extension whose `extends` names more than one
parent capability (for example the booking questions extension,
[Section 11.4.2](#1142-capability-declaration)) remains active when **at least
one** of its parents is in the negotiated intersection; pruning in step 4
applies only when none is. Each field the extension contributes is valid only
on a surface whose own parent is active: an extension field on a surface whose
parent was pruned **MUST** be omitted by the business and ignored by the
platform. The optional fields remain schema-valid when unnegotiated; only
negotiation gives them semantics.

### 8.4 Versioning

USP uses date-based versioning (`YYYY-MM-DD` format). This applies to protocol
versions, capability versions, and transport binding versions.

**Version negotiation:** When a platform sends a request, the business **MUST**
compare versions:

| Condition                           | Behavior                                                                                                                  |
|-------------------------------------|---------------------------------------------------------------------------------------------------------------------------|
| Platform version ≤ Business version | Business processes the request using the platform's version semantics.                                                    |
| Platform version > Business version | Business **MUST** return a `version_unsupported` error with a `messages[]` entry indicating the latest supported version. |

**Backwards compatibility:** Adding optional fields, new capabilities, new enum
values, and new error codes are non-breaking changes. Removing fields, changing
types, and changing semantics are breaking changes.

**Capability versioning:** Capabilities are versioned independently from the
protocol. When a business supports multiple versions, it declares them in the
capabilities registry:

```json
"capabilities": {
"dev.usp-protocol.services.catalog": [
{"version": "2026-08-20"},
{"version": "2026-06-15"}
]
}
```

### 8.5 Payment Integration

This section defines payment handling for Standalone Mode. USP defines **when**
payment is required and provides a universal payment handoff mechanism. This
section applies only when `requires_payment` is `true` and `payment_timing` is
`at_booking` or `deposit_required`.

**Human confirmation of payment.** A platform **MAY** use an agent to facilitate a
paid booking: browsing the catalog, querying availability, holding a slot, and
calling `create_booking`. Finalizing payment is different. The buyer **MUST**
authorize the charge on a trusted, deterministic surface, and the platform **MUST**
hand the buyer over to that surface to review the amount, the service, the date and
time, and the business before the charge is authorized. An agent **MUST NOT**
authorize a charge on the buyer's behalf, and conversational assent **MUST NOT** be
treated as authorization. This applies on every payment path in this section,
including the programmatic ones.

A trusted, deterministic surface is one whose content and behavior are fixed by the
party that renders it rather than composed per interaction by an agent. Any of the
following qualifies: the business-hosted page at a payment action's `continue_url`
([Section 8.5.5](#855-redirect-flow-and-post-payment-return)); a buyer-facing
confirmation surface presented by the checkout system or payment provider that
processes the `payment_context`; or a deterministic component of the platform
itself. USP does not prescribe which party provides it.

This requirement is waived only when the platform and business have negotiated an
authorization mechanism that carries cryptographic proof of the buyer's
authorization for that specific transaction, equivalent to [UCP]'s AP2 Mandates
extension (`dev.ucp.common.payment.ap2_mandate`). This version of USP defines no such
mechanism for Standalone Mode, so in practice a Standalone deployment satisfies
this requirement with a surface.

> **Why this is stated here and not for both modes.** UCP-Native Mode already
> inherits this rule from the checkout capability that
> `dev.usp-protocol.services.paid_bookings` extends
> ([Section 7.4](#74-paid-bookings-extension-schema)): [UCP] specifies that a
> checkout "has to be finalized manually by the user through a trusted UI unless
> the AP2 Mandates extension is supported", and that a platform using an agent
> "must hand over the checkout session to a trusted and deterministic UI for the
> user to review the checkout details and place the order"
> ([UCP Checkout Capability](https://ucp.dev/latest/specification/shopping/checkout/)).
> Standalone Mode inherits nothing from [UCP] and defines its own payment action
> and `confirm-payment` flow, so the same trust level is stated here. This is
> parity with [UCP], not an additional USP requirement, and
> [Section 7](#7-ucp-native-mode) is unchanged by it.

**Business-surface and extension Actions before payment.** Non-payment Actions,
including booking questions buyer-input Actions and handoff Actions for
uploads, signatures, and image markup
([Section 11.4.8](#1148-buyer-input-action)), precede the payment action in
`actions[]`. While any `before_confirmation` Action or required
`before_confirmation` set remains unresolved, the business **MUST** answer
`confirm-payment` with `actions_pending` and **MUST NOT** accept payment. A
business that defers creating the booking in its upstream scheduler until such
a task completes **MUST** keep persistent pending state for the USP booking,
honour its `expires_at` with cleanup, cancel cleanly, and correlate the pending
USP booking to the eventual upstream booking.

#### 8.5.1 Booking Payment Schema

> **JSON Schema:** [/$defs/BookingPayment](schemas/booking.json) · [/$defs/PaymentContext](schemas/booking.json)

The `payment` object on the booking tracks the lifecycle of payment:

| Field             | Type    | Required    | Description                                                                            |
|-------------------|---------|-------------|----------------------------------------------------------------------------------------|
| `status`          | string  | **Yes**     | `not_required`, `pending`, `deposit_paid`, `paid`, `refunded`, `partially_refunded`    |
| `timing`          | string  | **Yes**     | Mirrors the service's `payment_timing`: `at_booking`, `at_service`, `deposit_required` |
| `amount`          | integer | Conditional | Service fee in minor currency units, **before tax**. Does not include `tax_amount`. **REQUIRED** when `timing` is `at_booking` or `deposit_required`. |
| `currency`        | string  | Conditional | ISO 4217 currency code. **REQUIRED** when `amount` is present.                         |
| `amount_due`      | integer | Conditional | Amount due now in minor currency units. **REQUIRED** when `timing` is `at_booking` or `deposit_required`. |
| `tax_amount`      | integer | No          | Tax amount in minor currency units. When present, the total charged to the buyer is `amount + tax_amount`. **MUST** use the same currency as `amount`. |
| `deposit_amount`  | integer | No          | Deposit amount when `timing` is `deposit_required`.                                    |
| `transaction_id`  | string  | No          | Transaction ID from the payment provider, set after `confirm-payment`.                 |
| `order_reference` | string  | No          | External order ID from the checkout system.                                            |

#### 8.5.2 Payment Context

> **JSON Schema:** [/$defs/PaymentContext](schemas/booking.json)

The `PaymentContext` is a **handoff object** nested inside a payment action in
the booking's `actions` array. It contains everything a checkout system needs to
process payment. The payment expiry deadline is carried on the action's
`expires_at` field, not on the `PaymentContext` itself.

| Field         | Type              | Required | Description                                                                         |
|---------------|-------------------|----------|-------------------------------------------------------------------------------------|
| `amount_due`  | integer           | **Yes**  | Amount to collect in minor currency units.                                          |
| `currency`    | string            | **Yes**  | ISO 4217 currency code.                                                             |
| `description` | string            | **Yes**  | Human-readable description of the payment.                                          |
| `line_items`  | Array\[LineItem\] | **Yes**  | Itemized breakdown. Each item has `label`, `amount`, `quantity`, `item_id`.         |
| `tax_amount`  | integer           | No       | Tax portion of `amount_due` in minor units. When present, pre-tax subtotal is `amount_due - tax_amount`. |
| `metadata`    | object            | **Yes**  | Machine-readable context: `booking_id`, `service_id`, `service_type`, optional `slot_start`. See [`schemas/booking.json`](schemas/booking.json) `$defs/PaymentContext`. |

The `amount_due` is the total the buyer pays for this payment action. When
`tax_amount` is present, checkout UIs **SHOULD** show a tax breakdown; line
items provide further itemization.

#### 8.5.3 Confirm Payment

The `POST /bookings/{booking_id}/confirm-payment` endpoint (defined in [Section
5.3.7](#537-confirm-payment---post-bookingsbooking_idconfirm-payment)) is the
callback that the platform calls after successfully processing payment.
The business **MUST** validate the booking, amount, and currency, then
complete the payment action. Per the status-actions invariant, if no pending
actions remain, the booking transitions to `confirmed`; otherwise it stays in
`requires_action`.

Business outcome errors for this operation use the response-level `messages[]`
array ([Section 9.1](#91-rest-binding), [Section 9.4](#94-error-code-mapping)).
Normative codes include: `payment_expired` (payment action or booking expired),
`payment_amount_mismatch` (`amount_paid` does not match `amount_due`),
`actions_pending` (non-payment actions still pending). Protocol errors use HTTP
status codes and Problem Details, not `messages[]`. An unknown `booking_id` is
a protocol error: the business **MUST** return `404 Not Found` with the
`booking_not_found` Problem Details response
([Section 9.4.1](#941-choosing-the-error-family),
[Section 9.4.3](#943-protocol-errors)). A payment the business cannot verify
against a price, and a confirmation the business cannot complete after
accepting the payment, are the `409 Conflict` protocol errors
`payment_unverifiable` and `confirmation_failed`
([Section 5.3.7](#537-confirm-payment---post-bookingsbooking_idconfirm-payment)).
Neither may be reported as a `200 OK` business outcome.

> **Risk and fraud signals:** USP does **not** define a `signals` or risk object
> on `confirm-payment` or `PaymentContext`. Fraud prevention and environment
> signals (e.g., buyer IP, user agent) are the responsibility of the checkout
> system or PSP that processes payment. Platforms **MAY** pass vendor-defined
> fields inside `payment_result` if the business documents an extension contract.

#### 8.5.4 Embedded and Generic Payment Flow

When `checkout_systems` includes `embedded`, the platform processes payment
**programmatically** using the `payment_context` from the payment action (no
browser redirect to the business for payment, and no ACP session). This is the
same `payment_context` + `confirm-payment` pattern as other Standalone paths;
see [Section 8.6.2](#862-embedded-payment-flow-paid-service).

"Programmatically" describes the credential and charge mechanics, not the buyer's
authorization. The human confirmation required by [Section 8.5](#85-payment-integration)
still applies on this path; here the trusted surface is the one the platform or the
checkout system presents, rather than a business-hosted page.

The **generic** payment diagram below applies to embedded checkout and to any
custom checkout integration that consumes `payment_context` off the USP payment
action:

```mermaid
sequenceDiagram
    participant P as Platform
    participant B as Business
    participant CS as Checkout System
    participant PSP as Payment Service Provider

    rect rgb(230, 245, 255)
    Note over P,PSP: USP — Scheduling
    P->>B: 1. create_booking (service, slot, hold, buyer)
    B-->>P: booking (status: requires_action, actions: [payment])
    end

    rect rgb(255, 243, 224)
    Note over P,PSP: Checkout System
    P->>CS: 2. process payment (using payment_context from payment action)
    CS->>PSP: 3. acquire + process token
    PSP-->>CS: payment processed
    CS-->>P: payment result (transaction_id)
    end

    rect rgb(230, 245, 255)
    Note over P,PSP: USP — Confirmation
    P->>B: 4. confirm-payment (payment_result)
    B-->>P: booking (status: confirmed)
    B-->>P: 5. webhook: booking.confirmed
    end
```

The platform extracts `payment_context` from the payment action in `actions[]` (
the action with `type: payment`). The action's `expires_at` indicates the
payment deadline.

**Buyer-side escalation:** Every action includes a `continue_url`. When
buyer-side steps are required (e.g., 3-D Secure) that the platform cannot
complete via its PSP integration alone, the platform **SHOULD** send the buyer
to that `continue_url` **regardless** of the declared `checkout_systems` value,
then resume with `confirm-payment` after success. This aligns with UCP's
`requires_escalation` + `continue_url` pattern using USP's action model.

**Payment action expiry:** A payment action **MAY** omit `expires_at`, and an
absent value means this business sets no deadline for the action - a platform
**MUST NOT** infer one. A business that *will* expire the action **MUST**
publish `expires_at`, because a deadline a platform cannot see is one it cannot
act on, and the buyer learns of it only when the booking is already canceled.

When a payment action's `expires_at` passes without
`confirm-payment`, the business **SHOULD** set the action's `status` to
`expired`. If no other pending actions remain, the booking **MUST** transition
to `canceled`. This payment-action clock is independent of whether the booking
advertises `expires_at` ([Section 5.2](#52-booking-schema)). The
business **SHOULD** release any hold and **SHOULD** send `booking.canceled`. A
late `confirm-payment` **MUST** return the canceled booking with `messages[]`
code `payment_expired`. The payment action's `expires_at` **SHOULD** be no later
than the booking's `expires_at` when the booking advertises that field, and no
later than the slot hold's `expires_at` when a hold exists.

**Payment abandonment:** If the buyer abandons payment, the platform **SHOULD**
call `POST /bookings/{booking_id}/cancel`. Otherwise the booking expires as
above. For `redirect`, the business **MUST** still return the buyer to
`post_payment_return_request.url` when payment is cancelled or abandoned ([Section 8.5.5](#855-redirect-flow-and-post-payment-return)).

#### 8.5.5 Redirect Flow and Post-Payment Return

> **JSON Schema:** [/$defs/PostPaymentReturnRequest](schemas/booking.json)

> **Applies to:** Businesses that declare `checkout_systems: ["redirect"]`. This section is not applicable to the `acp` or `embedded` checkout paths.

Each action in the `actions` array includes a `continue_url` that links to a
business-hosted page for completing that specific action. For payment actions,
this is a payment page; for other action types, it may be a waiver form, intake
questionnaire, or similar.

Action `continue_url` values **MUST** use the `https://` scheme. Platforms **MUST**
reject actions whose `continue_url` is not HTTPS. The URL is valid only until the
action's `expires_at`; after expiry the business **MUST** serve an explicit error
or explanation page (not a broken link). The URL **MUST** identify server-side
session state; businesses **MUST NOT** encode sensitive payment or booking
secrets in query parameters.

The platform **SHOULD** redirect the buyer to an action's `continue_url` if it
cannot process the action programmatically. For payment actions, this serves as
a fallback when the platform cannot use the `payment_context` for programmatic
processing.

**Post-payment return:** The platform **SHOULD** include a
`post_payment_return_request` object in the `POST /bookings` request body
whenever the redirect checkout path is used. Without it, the platform has no
way to predict or control where the buyer's browser will land after payment
completes or after the buyer cancels or abandons payment — making it impossible
to resume the booking flow reliably on the platform side.

If `post_payment_return_request` is present, the business **MUST** redirect the
buyer's browser (via HTTP GET) to `post_payment_return_request.url` — with all
`post_payment_return_request.params` key-value pairs appended verbatim as URL
query parameters — in both of the following terminal outcomes of the payment
action:

- **Payment completed** (successful or failed): buyer has reached a definitive
  payment result on the business's payment page.
- **Payment cancelled or abandoned**: buyer has explicitly cancelled, closed,
  or navigated away from the payment page without completing payment.

> **Note:** Businesses using server-side checkout configuration need the 
> return URL at checkout session creation time — before
> the buyer reaches the payment page. Because `post_payment_return_request` is
> present in the `POST /bookings` request, the business backend has it at exactly
> the right time.

`post_payment_return_request` contains two fields:

| Field    | Type   | Required | Description                                                                                                                                                                                                                                                         |
|----------|--------|----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `url`    | string | **Yes**  | The platform's return URL. The business MUST redirect the buyer's browser to this URL (via HTTP GET) after payment completes, is cancelled, or is abandoned, appending any `params` as query parameters.                                                            |
| `params` | object | No       | Query parameter key-value pairs (string values) the business MUST append verbatim to `url` when issuing the return redirect. Keys and values are opaque to the business — the platform uses them to carry whatever correlation state it needs to identify the session on return. |

#### 8.5.6 ACP Booking Extension

This section defines the integration with
the [Agentic Commerce Protocol (ACP)](https://agenticcommerce.dev/) for
businesses that declare `checkout_systems: ["acp"]`.

USP defines `dev.usp-protocol.services.booking` as a proper ACP extension using ACP's
native `capabilities.extensions` mechanism with JSONPath-based `extends`
declarations. The extension adds a **`booking`** field to ACP's `CheckoutSession`
response model (the same pattern as ACP's built-in extension fields such as
`discounts`), carrying scheduling context from USP.

**ACP Extension Declaration:**

```json
{
  "capabilities": {
    "extensions": [
      {
        "name": "dev.usp-protocol.services.booking",
        "extends": ["$.CheckoutSession.booking"],
        "spec": "https://usp-protocol.dev/specification#856-acp-booking-extension",
        "schema": "https://usp-protocol.dev/schemas/acp_booking_extension.json"
      }
    ]
  }
}
```

Versioning MAY use the `name@YYYY-MM-DD` suffix form (e.g.
`dev.usp-protocol.services.booking@2026-02-09`) per ACP extension conventions.

**Fulfillment options:** Scheduling services do not involve physical shipping.
Platforms SHOULD pass an empty `fulfillment_options: []` array when creating the
ACP checkout session. ACP requires this field; it need not be non-empty for
service bookings.

**ACP Checkout Session with USP Booking Extension:**

```json
{
  "id": "cs_usp_001",
  "status": "ready_for_payment",
  "currency": "usd",
  "line_items": [
    {
      "id": "li_001",
      "item": {
        "id": "svc_massage_001",
        "name": "Deep Tissue Massage",
        "unit_amount": 12000
      },
      "quantity": 1,
      "totals": [
        { "type": "subtotal", "display_text": "Subtotal", "amount": 12000 },
        { "type": "total", "display_text": "Total", "amount": 12000 }
      ]
    }
  ],
  "totals": [
    { "type": "subtotal", "display_text": "Subtotal", "amount": 12000 },
    { "type": "total", "display_text": "Total", "amount": 12000 }
  ],
  "fulfillment_options": [],
  "messages": [],
  "links": [],
  "capabilities": {
    "extensions": [
      {
        "name": "dev.usp-protocol.services.booking",
        "extends": ["$.CheckoutSession.booking"]
      }
    ]
  },
  "booking": {
    "booking_id": "bkg_456def",
    "service_id": "svc_massage_001",
    "service_type": "appointment",
    "slot": {
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00"
    }
  }
}
```

The `slot` object carries `start` and `end` only (ISO 8601 datetimes). It is a
simplified subset of USP's `SlotReference` (which also includes `id` and
`duration`); the extension needs only enough context to identify the booking time
range.

**Payment flow:**

1. **[USP] Create booking.** The platform calls `POST /bookings` and receives a
   booking with `status: requires_action` and an `actions` array containing a
   payment action with `payment_context`.
2. **[ACP] Create checkout session.** The platform maps the payment action's
   `payment_context` to an ACP checkout session create/update request, negotiates
   the `dev.usp-protocol.services.booking` extension, and populates the session **`booking`**
   field from USP metadata.
3. **[ACP] Process payment.** The platform runs ACP's agent-driven checkout flow:
   discovering payment handlers, optionally delegating payment credentials,
   submitting `payment_data` on `complete`, and handling payment interventions
   (e.g. 3DS). See the [ACP specification](https://agenticcommerce.dev/) for the
   full checkout lifecycle.
4. **[USP] Confirm payment.** After ACP checkout completes, the response includes
   an `order` object. The platform calls
   `POST /bookings/{booking_id}/confirm-payment` with `payment_result` containing
   the PSP **`transaction_id`** from the payment flow (ACP does not define a
   single normative `transaction_id` field on the order; platforms use the PSP or
   handler identifier), and **`order_reference`** from ACP **`order.id`** or
   **`order.order_number`** when present.
5. **[USP] Webhook notification.** The business sends a `booking.confirmed`
   webhook (if no other actions remain pending).

**Deposit bookings:** When `payment_context.amount_due` reflects a deposit amount
(see [Section 8.5.7](#857-deposit-and-refund-rules)), the ACP checkout session
cart total reflects that deposit. The platform sends
`payment_result.status: "deposit_paid"` on `confirm-payment`. The remainder is
due at service time per the service's cancellation policy.

**Line item mapping (USP payment action to ACP):**

| USP `actions[type=payment].payment_context` Field | ACP Checkout Session Field |
|---------------------------------------------------|----------------------------|
| `line_items[].item_id` | `line_items[].item.id` |
| `line_items[].label` | `line_items[].item.name` |
| `line_items[].amount` | `line_items[].item.unit_amount` |
| `line_items[].quantity` | `line_items[].quantity` |
| `amount_due` | `totals` entry with `type: "total"` (see `amount`) |
| `currency` | `currency` (lowercase per ACP) |
| `metadata.booking_id` | `booking.booking_id` |
| `metadata.service_id` | `booking.service_id` |
| `metadata.service_type` | `booking.service_type` |
| `metadata.slot_start` | `booking.slot.start` |

**Currency convention:** ACP uses lowercase ISO 4217 codes (e.g. `"usd"`).
Platforms MUST normalize USP's uppercase currency values when constructing the ACP
session.

#### 8.5.7 Deposit and Refund Rules

| Scenario                   | `amount_due`   | Behavior                                          |
|----------------------------|----------------|---------------------------------------------------|
| `at_booking`               | Full amount    | Payment must complete before booking confirms.    |
| `deposit_required`         | Deposit amount | Deposit collected now; remainder at service time. |
| `at_service`               | 0              | No upfront payment; collected in person.          |
| Cancellation (free window) | -              | Full refund of collected amount.                  |
| Cancellation (late)        | -              | Refund = collected - cancellation fee.            |
| Business-initiated cancel  | -              | Full refund. No fees.                             |

For deposit bookings, the payment action's `payment_context.amount_due` reflects
the deposit amount (not the full service price). The full service price is
carried in `payment.amount` for informational purposes.

### 8.6 End-to-End Flows

Subsections use the same structure as [Section 7.7](#77-end-to-end-flows)
(UCP-Native Mode): preamble, sequence diagram, then JSON for each USP step.
REST paths and envelopes are defined in [`openapi/usp-rest.json`](openapi/usp-rest.json);
MCP tool mappings in [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json).

> See [Section 8.7](#87-payment-path-comparison) for a comparison of all payment
> paths across both deployment modes.

#### 8.6.1 Free Service Flow (Standalone)

Same scheduling path as [Section 7.7.1](#771-free-service-flow-ucp-native); only
discovery uses [`/.well-known/usp`](#82-business-profile-well-knownusp) instead
of UCP.

> **Applies when:** Standalone Mode. Service: `requires_payment: false`.
> `checkout_systems` not required.

> **JSON Schema:** [/$defs/Booking](schemas/booking.json). See
> [Section 5.3.1](#531-create-booking---post-bookings).

```mermaid
sequenceDiagram
    participant P as Platform / Agent
    participant B as Business

    P->>B: 1. List Services (type: group)
    B-->>P: Service Catalog (Community Yoga, requires_payment: false)
    P->>B: 2. Query Availability (svc_yoga_free, March 18)
    B-->>P: Available Slots (10:00 AM, 6 spots remaining)
    Note over P: User selects 10:00 AM slot
    opt Business supports holds
    P->>B: 3. Hold Slot (slot_20260318_1000, spots: 1)
    B-->>P: Hold (hold_id: hold_free_001, expires_at: +10min)
    end
    P->>B: 4. Create Booking (service, slot, buyer, hold_id if held)
    B-->>P: Booking (status: confirmed)
    Note over P,B: Done. No payment step needed.
```

**`POST /bookings` — request:**

```json
{
  "service_id": "svc_yoga_free",
  "slot_id": "slot_20260318_1000",
  "hold_id": "hold_free_001",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1
}
```

**`POST /bookings` — response (excerpt):**

```json
{
  "booking": {
    "id": "bkg_789ghi",
    "service_id": "svc_yoga_free",
    "status": "confirmed",
    "confirmation_mode": "auto"
  }
}
```

#### 8.6.2 Embedded Payment Flow (Paid Service)

When `checkout_systems` includes `embedded`, the platform charges the buyer
using the `payment_context` from the payment action, then calls
`confirm-payment`. No separate ACP session and no redirect-only path is required
for this example.

> **Applies when:** Standalone Mode. `checkout_systems` includes `"embedded"`.
> Service: `requires_payment: true`, `payment_timing: at_booking`,
> `confirmation_mode: auto`.

> **JSON Schema:** [/$defs/Booking](schemas/booking.json), [/$defs/PaymentContext](schemas/booking.json).
> Operations: [Section 5.3.1](#531-create-booking---post-bookings),
> [Section 5.3.7](#537-confirm-payment---post-bookingsbooking_idconfirm-payment).

```mermaid
sequenceDiagram
    participant P as Platform
    participant B as Business
    participant CS as Checkout System
    participant PSP as Payment Service Provider

    rect rgb(230, 245, 255)
    Note over P,PSP: USP - Catalog & Booking
    P->>B: 1. List Services
    B-->>P: Service Catalog
    P->>B: 2. Query Availability (service_id, date range)
    B-->>P: Available Slots
    Note over P: User selects a slot
    opt Business supports holds
    P->>B: 3. Hold Slot (slot_id)
    B-->>P: Hold (hold_id, expires_at)
    end
    P->>B: 4. Create Booking (service, slot, buyer, hold_id if held)
    B-->>P: Booking (status: requires_action, actions: [payment])
    end

    rect rgb(255, 243, 224)
    Note over P,PSP: Checkout System (embedded / programmatic)
    P->>CS: 5. Process payment (using payment_context from payment action)
    CS->>PSP: 6. Acquire + process token
    PSP-->>CS: Payment processed
    CS-->>P: Payment result (transaction_id)
    end

    rect rgb(230, 245, 255)
    Note over P,PSP: USP — Confirmation
    P->>B: 7. confirm-payment (payment_result)
    B-->>P: Booking (status: confirmed)
    B-->>P: 8. webhook: booking.confirmed
    end
```

**1. `POST /bookings` — request (no `post_payment_return_request`):**

```json
{
  "service_id": "svc_massage_001",
  "slot_id": "slot_20260316_1400",
  "hold_id": "hold_xyz789",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "phone_number": "+12125551234"
  },
  "party_size": 1
}
```

**2. `POST /bookings` — response (`requires_action`, payment action):**

See [Section 5.3.1](#531-create-booking---post-bookings) for the full paid-service
example; the booking has `actions[]` with `type: payment`, `payment_context`, and
`continue_url`.

**3. `POST /bookings/{booking_id}/confirm-payment` — request:**

```json
{
  "payment_result": {
    "status": "paid",
    "provider": "stripe",
    "transaction_id": "txn_abc123",
    "amount_paid": 12000,
    "currency": "USD",
    "order_reference": "ord_xyz789"
  }
}
```

**4. `POST /bookings/{booking_id}/confirm-payment` — response (excerpt):**

```json
{
  "booking": {
    "id": "bkg_456def",
    "status": "confirmed",
    "payment": {
      "status": "paid",
      "timing": "at_booking",
      "amount": 12000,
      "currency": "USD",
      "amount_due": 0,
      "transaction_id": "txn_abc123"
    }
  }
}
```

#### 8.6.3 Redirect Payment Flow (Paid Service)

When `checkout_systems` includes `redirect`, the buyer completes payment on the
business-hosted page at the payment action's `continue_url`, which is the trusted
surface for this path ([Section 8.5](#85-payment-integration)). The platform
**SHOULD** send `post_payment_return_request` on `POST /bookings` so the business
can return the buyer to the platform after pay, cancel, or abandon.

> **Applies when:** Standalone Mode. `checkout_systems` includes `"redirect"`.
> Service: `requires_payment: true`, `payment_timing: at_booking`,
> `confirmation_mode: auto`.

> **JSON Schema:** [/$defs/PostPaymentReturnRequest](schemas/booking.json),
> [/$defs/Booking](schemas/booking.json).

```mermaid
sequenceDiagram
    participant P as Platform
    participant Br as BuyerBrowser
    participant B as Business
    participant CS as CheckoutSystem

    rect rgb(230, 245, 255)
    Note over P,B: USP — Booking
    P->>B: POST /bookings (includes post_payment_return_request)
    B-->>P: booking (requires_action, continue_url)
    end

    rect rgb(255, 243, 224)
    Note over P,Br: Redirect checkout
    P->>Br: Open continue_url (business payment page)
    Br->>B: Complete or abandon payment
    B->>Br: Redirect GET to post_payment_return_request.url + params
    Br->>P: Return to platform
    end

    rect rgb(230, 245, 255)
    Note over P,B: USP — confirm-payment
    P->>B: confirm-payment (payment_result)
    B-->>P: booking (confirmed)
    end
```

**1. `POST /bookings` — request (with return URL):**

```json
{
  "service_id": "svc_massage_001",
  "slot_id": "slot_20260316_1400",
  "hold_id": "hold_xyz789",
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com"
  },
  "party_size": 1,
  "post_payment_return_request": {
    "url": "https://platform.example.com/booking/return",
    "params": { "session_id": "plat-sess-abc123" }
  }
}
```

**2–4.** Response and `confirm-payment` match [Section 8.6.2](#862-embedded-payment-flow-paid-service);
the payment action's `continue_url` is the business payment page per
[Section 8.5.5](#855-redirect-flow-and-post-payment-return).

#### 8.6.4 ACP Payment Flow (Paid Service)

When `checkout_systems` includes `acp`, the platform maps the USP payment action
to an ACP checkout session (including `dev.usp-protocol.services.booking`), then confirms
via USP `confirm-payment`. See [Section 8.5.6](#856-acp-booking-extension).

> **Applies when:** Standalone Mode. `checkout_systems` includes `"acp"`.
> Service: `requires_payment: true`, `payment_timing: at_booking`,
> `confirmation_mode: auto`.

> **JSON:** USP booking — [schemas/booking.json](schemas/booking.json). ACP
> session shape — [Section 8.5.6](#856-acp-booking-extension) and ACP docs.

```mermaid
sequenceDiagram
    participant P as Platform
    participant B as Business
    participant ACP as ACP
    participant PSP as Payment Service Provider

    rect rgb(230, 245, 255)
    Note over P,PSP: USP - Catalog & Booking
    P->>B: 1-4. List services, query, hold (if supported), create booking
    B-->>P: Booking (status: requires_action, actions: [payment])
    end

    rect rgb(255, 243, 224)
    Note over P,PSP: ACP Checkout
    P->>ACP: 5. Create checkout session (payment_context + booking extension)
    ACP->>PSP: 6. Process payment
    PSP-->>ACP: Payment processed
    ACP-->>P: 7. Completed session (order)
    end

    rect rgb(230, 245, 255)
    Note over P,PSP: USP — Confirmation
    P->>B: 8. confirm-payment (payment_result)
    B-->>P: Booking (status: confirmed)
    B-->>P: 9. webhook: booking.confirmed
    end
```

**ACP checkout session (excerpt, after mapping from `payment_context`):**

```json
{
  "id": "cs_usp_001",
  "status": "ready_for_payment",
  "currency": "usd",
  "line_items": [
    {
      "id": "li_001",
      "item": {
        "id": "svc_massage_001",
        "name": "Deep Tissue Massage",
        "unit_amount": 12000
      },
      "quantity": 1,
      "totals": [
        { "type": "subtotal", "display_text": "Subtotal", "amount": 12000 },
        { "type": "total", "display_text": "Total", "amount": 12000 }
      ]
    }
  ],
  "totals": [
    { "type": "subtotal", "display_text": "Subtotal", "amount": 12000 },
    { "type": "total", "display_text": "Total", "amount": 12000 }
  ],
  "fulfillment_options": [],
  "messages": [],
  "links": [],
  "capabilities": {
    "extensions": [
      {
        "name": "dev.usp-protocol.services.booking",
        "extends": ["$.CheckoutSession.booking"]
      }
    ]
  },
  "booking": {
    "booking_id": "bkg_456def",
    "service_id": "svc_massage_001",
    "service_type": "appointment",
    "slot": {
      "start": "2026-03-16T14:00:00-04:00",
      "end": "2026-03-16T15:00:00-04:00"
    }
  }
}
```

**`confirm-payment`** uses `order_reference` from the ACP order (`order.id` or
`order.order_number`) when present, and `transaction_id` from the PSP or payment
handler result.

#### 8.6.5 Deposit Flow (Paid Service)

A paid booking with `payment_timing: deposit_required`. The payment action's
`payment_context.amount_due` is the deposit; `payment.amount` carries the full
service price. Example uses `checkout_systems` including `embedded`; other
checkout systems follow the same USP steps.

> **Applies when:** Standalone Mode. Service: `requires_payment: true`,
> `payment_timing: deposit_required`, `confirmation_mode: auto`.

```mermaid
sequenceDiagram
    participant P as Platform
    participant B as Business
    participant CS as Checkout System
    participant PSP as Payment Service Provider

    P->>B: 1-4. Discover, query, hold, create booking
    B-->>P: requires_action (payment_context.amount_due = deposit)
    P->>CS: 5. Process deposit payment
    CS->>PSP: Charge deposit
    PSP-->>CS: OK
    P->>B: 6. confirm-payment (status: deposit_paid)
    B-->>P: booking confirmed (deposit paid)
```

**`POST /bookings` — response (excerpt):**

```json
{
  "booking": {
    "id": "bkg_deposit_001",
    "status": "requires_action",
    "payment": {
      "status": "pending",
      "timing": "deposit_required",
      "amount": 12000,
      "currency": "USD",
      "amount_due": 6000,
      "deposit_amount": 6000
    },
    "actions": [
      {
        "type": "payment",
        "status": "pending",
        "continue_url": "https://business.example.com/pay/bkg_deposit_001",
        "expires_at": "2026-03-16T13:10:00-04:00",
        "payment_context": {
          "amount_due": 6000,
          "currency": "USD",
          "description": "Deposit: Deep Tissue Massage – Mar 16, 2:00 PM",
          "line_items": [
            {
              "label": "Deep Tissue Massage (deposit)",
              "amount": 6000,
              "quantity": 1,
              "item_id": "svc_massage_001"
            }
          ],
          "metadata": {
            "booking_id": "bkg_deposit_001",
            "service_id": "svc_massage_001",
            "service_type": "appointment",
            "slot_start": "2026-03-16T14:00:00-04:00"
          }
        }
      }
    ]
  }
}
```

**`confirm-payment` — request (deposit):**

```json
{
  "payment_result": {
    "status": "deposit_paid",
    "provider": "stripe",
    "transaction_id": "txn_dep_001",
    "amount_paid": 6000,
    "currency": "USD",
    "order_reference": "ord_dep_001"
  }
}
```

The remainder of the service price is due at service time per
[Section 8.5.7](#857-deposit-and-refund-rules).

### 8.7 Payment Path Comparison

This section compares **all** payment paths across [UCP-Native Mode](#7-ucp-native-mode)
and [Standalone Mode](#8-standalone-mode). Detailed JSON and diagrams appear in
[Section 7.7](#77-end-to-end-flows) and [Section 8.6](#86-end-to-end-flows).

| Aspect | Free Service | UCP Checkout | Embedded | Redirect | ACP | Deposit |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Deployment mode** | Both ([§7.7.1](#771-free-service-flow-ucp-native), [§8.6.1](#861-free-service-flow-standalone)) | UCP-Native ([§7.7.2](#772-paid-service-flow-ucp-checkout)) | Standalone ([§8.6.2](#862-embedded-payment-flow-paid-service)) | Standalone ([§8.6.3](#863-redirect-payment-flow-paid-service)) | Standalone ([§8.6.4](#864-acp-payment-flow-paid-service)) | Standalone ([§8.6.5](#865-deposit-flow-paid-service)) |
| **USP scheduling steps** | List / query / hold / create booking | List / query / hold / (checkout replaces create booking) | List / query / hold / create booking | Same as Embedded | Same as Embedded | Same as Embedded |
| **Payment mechanism** | None | UCP `create_checkout` + `complete_checkout` | `payment_context` + `confirm-payment` | Same + browser `continue_url` + `post_payment_return_request` | ACP session + `confirm-payment` | `confirm-payment` with `deposit_paid` |
| **Checkout calls** | None | UCP | Platform PSP | Business page + PSP | ACP + PSP | Platform or redirect PSP |
| **Atomicity** | N/A | Single UCP transaction at `complete_checkout` | Two-phase (pay then confirm) | Two-phase | Two-phase | Two-phase (deposit now) |
| **Buyer redirect** | No | Per UCP escalation | Optional (`continue_url`) | Yes (payment or return URL) | Per ACP | Optional |

---

## 9. Transport Bindings

USP is transport-agnostic. The protocol defines operations and schemas
independent of the wire format. This section specifies how USP operations map to
each supported transport.

### 9.1 REST Binding

The REST binding uses HTTP/1.1 (or higher) with JSON request/response bodies.
All examples in this specification use the REST binding.

- **Schema format:** OpenAPI 3.x (JSON)
- **Authoritative data shapes:** Normative JSON Schema definitions for domain
  objects live under [`schemas/`](schemas/) (`$defs` per file). The
  machine-readable [`openapi/usp-rest.json`](openapi/usp-rest.json) references
  those documents by their absolute canonical `$id` URIs (for example
  `https://usp-protocol.dev/schemas/services/catalog.json#/$defs/Service`) and
  is **not** self-contained unless **bundled**. Implementations and tools MUST
  resolve external `$ref`s from the authority origin (or use a pre-bundled
  copy). A single-file bundle can be produced with OpenAPI bundlers (for
  example [Redocly CLI](https://redocly.com/docs/cli/) `bundle` or
  `@apidevtools/swagger-cli`).
- **Content type:** `application/json`
- **Capability negotiation:** Platform advertises its profile URI via the
  `USP-Agent` header using Dictionary Structured Field syntax ([RFC 8941]):

```
POST /services/list HTTP/1.1
Host: business.example.com
USP-Agent: profile="https://agent.example/profiles/scheduling-agent.json"
Content-Type: application/json

{"filters": {"type": "appointment"}}
```

- **Error responses:** USP uses [RFC 9457] Problem Details for HTTP API error
  responses. USP distinguishes between **protocol errors** and **business
  outcome errors**:

  **Business outcome errors** (e.g., slot unavailable, hold expired, capacity
  exceeded) return **HTTP 200** with a `messages[]` array on
  the **response** object. The `messages[]` array is a response-level
  construct — it is not a field on the booking or service object. Each message
  has `type` (`error`, `warning`, `info`), `code`, `content`, optional
  `content_type` (`plain` or `markdown`, default `plain`), optional `severity`,
  and an optional `path` field (RFC 9535 JSONPath).

  The `messages[]` array is available on **all** USP response envelopes,
  including catalog responses (`/services/list`, `/services/{service_id}`,
  `/services/feed`), not only state-modifying operations. On catalog responses,
  messages enable partial-success signalling (e.g., some services could not be
  loaded), filter feedback, service-level warnings, and deprecation notices.
  This aligns with the UCP message model.

  **Protocol errors** (e.g., malformed requests, authentication failures) use
  standard HTTP status codes with [RFC 9457] Problem Details:

| HTTP Status                 | USP Meaning                                                                          |
|-----------------------------|--------------------------------------------------------------------------------------|
| `200 OK`                    | Operation succeeded, or business outcome error (check `messages[]` array for errors) |
| `201 Created`               | Resource successfully created (bookings, holds, registry entries, waitlist entries, feed subscriptions) |
| `400 Bad Request`           | Protocol error: malformed JSON, missing required fields, invalid profile URL         |
| `401 Unauthorized`          | Protocol error: authentication required or invalid credentials                       |
| `403 Forbidden`             | Protocol error: platform profile not in business allowlist                           |
| `404 Not Found`             | Protocol error: the resource identified in the request path does not exist ([Section 9.4.1](#941-choosing-the-error-family)) |
| `405 Method Not Allowed`    | Protocol error: the path exists but the binding does not define the request method for it. The response **MUST** carry an `Allow` header ([RFC 9110] Section 15.5.6) and uses `type` `about:blank` |
| `409 Conflict`              | Protocol error: the request conflicts with the current state of the target resource ([RFC 9110] Section 15.5.10). Examples: an idempotency key reused with different parameters, or a `confirm-payment` the business cannot verify or complete. Not retryable unchanged; clients branch on the Problem `type` |
| `422 Unprocessable Entity`  | Protocol error: request is syntactically valid but structurally invalid              |
| `424 Failed Dependency`     | Protocol error: business profile unreachable                                         |
| `429 Too Many Requests`     | Protocol error: rate limited; retry after `Retry-After` header                       |
| `500 Internal Server Error` | Protocol error: unexpected server failure                                            |
| `501 Not Implemented`       | Protocol error: the operation is defined by this specification at a SHOULD or MAY level and this deployment does not implement it. Uses `type` `about:blank`. Not retryable |
| `503 Service Unavailable`   | Protocol error: business temporarily unable to handle requests; retry after `Retry-After` header |

A `500` signals an unexpected, possibly transient failure, and clients may
retry it. A business **MUST NOT** use `500` for a condition that will not
change on retry, such as a missing resource, an unsupported method, or an
unimplemented optional operation.

#### 9.1.1 Idempotency

State-modifying operations (booking creation, cancellation, rescheduling, hold
creation, confirm-payment) **SHOULD** support idempotency via the
`Idempotency-Key` header, consistent
with [draft-ietf-httpapi-idempotency-key-header]:

- The platform **SHOULD** send an `Idempotency-Key` header (UUID v4 recommended)
  with all state-modifying requests.
- The business **MUST** store the idempotency key with the operation result for
  at least 24 hours.
- Two requests have the same parameters when they call the same operation on the
  same resource and their bodies are equal as parsed JSON (on MCP, the tool
  `arguments` without `_meta`).
- If the business receives a request with a previously seen `Idempotency-Key` and
  the same parameters, it **MUST** return the cached result without re-executing
  the operation.
- If the business receives a request with a previously seen `Idempotency-Key` but
  different parameters, it **MUST** return `409 Conflict`.
- If a replayed request also carries a conditional-write precondition
  (`If-Match`, or `_meta.usp.if_match` on MCP), the business **MUST** return the
  stored result **without** re-evaluating that precondition
  ([Section 5.6](#56-conditional-writes-and-concurrency)). The caller's revision
  was current when the original request succeeded, and that request changed it,
  so re-checking on replay would reject a call that had already been applied -
  turning a dropped response into a permanent failure.

```
POST /bookings HTTP/1.1
Host: business.example.com
USP-Agent: profile="https://agent.example/profiles/scheduling-agent.json"
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
Content-Type: application/json

{"service_id": "svc_haircut_001", "slot_id": "slot_20260315_0900", ...}
```

Idempotency is critical for booking operations where network retries could
create duplicate reservations. For read-only operations (`GET`,
`POST /services/list`, `POST /availability/query`), idempotency keys are not
required.

**Test vector:** [`109-idempotency-key-reused-with-a-different-body`](tests/vectors/flow/109-idempotency-key-reused-with-a-different-body.json)
pins both cases.

#### 9.1.2 Pagination

Several USP operations return paginated result sets. All paginated operations
use the same cursor-based model described here.

**Request fields (for paginated operations):**

| Field    | Type    | Required | Description                                                                                               |
|----------|---------|----------|-----------------------------------------------------------------------------------------------------------|
| `cursor` | string  | No       | Opaque cursor string from the previous response's `pagination.cursor`. Omit on the first request.         |
| `limit`  | integer | No       | Requested page size. Businesses **MAY** apply a lower or upper cap and **SHOULD** document their default. |

**Response fields:**

| Field              | Type    | Required | Description                                                                       |
|--------------------|---------|----------|-----------------------------------------------------------------------------------|
| `pagination.cursor`    | string\|null | **Yes** | Opaque cursor to pass in the next request. `null` when there are no more pages. |
| `pagination.has_more`  | boolean | **Yes** | `true` if additional pages exist; `false` on the last page.                       |

**Semantics:**

- Cursors are opaque strings. Platforms **MUST NOT** attempt to parse or
  construct them.
- Businesses **SHOULD** honor a cursor for at least 60 seconds after it is
  issued. Platforms that retry after cursor expiry **MAY** receive a
  `cursor_expired` error and **SHOULD** restart from the first page.
- Result ordering is operation-specific and is stated at each operation. For
  `POST /availability/query`, slots are returned in ascending `start` order.
- Businesses **SHOULD** use a default page size of 50 items for slot queries
  and 20 items for service lists.

> **Feed endpoint naming exception:** The `GET /services/feed` endpoint
> ([Section 3.1](#31-service-catalog-feed)) names its response field
> `next_cursor` rather than `cursor`. Only the **name** differs. The value is an
> opaque cursor governed by the same rules as this section: platforms **MUST
> NOT** parse or construct it. The feed orders items by `(modified_at, id)`
> ascending so that the cursor denotes a stable position in a resumable stream.

#### 9.1.3 Discovery

This subsection specifies **profile discovery** for the REST binding: how
platforms learn a business's REST endpoints via the business profile. It does
**not** cover catalog discovery ([Section 6](#6-discovery-registry-optional)) or
platform onboarding ([Section 1.2](#12-terminology)).

Platforms discover a business's REST endpoints through the business profile published at `/.well-known/usp` ([Section 8.2](#82-business-profile-well-knownusp)). The profile's `usp.services` array lists supported USP operations with their base URLs and transport type. Platforms **MUST** filter for entries where `transport` is `"rest"` to locate REST endpoints.

On each request, the platform identifies itself by sending the `USP-Agent` header with Dictionary Structured Field syntax ([RFC 8941]), carrying the platform's profile URI:

```
USP-Agent: profile="https://agent.example/profiles/scheduling-agent.json"
```

The business resolves the platform profile to perform capability negotiation ([Section 8.3](#83-capability-negotiation)). For UCP-Native deployments, profile discovery is inherited from `/.well-known/ucp` ([Section 7.2](#72-profile-registration-in-well-knownucp)).

> **Schema reference:** Business profile — [`schemas/profile.json#/$defs/BusinessProfile`](schemas/profile.json). Platform profile — [`schemas/profile.json#/$defs/PlatformProfile`](schemas/profile.json). Service binding — [`schemas/usp.json#/$defs/ServiceBinding`](schemas/usp.json).

#### 9.1.4 Request Signing

State-modifying REST requests (POST, PUT, DELETE on bookings, holds, waitlist, registry) **SHOULD** be signed using HTTP Message Signatures [RFC 9421] to ensure integrity and authenticity. Signing is the **RECOMMENDED** way to satisfy the privileged-operation authentication requirement of [Section 10.1.6](#1016-platform-authentication-for-privileged-operations) when the platform has no pre-established credential with the business: it requires no prior credential exchange, so it scales unchanged from a single well-known platform to a large population of distinct personal-agent instances. Request signing uses the same infrastructure as webhook signing ([Section 10.1.1](#1011-webhook-security)).

**Signed components:** The covered components are the same set [UCP] requires for its REST binding, so that one signature satisfies a USP verifier and a UCP verifier alike. The signature **MUST** cover `@method`, `@authority`, and `@path`. It **MUST** additionally cover each of the following when present on the request: `@query`, `usp-agent` (or `ucp-agent`, in UCP-Native Mode), `idempotency-key`, `content-digest`, and `content-type`.

> **Do not substitute `@target-uri` for `@authority` and `@path`.** A verifier
> that enforces covered components (as [UCP] does) treats a request whose
> target components are absent from the covered set as unsigned, so a signature
> covering only `@target-uri` fails verification. `@target-uri` **MAY** be
> covered in addition, never instead.

**Signature parameters:** `keyid` **MUST** identify the signing key. `created` is **OPTIONAL** for request signing, matching [UCP]: request replay protection is provided at the business layer by the signed `Idempotency-Key` (see the replay paragraph below), not by a signature timestamp. A signer that includes `created` **MUST** express it as an RFC 9421 signature parameter (`;created=...`), not as a covered component identifier.

**Algorithm and encoding:** Verifiers **MUST** support verifying `ES256` (ECDSA P-256 with SHA-256), which is the baseline [UCP] and USP share. Signers **SHOULD** default to `ES256` absent a specific counterparty constraint. ECDSA signature values **MUST** use the fixed-width raw `r||s` encoding required by [RFC 9421] (64 bytes for P-256), not ASN.1/DER; several common crypto libraries emit DER by default and require explicit conversion. `Content-Digest` is computed over the raw body bytes per [RFC 9530] using `sha-256`; intermediaries **MUST NOT** re-serialize JSON bodies, as that invalidates the signature.

**Replay protection:** Platforms **SHOULD** send `Idempotency-Key` on state-modifying privileged requests ([Section 9.1.1](#911-idempotency)) and, when signing, **MUST** include it in the covered components so it cannot be altered in transit. Businesses **SHOULD** reject or de-duplicate replays on that key. USP does not impose a signature-timestamp freshness window on requests; where a business does enforce one (or where a signature carries `created`/`expires` for an external profile such as Web Bot Auth), it **MUST** be applied in addition to, not instead of, idempotency-key de-duplication.

**Platform signing keys:** When a platform signs requests, it **MUST** publish signing material in the platform profile ([Section 8.2.3](#823-platform-profile)) via the top-level `keys` array (UCP-canonical). It **MAY** also publish an identical `signing_keys` array during transition; dual-publish is **RECOMMENDED**. Verifiers **MUST** resolve a `keyid` against `keys` first and fall back to `signing_keys` otherwise (same rule as [Section 10.1.1](#1011-webhook-security)). Businesses that require HTTP Message Signatures for privileged operations **MUST** advertise this in their business profile's `authorization` object (see [Section 10.1.6](#1016-platform-authentication-for-privileged-operations) and [`schemas/profile.json`](schemas/profile.json) `$defs/AuthorizationPolicy`). A platform that does **not** sign requests
publishes no `keys` and remains conformant; in particular a
`platform_key_pop` proof is carried in-band and is not request signing in this
sense, so it does not trigger this requirement on either binding
([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)).

**Example:**

```http
POST /bookings HTTP/1.1
Host: business.example.com
Content-Type: application/json
USP-Agent: profile="https://agent.example/profiles/scheduling-agent.json"
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
Content-Digest: sha-256=:RK/0qy18MlBSVnWgjwz6lZEWjP/lF5HF9bvEF8FabDg=:
Signature-Input: sig1=("@method" "@authority" "@path" "usp-agent" "idempotency-key" "content-digest" "content-type");keyid="platform-2026"
Signature: sig1=:MEUCIQDXyK9N3p5Rt...:

{"service_id": "svc_haircut_001", "slot_id": "slot_20260315_0900", ...}
```

> **MCP note:** The MCP binding is subject to the same Section 10.1.6 privileged-operation floor as REST. When MCP runs over HTTP, platforms **SHOULD** satisfy that floor with the same HTTP-layer mechanisms as REST (RFC 9421 `Signature` / `Signature-Input`, `Authorization: Bearer`, or mTLS) keyed off `_meta.usp.profile` (the MCP equivalent of `USP-Agent`). When the credential must ride inside the tool call (stdio MCP, or a `booking_scoped_credential`), carry it in `_meta.usp.authorization` per [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json) `components.schemas.McpAuthorization`. Transport integrity of the MCP session itself (stdio pipe or HTTP-SSE with TLS) remains necessary but is **not** a substitute for Section 10.1.6 platform authentication on privileged methods.

#### 9.1.5 REST Binding Conformance

A conforming REST binding implementation **MUST:**

1. Serve all endpoints over HTTPS (TLS 1.2 or later).
2. Accept and return `application/json` on all endpoints.
3. Return [RFC 9457] Problem Details for protocol errors.
4. Return business outcome errors as HTTP 200 with a `messages[]` array on the response object.
5. Support the `USP-Agent` header on all requests ([Section 9.1.3](#913-discovery)).
6. Return `201 Created` for resource creation operations (bookings, holds, registry entries, waitlist entries, feed subscriptions).
7. When the implementation emits webhook payloads or advertises outbound webhook delivery, implement webhook signing per [Section 10.1.1](#1011-webhook-security). Implementations that do neither satisfy this item without implementing webhook signing.
8. Emit every JSON member name in request bodies, response bodies, and webhook payloads exactly as the schemas define it (snake_case), never a camelCase or otherwise restyled form ([Member Names](#member-names)).

A conforming REST binding implementation **SHOULD:**

1. Support the `Idempotency-Key` header on state-modifying operations ([Section 9.1.1](#911-idempotency)).
2. Sign state-modifying requests using HTTP Message Signatures [RFC 9421] ([Section 9.1.4](#914-request-signing)).
3. Support cursor-based pagination per [Section 9.1.2](#912-pagination).

> **Observability join:** The optional money-path correlation join recommended in [Section 9.7](#97-observability-join-non-normative-recommendation) is outside this conformance checklist. On REST, participating clients and servers carry it via the `USP-Correlation-Id` header.

> **Schema reference:** [`openapi/usp-rest.json`](openapi/usp-rest.json)

### 9.2 MCP Binding

The MCP (Model Context Protocol) binding uses JSON-RPC 2.0 over stdio or
HTTP-SSE, designed for AI agents that interact with USP via tool calls.

- **Schema format:** OpenRPC (JSON)
- **Authoritative data shapes:** As with the REST binding, domain types are defined once under [`schemas/`](schemas/); [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json) uses relative `$ref`s into those `$defs` and requires the same multi-file resolution (or bundling) as [`openapi/usp-rest.json`](openapi/usp-rest.json).
- **Transport:** JSON-RPC 2.0

#### 9.2.1 Method Mapping

Each USP REST operation maps to a JSON-RPC method:

| REST Operation                                | MCP Method Name                | Description                             |
|-----------------------------------------------|--------------------------------|-----------------------------------------|
| `POST /services/list`                         | `usp_services_list`            | List services from catalog              |
| `GET /services/{service_id}`                  | `usp_services_get`             | Get a single service                    |
| `POST /services/lookup`                       | `usp_services_lookup`          | Batch-get services by ID                |
| `GET /services/feed`                          | `usp_services_feed`            | Get service catalog feed                |
| `POST /services/feed/subscriptions`           | `usp_services_feed_subscribe`  | Create a feed subscription              |
| `GET /services/feed/subscriptions/{subscription_id}` | `usp_services_feed_subscription_get` | Get a feed subscription           |
| `DELETE /services/feed/subscriptions/{subscription_id}` | `usp_services_feed_unsubscribe` | Cancel a feed subscription (terminal) |
| `POST /services/feed/subscriptions/{subscription_id}/pause` | `usp_services_feed_subscription_pause` | Pause delivery, retaining the cursor |
| `POST /services/feed/subscriptions/{subscription_id}/resume` | `usp_services_feed_subscription_resume` | Resume delivery from the retained cursor |
| `POST /availability/query`                    | `usp_availability_query`       | Query time slots                        |
| `POST /availability/holds`                    | `usp_availability_hold`        | Hold a slot (requires `holds: true`)    |
| `DELETE /availability/holds/{hold_id}`        | `usp_availability_release`     | Release a hold (requires `holds: true`) |
| `POST /bookings`                              | `usp_bookings_create`          | Create a booking                        |
| `GET /bookings/{booking_id}`                  | `usp_bookings_get`             | Get a booking                           |
| `PUT /bookings/{booking_id}`                  | `usp_bookings_update`          | Update a booking                        |
| `POST /bookings/{booking_id}/confirm`         | `usp_bookings_confirm`         | Confirm a booking (business-initiated, manual mode) |
| `POST /bookings/{booking_id}/cancel`          | `usp_bookings_cancel`          | Cancel a booking                        |
| `POST /bookings/{booking_id}/reschedule`      | `usp_bookings_reschedule`      | Reschedule a booking                    |
| `POST /bookings/{booking_id}/confirm-payment` | `usp_bookings_confirm_payment` | Confirm payment for a booking           |
| `POST /waitlist`                              | `usp_waitlist_join`            | Join a waitlist                         |
| `POST /waitlist/list`                         | `usp_waitlist_list`            | List waitlist entries                   |
| `GET /waitlist/{entry_id}`                    | `usp_waitlist_get`             | Get waitlist entry                      |
| `DELETE /waitlist/{entry_id}`                 | `usp_waitlist_leave`           | Leave waitlist                          |
| `POST /waitlist/{entry_id}/accept`            | `usp_waitlist_accept`          | Accept a waitlist offer                 |
| `POST /waitlist/{entry_id}/decline`           | `usp_waitlist_decline`         | Decline a waitlist offer                |
| `POST /services/{service_id}/eligibility-checks` | `usp_booking_questions_check_eligibility` | Preflight eligibility check (booking questions extension) |
| `POST /registry/businesses`                   | `usp_registry_register`        | Register business (discovery registry)  |
| `POST /registry/search_business`              | `usp_registry_search_business` | Search businesses (discovery registry)  |
| `POST /registry/search_services`              | `usp_registry_search_services` | Search services (discovery registry)    |
| `GET /registry/businesses/{id}`             | `usp_registry_get`             | Get registration by ID                  |
| `PUT /registry/businesses/{id}`               | `usp_registry_update`          | Update registration                     |
| `DELETE /registry/businesses/{id}`          | `usp_registry_delete`          | Delete registration                     |

**This mapping is total.** Every REST operation in
[`openapi/usp-rest.json`](openapi/usp-rest.json) has exactly one MCP method in
[`openrpc/usp-mcp.json`](openrpc/usp-mcp.json), and every MCP method maps back to
exactly one REST operation. The only REST path without a row is
`GET /.well-known/usp`, which is profile discovery rather than an operation; MCP
clients discover the same profile through `tools/list` and the
`_meta.usp.profile` binding described in
[Section 9.2.2](#922-requestresponse-format).

A capability advertised over one binding **MUST** be reachable over the other.
A business that advertises MCP but implements only part of the method set is
**not** conforming: it **MUST** either implement the whole set for the
capabilities it advertises, or not advertise MCP in `transports` at all
([Section 9.2.4](#924-mcp-binding-conformance)). The exception is an operation
this specification makes optional at a SHOULD or MAY level, such as
`usp_services_feed` ([Section 3.13](#313-catalog-conformance-requirements)).
A deployment that does not implement one omits it from `tools/list`.

**Unknown tools.** MCP treats a `tools/call` for an unknown tool as a JSON-RPC
protocol error. When `tools/call` names a USP tool the deployment does not
implement, the business **SHOULD** return code `-32602` (Invalid params), the
code MCP uses for an unknown tool, with a `message` naming the tool. Whatever
code it uses, it **MUST NOT** return `-32603` or another code a client would
treat as a transient failure, because the condition does not change on retry.
This is the MCP counterpart of the REST `501 Not Implemented`
([Section 9.1](#91-rest-binding)). Because the condition carries no USP meaning
beyond the JSON-RPC code, the `error` object carries no `data.code`, and that
absence is how clients tell it apart from the USP protocol errors that share
`-32602` ([Section 9.4.3](#943-protocol-errors)).

#### 9.2.2 Request/Response Format

MCP clients invoke USP operations via the standard MCP `tools/call` method, with `params.name` set to the method name from [Section 9.2.1](#921-method-mapping) and `params.arguments` containing the operation parameters. The method names in [Section 9.2.1](#921-method-mapping) are the tool names passed in `params.name`, not raw JSON-RPC methods.

The `_meta.usp.profile` field inside `arguments` carries the platform's profile URI, equivalent to the `USP-Agent` header in the REST binding. It is the identity-binding input for [Section 10.1.6](#1016-platform-authentication-for-privileged-operations): every `privileged_platform` and `privileged_scoped` MCP method **MUST** include it, and any presented credential **MUST** be bound to that same profile URI. Business-only methods **MUST NOT** require it. "Bound to" means what [Section 10.1.6](#1016-platform-authentication-for-privileged-operations) defines it to mean - the business records the pairing of principal to profile URI on first contact and **MUST** reject a later request where *that principal* presents a different profile URI. The URI is self-asserted and, for a shared platform profile, identical across every instance of that platform, so a business **MUST NOT** treat it as an authentication factor in itself, and **MUST NOT** reject other principals that present the same URI. This field is deliberately retained inside the `usp_p` digest for the same reason, so the profile a caller asserts is covered by the proof rather than free to be rewritten in transit.

Privileged vs public access is transport-agnostic and **MUST** match the REST binding:

- **Public methods** (`x-usp-access: public` in [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json)): catalog, availability query, and registry search/get. Authentication is optional.
- **Privileged platform-level methods** (`x-usp-access: privileged_platform`): create booking/hold/waitlist, the full feed-subscription lifecycle (subscribe, get, pause, resume, unsubscribe), registry register, waitlist list, and registry update/delete. Authentication **MUST** use a mechanism from the business's `AuthorizationPolicy` ([`schemas/profile.json`](schemas/profile.json) `$defs/AuthorizationPolicy`), the same mechanism set documented for REST in [`openapi/usp-rest.json`](openapi/usp-rest.json) `components.securitySchemes` and for MCP in [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json) `components.x-usp-securitySchemes`.
- **Privileged scoped methods** (`x-usp-access: privileged_scoped`): get/update/cancel/reschedule on an existing booking, hold, or waitlist entry. Same as platform-level, and **SHOULD** prefer a retained `booking_scoped_credential` when the business accepts it. Registry registrations are deliberately **not** in this set: a registry entry has exactly one owner, so it is authorized at platform tier against the registering platform's bound `jkt` rather than needing a second credential type.
- **Business-only methods** (`x-usp-access: business_only`): `usp_bookings_confirm`. Manual-mode merchant approval of an existing booking ([Section 5.3.4](#534-confirm-booking---post-bookingsbooking_idconfirm)). Not a platform continuation method: it **MUST NOT** be authorized by a `booking_scoped_credential` or by a platform principal under `AuthorizationPolicy`.

When MCP runs over HTTP, platforms **SHOULD** present `oauth2_bearer` / `api_key` on the HTTP `Authorization` header, `http_message_signature` via RFC 9421 headers, and `mtls` via the TLS client certificate. When the credential must ride inside the tool call (stdio, or a booking-scoped credential), platforms **MUST** use `_meta.usp.authorization` ([`McpAuthorization`](openrpc/usp-mcp.json)).

**Proof-of-possession carriage (`platform_key_pop`).** The proof rides in
`_meta.usp.authorization.proof` on **both** MCP transports - stdio *and*
HTTP-SSE. MCP-over-HTTP deliberately does **not** get a REST-style `DPoP`
header: keeping one carriage means one client code path, and it means a business
behind an SSE gateway does not need to know its own externally visible URL in
order to verify a proof.

Two invariants follow, and a business **MUST** enforce both:

- `mechanism: "platform_key_pop"` **MUST** be accompanied by `proof`.
- A `credential` whose issued form carried `cnf` **MUST** be accompanied by
  `proof`, whatever `mechanism` the caller declares
  ([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)).

**Claims.** The MCP proof is a compact JWS with header
`{ "typ": "usp-pop+jwt", "alg": "EdDSA", "jwk": <public JWK> }` and these claims:

| Claim | Requirement | Meaning |
|---|---|---|
| `usp_m` | **MUST** | The invoked method name, replacing [RFC 9449]'s `htm`. |
| `aud`   | **MUST** | A business profile URI the callee publishes, replacing `htu`. |
| `usp_p` | **MUST** | `base64url(SHA-256(JCS(canonical params)))` - see below. |
| `iat`   | **MUST** | Issued-at, for the freshness window. |
| `jti`   | **MUST** | Unique proof identifier, for the replay cache. |
| `ath`   | Conditional | `base64url(SHA-256(credential value))`. Present at presentation, **absent** at issuance. |
| `nonce` | Conditional | Present only after the business has challenged for one. |

`typ` is deliberately **not** `dpop+jwt`. The REST binding uses genuine
[RFC 9449] proofs; giving the MCP proof a different `typ` means neither can be
replayed as the other, and a verifier rejects the mismatch before it evaluates
any claim.

**`aud` is mandatory, not optional.** With no `htu` to bind the target, and with
neither `ath` nor a credential present at issuance, a proof captured by one
business would otherwise be replayable verbatim at a *different* business. A
business **MUST** reject a proof whose `aud` is not one of the profile URIs it
publishes, **MUST** accept each URI it is reachable at, and **SHOULD** publish a
canonical one. `aud` is always available to the caller, because a conformant
business is discovered *through* its profile URI in the first place.

**Canonical params.** The `usp_p` digest is computed over `params` with
`_meta.usp.authorization` removed - and *only* that member removed. If
`_meta.usp` is left empty it is retained as `{}`. Everything else is included
verbatim, which keeps `_meta.usp.profile` and `_meta.usp.idempotency_key` inside
the digest: the first gives the identity binding above something to bind
against, and the second means create-replay is covered for free.

The result is serialized with **JCS ([RFC 8785])** rather than digested
byte-exactly, because an MCP client does **not** control its own wire bytes -
the SDK serializes `params`, and gateways re-serialize freely. JCS is a
canonical *form*, so re-serialization is harmless. This is strictly better than
the REST binding, where the specification must instead forbid intermediaries
from re-serializing. Platforms **SHOULD** avoid non-integer JSON numbers in
canonicalized params, so that JCS's ECMAScript number-serialization edge case
never arises.

Because `usp_p` covers every argument, the MCP profile is **stronger on argument
integrity than REST**: `buyer`, `delivery_address` and the rest are all covered,
so an intermediary cannot alter the call. REST covers nothing equivalent unless
[RFC 9421] signing with `Content-Digest` is also in use.

For state-modifying operations (booking creation, cancellation, rescheduling, hold creation, confirm-payment, and other methods that declare `idempotency_key` on `_meta.usp`), the platform **SHOULD** include `_meta.usp.idempotency_key` (UUID v4), equivalent to the REST `Idempotency-Key` header (see [Section 9.1.1](#911-idempotency)).

> **Observability join:** Participating MCP clients and servers carry the optional join id in `_meta.usp.correlation_id` on both stdio and HTTP-SSE transports per [Section 9.7](#97-observability-join-non-normative-recommendation). When MCP runs over HTTP, participants **MAY** also send `USP-Correlation-Id`; when both are present they **SHOULD** be the same value.

> **Schema reference:** The MCP binding schema is defined in [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json). Shared authorization policy and mechanism enums live in [`schemas/profile.json`](schemas/profile.json) (`$defs/AuthorizationPolicy`, `$defs/AuthorizationMechanism`) and **MUST NOT** be re-defined inline in either binding.

**Complete JSON-RPC request example:**

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "usp_availability_query",
    "arguments": {
      "service_id": "svc_haircut_001",
      "start_date": "2026-03-15",
      "end_date": "2026-03-16",
      "_meta": {
        "usp": {
          "profile": "https://agent.example/profiles/scheduling-agent.json"
        }
      }
    }
  },
  "id": 1
}
```

**State-modifying request example (with idempotency key):**

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "usp_bookings_create",
    "arguments": {
      "service_id": "svc_haircut_001",
      "slot_id": "slot_20260315_0900",
      "buyer": {
        "first_name": "Alice",
        "email": "alice@example.com"
      },
      "_meta": {
        "usp": {
          "profile": "https://agent.example/profiles/scheduling-agent.json",
          "idempotency_key": "550e8400-e29b-41d4-a716-446655440000"
        }
      }
    }
  },
  "id": 2
}
```

**Complete JSON-RPC response example:**

Responses use the `structuredContent` / `content` dual-envelope pattern. The `structuredContent` object carries typed USP response data (including the `usp` metadata and optional `messages[]` array). The `content` array provides a human-readable text summary for MCP clients that render text.

```json
{
  "jsonrpc": "2.0",
  "result": {
    "structuredContent": {
      "usp": {
        "version": "2026-08-20",
        "capabilities": {
          "dev.usp-protocol.services.availability": [
            {
              "version": "2026-08-20"
            }
          ]
        }
      },
      "service_id": "svc_haircut_001",
      "slots": [
        {
          "id": "slot_20260315_0900",
          "service_id": "svc_haircut_001",
          "start": "2026-03-15T09:00:00-04:00",
          "end": "2026-03-15T10:00:00-04:00",
          "duration": "PT60M",
          "state": "available"
        }
      ],
      "messages": []
    },
    "content": [
      {
        "type": "text",
        "text": "Found 1 available slot for svc_haircut_001 on 2026-03-15: 09:00–10:00 ET."
      }
    ]
  },
  "id": 1
}
```

**Business outcome error example:**

Business outcome errors (e.g., slot unavailable, hold expired) are returned inside the JSON-RPC `result` object within the `structuredContent` envelope, with a `messages[]` array — **not** as a JSON-RPC `error`. This mirrors the REST binding, where business outcome errors return HTTP 200 with `messages[]`. See [Section 9.4](#94-error-code-mapping) for the full error taxonomy.

```json
{
  "jsonrpc": "2.0",
  "result": {
    "structuredContent": {
      "usp": {
        "version": "2026-08-20"
      },
      "messages": [
        {
          "type": "error",
          "code": "slot_unavailable",
          "content": "The requested slot is no longer available.",
          "severity": "recoverable"
        }
      ]
    },
    "content": [
      {
        "type": "text",
        "text": "Error: The requested slot is no longer available."
      }
    ]
  },
  "id": 2
}
```

**Protocol error example:**

Protocol errors (e.g., malformed requests, authentication failures) use the JSON-RPC `error` object. Only protocol-level failures use this mechanism. See the protocol errors table in [Section 9.4](#94-error-code-mapping) for the complete list and JSON-RPC error codes.

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32600,
    "message": "invalid_request",
    "data": {
      "content": "Missing required field: service_id"
    }
  },
  "id": 3
}
```

#### 9.2.3 Webhook Notifications

Booking, catalog, and (when the waitlist extension is supported) waitlist lifecycle events are delivered as webhook notifications. This section specifies delivery semantics for all USP transports.

**Payload schemas:** [`schemas/webhook_event.json`](schemas/webhook_event.json) defines `BookingEvent`, `CatalogEvent`, and `WaitlistEvent`. The REST binding documents outbound webhook POST bodies under `webhooks` in [`openapi/usp-rest.json`](openapi/usp-rest.json). The MCP binding exposes the same shapes as `BookingWebhookEvent`, `CatalogWebhookEvent`, and `WaitlistWebhookEvent` in [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json) `components.schemas` for validators and tooling (notifications use method `usp_webhook` per the examples below).

**Delivery semantics:** USP webhooks use **at-least-once** delivery. Platforms **MUST** handle duplicate events idempotently (e.g., by tracking `event_id`).

**Retry behavior:** Businesses **SHOULD** retry failed deliveries (non-2xx response or timeout) with exponential backoff: initial delay 30 seconds, maximum 3 retries, maximum total delay 15 minutes. After all retries are exhausted, the business **SHOULD** log the failure and **MAY** surface it via a monitoring API.

**Acknowledgment:** Platforms **MUST** respond with an HTTP 2xx status code within 10 seconds to acknowledge receipt. Non-2xx responses or timeouts trigger retry.

**URL registration:** Webhook callback URLs are registered via the platform profile's `webhook_url` field ([Section 8.2.3](#823-platform-profile)) or per-subscription via `POST /services/feed/subscriptions` ([Section 3.12](#312-operations)).

**Signature verification:** When webhook payloads are emitted, they **MUST** be signed per [Section 10.1.1](#1011-webhook-security). Platforms **MUST** verify signatures before processing events. Implementations that neither emit webhooks nor advertise outbound webhook delivery have no payloads to sign.

**Event ordering:** Events for the same booking are delivered in causal order. Events across different bookings have no ordering guarantee.

**MCP transport:** In the MCP binding, webhooks are delivered as JSON-RPC **notifications** (messages without an `id` field):

```json
{
  "jsonrpc": "2.0",
  "method": "usp_webhook",
  "params": {
    "event": "booking.confirmed",
    "event_id": "evt_789abc",
    "booking_id": "bkg_456def",
    "order_id": "ord_ucp_001",
    "timestamp": "2026-03-14T22:06:00Z",
    "data": { "...": "full booking object per schemas/webhook_event.json" }
  }
}
```

**REST transport:** Webhook notifications are delivered as HTTP POST requests to the registered `webhook_url`:

```http
POST /webhooks/usp HTTP/1.1
Host: platform.example.com
Content-Type: application/json
Content-Digest: sha-256=:X48E9qOokqqrvdts8nOJRJN3OWDUoyWxBf7kbu9DBPE=:
Signature-Input: sig1=("@method" "@authority" "@path" "content-digest" "content-type");keyid="biz-webhook-2026";created=1711036800
Signature: sig1=:MEUCIQDTxNq8h7LGHpvVZQp1iHkFp9...:

{
  "event": "booking.confirmed",
  "event_id": "evt_789abc",
  "booking_id": "bkg_456def",
  "order_id": "ord_ucp_001",
  "timestamp": "2026-03-14T22:06:00Z",
  "data": { "..." : "full booking object" }
}
```

#### 9.2.4 MCP Binding Conformance

A conforming MCP binding implementation **MUST:**

1. Use the `tools/call` envelope with `params.name` set to the method name and `params.arguments` containing operation parameters.
2. Wrap results in the `structuredContent` / `content` dual-envelope pattern.
3. Return business outcome errors in `result.structuredContent.messages[]`, not as JSON-RPC `error`.
4. Use JSON-RPC `error` only for protocol errors ([Section 9.4](#94-error-code-mapping)).
5. Answer `tools/call` for a USP tool the deployment does not implement with a JSON-RPC `error` that carries no `data.code` and is not `-32603` or another code a client would treat as transient ([Section 9.2.1](#921-method-mapping)).
6. Include `_meta.usp.profile` on every privileged method (`x-usp-access` of `privileged_platform` or `privileged_scoped`) and bind any presented credential to that profile per [Section 10.1.6](#1016-platform-authentication-for-privileged-operations).
7. Authenticate privileged methods with at least one mechanism declared in the business's `AuthorizationPolicy` (the same mechanism set as the REST binding); reject unauthenticated privileged calls when the business requires authentication.
8. When the implementation emits webhook notifications or advertises outbound webhook delivery, deliver them as JSON-RPC notifications (no `id` field). Implementations that do neither satisfy this item without delivering webhook notifications.
9. Reject a presented `booking_scoped_credential` whose issued form carried `cnf` unless it is accompanied by a valid `platform_key_pop` proof binding to that `cnf.jkt`. Such a credential presented without a proof **MUST** be treated as absent, not as a bearer token, whatever `mechanism` the caller declares ([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)).
10. Emit every USP-defined JSON member name in `params.arguments`, `structuredContent`, `_meta.usp`, and webhook notification params exactly as the schemas define it (snake_case), never a camelCase or otherwise restyled form. Members defined by MCP or JSON-RPC keep their own names ([Member Names](#member-names)).

A conforming MCP binding implementation **SHOULD:**

1. Include `_meta.usp.idempotency_key` on state-modifying operations.
2. Provide a human-readable text summary in `result.content[]`.
3. Prefer HTTP-layer credentials (Authorization / Signature / mTLS) when MCP runs over HTTP, and use `_meta.usp.authorization` for stdio sessions and for `booking_scoped_credential`.
4. Prefer a retained `booking_scoped_credential` on privileged_scoped get/cancel/reschedule/PII-bearing calls when the business accepts that mechanism. `usp_bookings_confirm` is `business_only` and **MUST NOT** be authorized that way.
5. Compute the `usp_p` digest of a `platform_key_pop` proof over JCS-canonicalized params as specified in [Section 9.2.2](#922-requestresponse-format), and avoid non-integer JSON numbers in canonicalized params so that JCS number serialization is never ambiguous.
6. Use JSON-RPC `-32602`, the MCP unknown-tool code, for a `tools/call` naming a USP tool the deployment does not implement ([Section 9.2.1](#921-method-mapping)).

> **Schema reference:** [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json)

### 9.3 A2A Binding

> **Status: informative, partial.** Unlike REST ([Section 9.1](#91-rest-binding))
> and MCP ([Section 9.2](#92-mcp-binding)), this binding is **not** at parity
> with the USP operation set and **MUST NOT** be treated as a peer of them. It
> maps 12 of the 31 USP operations. This section is published so that agents
> already speaking A2A have a consistent naming and payload convention, not as a
> complete transport a business can implement alone.
>
> A business **MUST NOT** advertise A2A as its only transport. A business that
> lists `a2a` in `transports` **MUST** also offer REST or MCP so that every
> advertised capability remains reachable. Platforms **MUST NOT** assume an
> operation is unavailable merely because it has no A2A task type.

The A2A (Agent-to-Agent) binding enables USP interactions between autonomous
agents using the [A2A protocol](https://a2a-protocol.org/latest/).

- **Schema format:** Agent Card Specification
- **Transport:** A2A protocol (HTTP-based agent messaging)

The mapped subset covers the discover-to-book happy path. Steps outside it fall
back to REST or MCP.

#### 9.3.1 Task-Type Mapping

| USP Operation      | A2A Task Type                  | Description                           |
|--------------------|--------------------------------|---------------------------------------|
| List Services      | `usp/services/list`            | Discovery task                        |
| Get Service        | `usp/services/get`             | Get single service                    |
| Service Feed       | `usp/services/feed`            | Feed sync task                        |
| Query Availability | `usp/availability/query`       | Availability task                     |
| Hold Slot          | `usp/availability/hold`        | Hold task (requires `holds: true`)    |
| Release Slot       | `usp/availability/release`     | Release task (requires `holds: true`) |
| Create Booking     | `usp/bookings/create`          | Booking task                          |
| Get Booking        | `usp/bookings/get`             | Booking status                        |
| Cancel Booking     | `usp/bookings/cancel`          | Cancellation task                     |
| Reschedule Booking | `usp/bookings/reschedule`      | Reschedule task                       |
| Confirm Payment    | `usp/bookings/confirm-payment` | Payment confirmation                  |
| Join Waitlist      | `usp/waitlist/join`            | Waitlist task                         |

**Operations with no A2A task type.** The following are reachable over REST and
MCP only. This list is normative in the sense that implementers **MUST NOT**
invent task types for them: a future revision assigns names, and privately
chosen ones would collide.

| Area | Unmapped operations |
|------|---------------------|
| Catalog | Lookup Services |
| Catalog feed | Create, Get, Pause, Resume and Cancel Feed Subscription |
| Bookings | Update Booking, Confirm Booking |
| Waitlist | List Entries, Get Entry, Leave, Accept Offer, Decline Offer |
| Registry | Register, Search Businesses, Search Services, Get, Update, Delete Registration |

The practical consequence is that an A2A-only agent cannot confirm a
manual-mode booking, because Confirm Booking is business-only and has no A2A
task type, cannot act on a waitlist offer
it was notified about (no Accept or Decline), and cannot participate in
registry-based discovery at all.

#### 9.3.2 End-to-End Example: Booking Flow via A2A

The following shows a complete booking flow through A2A task chaining between a
scheduling agent and a business agent:

1. **Platform agent → Business agent:** Task `usp/services/list` with filters.
   Business agent returns the service catalog.
2. **Platform agent → Business agent:** Task `usp/availability/query` with the
   selected service and date range. Business agent returns available slots.
3. *(If business supports holds)* **Platform agent → Business agent:** Task
   `usp/availability/hold` with the selected slot. Business agent returns the
   hold.
4. **Platform agent → Business agent:** Task `usp/bookings/create` with service,
   slot, buyer, optional recipient, and `hold_id` (if step 3 was performed).
   Business agent returns the booking.
5. *(If payment required)* Platform agent processes payment through the
   configured checkout system.
6. **Platform agent → Business agent:** Task `usp/bookings/confirm-payment` with
   the payment result.

Each task in the chain carries the A2A conversation context, enabling the
business agent to maintain state across the multi-step flow.

#### 9.3.3 Agent Card

A USP-enabled business agent **MUST** publish an [Agent Card](https://a2a-protocol.org/latest/#agent-card) advertising its USP capabilities. The Agent Card **SHOULD** include the supported USP task types from [Section 9.3.1](#931-task-type-mapping) and authentication requirements.

**Minimal Agent Card example:**

```json
{
  "name": "Glamour Salon Scheduling Agent",
  "description": "Handles appointment booking for Glamour Salon via USP.",
  "url": "https://salon.example.com/a2a",
  "capabilities": {
    "tasks": [
      "usp/services/list",
      "usp/availability/query",
      "usp/bookings/create",
      "usp/bookings/cancel",
      "usp/bookings/reschedule"
    ]
  },
  "authentication": {
    "schemes": ["bearer"]
  },
  "usp_profile": "https://salon.example.com/.well-known/usp"
}
```

The `usp_profile` field is a USP extension that points to the business's `/.well-known/usp` profile ([Section 8.2](#82-business-profile-well-knownusp)), enabling platform agents to perform capability negotiation.

#### 9.3.4 DataPart Conventions

USP data maps to A2A [DataPart](https://a2a-protocol.org/latest/#data-parts) objects as follows:

- Each USP response (service list, availability slots, booking, etc.) is carried as a DataPart with `mimeType: "application/json"` and `data` containing the USP response object.
- The USP metadata (`usp` envelope with `version` and `capabilities`) is carried in the DataPart's `metadata` field.
- Business outcome errors are carried in `data.messages[]`, consistent with the REST and MCP bindings.

**Example DataPart for an availability response:**

```json
{
  "mimeType": "application/json",
  "metadata": {
    "usp": {
      "version": "2026-08-20"
    }
  },
  "data": {
    "service_id": "svc_haircut_001",
    "slots": [
      {
        "id": "slot_20260315_0900",
        "start": "2026-03-15T09:00:00-04:00",
        "end": "2026-03-15T10:00:00-04:00",
        "state": "available"
      }
    ],
    "messages": []
  }
}
```

#### 9.3.5 Session Management

A2A tasks within the same booking flow **SHOULD** share a session context (`sessionId`). The session enables the business agent to maintain state (e.g., held slots, partial booking data) across multi-step task chains.

- The platform agent **SHOULD** include a `sessionId` on all tasks after the first in a booking flow.
- The business agent **MUST** return a `sessionId` in the response to the first task if it requires session continuity.
- Session timeout **SHOULD** be at least 30 minutes for multi-step flows.
- When a session expires, any associated holds are released and partial booking state is discarded.

#### 9.3.6 A2A Binding Conformance

A conforming A2A binding implementation **MUST:**

1. Publish an Agent Card advertising supported USP task types ([Section 9.3.3](#933-agent-card)).
2. Use task types from [Section 9.3.1](#931-task-type-mapping), and **MUST NOT** define task types for the unmapped operations listed there.
3. Carry USP data as DataParts with `mimeType: "application/json"` ([Section 9.3.4](#934-datapart-conventions)).
4. Return business outcome errors in `data.messages[]`, consistent with REST and MCP bindings.
5. Also offer REST or MCP, because this binding does not cover the full operation set. A2A **MUST NOT** be a business's only advertised transport.

A conforming A2A binding implementation **SHOULD:**

1. Maintain session context (`sessionId`) across multi-step booking flows ([Section 9.3.5](#935-session-management)).
2. Include the `usp_profile` field in the Agent Card pointing to `/.well-known/usp`.

> **Observability join:** Participating A2A agents carry the optional join id via the `USP-Correlation-Id` HTTP header per [Section 9.7](#97-observability-join-non-normative-recommendation).

### 9.4 Error Code Mapping

USP defines the following error codes, which are transport-independent.

Each message in the `messages[]` array carries the following fields:

| Field          | Type   | Required | Description                                                                                                             |
|----------------|--------|----------|-------------------------------------------------------------------------------------------------------------------------|
| `type`         | string | **Yes**  | Message type discriminator: `error`, `warning`, or `info`.                                                              |
| `code`         | string | No       | Machine-readable code identifying the message (e.g., `slot_unavailable`). Standard codes listed below; freeform codes permitted. |
| `content`      | string | **Yes**  | Human-readable message text.                                                                                            |
| `content_type` | string | No       | Content format: `plain` (default) or `markdown`.                                                                         |
| `severity`     | string | No       | `recoverable`, `requires_buyer_input`, `requires_buyer_review`, or `unrecoverable`. See severity descriptions below.    |
| `path`         | string | No       | RFC 9535 JSONPath to the field this message relates to (e.g., `$.services[0].pricing`).                                  |

**Severity levels:**

| Severity               | Description                                                                                                   |
|------------------------|---------------------------------------------------------------------------------------------------------------|
| `recoverable`          | Platform can resolve by modifying inputs and retrying.                                                        |
| `requires_buyer_input` | Buyer must provide information before proceeding.                                                             |
| `requires_buyer_review`| Buyer must authorize before proceeding due to policy or regulatory rules.                                     |
| `unrecoverable`        | No valid resource exists to act on; retry with new resource or inputs.                                        |

#### 9.4.1 Choosing the Error Family

Every USP condition belongs to **exactly one** of three families. The families
are disjoint: a code **MUST NOT** be emitted as a business outcome by one
operation and as a Problem Details response by another.

| Family | Carried as | Registered in |
|--------|------------|---------------|
| **Business outcome** | HTTP `200 OK` with a `messages[]` entry (REST) or `result.structuredContent.messages[]` (MCP) | [Section 9.4.2](#942-business-outcome-codes) |
| **Protocol error** | An HTTP `4xx`/`5xx` [RFC 9457] Problem Details response (REST) or a JSON-RPC `error` object (MCP) | [Section 9.4.3](#943-protocol-errors) |
| **ESP frame error** | An `esp.error` postMessage frame, which is neither HTTP nor JSON-RPC | [Section 9.5.5](#955-error-handling-and-timeouts) |

The test for which family applies:

- The request was **understood and processed**, and the business is reporting a
  scheduling or policy result the buyer can act on. That is a **business
  outcome**. The response body is the normal success shape for the operation.
- The request **could not be processed** because it was malformed,
  unauthenticated, addressed to a resource that does not exist, or defeated by
  infrastructure. That is a **protocol error**. There is no operation result to
  return.

**Missing-resource scoping (the `200` versus `404` rule).** A missing identifier
is a protocol error when the identifier appears in the **request path**, because
the request addresses a resource that does not exist and no operation result can
be produced. It is a business outcome when the identifier appears in a **request
body field** and the operation can still return a well-formed result for the
remaining inputs.

| Operation shape | Example | Missing identifier yields |
|-----------------|---------|---------------------------|
| Path-addressed | `GET /services/{service_id}`, `GET /bookings/{booking_id}`, `POST /bookings/{booking_id}/cancel`, `GET /waitlist/{entry_id}` | `404` Problem Details |
| Body-identified, partial success | `POST /services/lookup` with 50 IDs of which 3 are unknown | `200 OK`; unknown IDs reported in `messages[]` |

Businesses **MUST NOT** return `200 OK` with a `messages[]` entry in place of a
`404` on a path-addressed operation. Doing so makes a missing booking
indistinguishable from a successful read at the transport layer, which is the
failure mode this rule exists to prevent.

#### 9.4.2 Business Outcome Codes

Business outcome codes are returned in the `messages[]` array of the response
object (REST) or the `result.structuredContent.messages[]` array (MCP), which is
the dual-envelope path defined in [Section 9.2.2](#922-requestresponse-format).
They do not use JSON-RPC error codes and they have **no** Problem Details `type`
URI, because the request was processed successfully and the business is
communicating an application-level outcome.

Every row below is carried with HTTP `200 OK`.

| USP Error Code             | Description                                                                                                                                                                     | Severity                |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------|
| `slot_unavailable`         | The requested slot is no longer available.                                                                                                                                      | `recoverable`           |
| `hold_expired`             | The referenced hold expired before it could be converted ([Section 4.2](#42-hold), [Section 5.3.1](#531-create-booking---post-bookings)).                                        | `recoverable`           |
| `booking_window_violated`  | Booking is outside the allowed advance window.                                                                                                                                  | `requires_buyer_input`  |
| `capacity_exceeded`        | Not enough capacity for the requested party size.                                                                                                                               | `recoverable`           |
| `reschedule_limit_reached` | Maximum number of reschedules exceeded.                                                                                                                                         | `requires_buyer_review` |
| `cancellation_not_allowed` | Cancellation is not permitted at this time.                                                                                                                                     | `requires_buyer_review` |
| `invalid_transition`       | The operation is not legal from the booking's current status ([Section 5.1](#51-booking-status-lifecycle)).                                                                      | `unrecoverable`         |
| `payment_required`         | Payment must be completed before confirmation. This code appears on the payment action's `message` field, not as a response-level error.                                        | `requires_buyer_input`  |
| `payment_expired`          | The payment context has expired; booking was canceled.                                                                                                                          | `recoverable`           |
| `payment_amount_mismatch`  | The `confirm-payment` amount does not match `amount_due`.                                                                                                                       | `requires_buyer_input`  |
| `actions_pending`          | Non-payment actions must be completed before payment can proceed. Returned when `confirm-payment` or `complete_checkout` is called while non-payment actions are still pending. | `requires_buyer_input`  |
| `price_mismatch`           | Line item price does not match the service's current catalog price (e.g., at UCP `create_checkout` / `update_checkout`).                                                          | `recoverable`           |
| `service_unresolved`       | A service ID in the `POST /services/lookup` request body could not be resolved; `path` points to that ID ([Section 3.12.4](#3124-lookup-services---post-serviceslookup)). Carried with `type: "warning"` alongside the services that did resolve. | `unrecoverable`         |
| `capabilities_incompatible` | The capability intersection between the business and platform profiles is empty, with no shared capabilities. The request was valid, so this is an outcome rather than a protocol error. The platform **SHOULD** surface it to the operator as a configuration incompatibility. | `unrecoverable`         |

Extension capabilities register their own business outcome codes in their own
sections; they are not repeated here. The waitlist extension's codes are in
[Section 11.1.6](#1116-error-codes), and the booking questions extension's codes
are in [Section 11.4.9](#1149-error-codes).

`path` on every message is an RFC 9535 JSONPath expression in bracket form,
relative to the root of the containing request or response object (for example
`$.booking_question_submissions[?@.set_id=='intake'].answers['allergies']`).

#### 9.4.3 Protocol Errors

Protocol errors prevented the request from being processed. In the REST binding
they use an HTTP status with an [RFC 9457] Problem Details body whose `type` is
the canonical URI below. In the MCP binding they use the JSON-RPC `error`
object.

**Problem `type` URIs.** Every REST `type` value for a code in the table below
is `https://usp-protocol.dev/errors/{slug}`, where `{slug}` is the kebab-case
form of the USP error code. Clients **MUST** branch on the exact URI rather than
on the human-readable `title`.

**`about:blank` for HTTP-only conditions.** USP does not mint a code for a
condition that HTTP already names and that carries no USP-specific meaning
beyond its status. Such a response uses the [RFC 9457] Section 4.2.1 default:
`type` is `about:blank` and `title` is the HTTP reason phrase for the status
(for example `"Method Not Allowed"`). This applies to `405 Method Not Allowed`
and `501 Not Implemented` ([Section 9.1](#91-rest-binding)). When `type` is
`about:blank`, clients **MUST** branch on `status`. A business **MUST NOT** use
`about:blank` for a condition that has a row in the table below.

**JSON-RPC codes and `data.code`.** The JSON-RPC number is a **coarse bucket**;
`data.code` is the authoritative discriminator and **MUST** be present on every
JSON-RPC `error` object that reports a code from the table below, carrying
exactly the USP error code from the first column. The one JSON-RPC `error`
without `data.code` is the unknown-tool response of
[Section 9.2.1](#921-method-mapping), the MCP counterpart of `about:blank`. Several codes deliberately share a number: `-32001` through `-32009` are
fully allocated, so codes added after that allocation are distinguished by
`data.code` alone. Clients **MUST** branch on `data.code`, not on the number.

| USP Error Code           | Description                                                                                                                | REST Status                 | Problem `type` slug      | JSON-RPC | `data.code`              |
|--------------------------|------------------------------------------------------------------------------------------------------------------------------|-----------------------------|--------------------------|----------|--------------------------|
| `invalid_request`        | Malformed JSON, or missing required fields.                                                                                 | `400 Bad Request`           | `invalid-request`        | `-32600` | `invalid_request`        |
| `validation_error`       | One or more request fields failed validation or violated a documented constraint.                                           | `422 Unprocessable Entity`  | `validation-error`       | `-32602` | `validation_error`       |
| `invalid_profile_url`    | Profile URL is malformed, uses a non-HTTPS scheme, or is unresolvable.                                                      | `400 Bad Request`           | `invalid-profile-url`    | `-32602` | `invalid_profile_url`    |
| `profile_unreachable`    | Profile fetch failed (timeout, DNS failure, non-2xx response).                                                              | `424 Failed Dependency`, or `401 Unauthorized` on a privileged request (see note) | `profile-unreachable`    | `-32003` | `profile_unreachable`    |
| `profile_malformed`      | Profile document is not valid JSON or fails schema validation against [`schemas/profile.json`](schemas/profile.json).       | `422 Unprocessable Entity`  | `profile-malformed`      | `-32004` | `profile_malformed`      |
| `profile_not_trusted`    | The platform profile URL is not in the business's pre-approved allowlist (when the business enforces an allowlist).         | `403 Forbidden`             | `profile-not-trusted`    | `-32005` | `profile_not_trusted`    |
| `booking_not_found`      | The booking identified in the request path does not exist or is not visible to the caller ([Section 9.4.1](#941-choosing-the-error-family)). | `404 Not Found`             | `booking-not-found`      | `-32602` | `booking_not_found`      |
| `service_not_found`      | The service identified in the request path does not exist or is not visible to the caller ([Section 3.12.3](#3123-get-service---get-servicesservice_id), [Section 9.4.1](#941-choosing-the-error-family)). | `404 Not Found`             | `service-not-found`      | `-32602` | `service_not_found`      |
| `entry_not_found`        | The waitlist entry identified in the request path does not exist. Requires the `dev.usp-protocol.services.waitlist` capability ([Section 11.1.6](#1116-error-codes)). | `404 Not Found`             | `entry-not-found`        | `-32602` | `entry_not_found`        |
| `authentication_required`| Authentication credentials are missing or invalid.                                                                          | `401 Unauthorized`          | `authentication-required`| `-32006` | `authentication_required`|
| `signature_missing`      | Required `Signature` and `Signature-Input` headers are absent ([Section 10.1.1](#1011-webhook-security)).                    | `401 Unauthorized`          | `signature-missing`      | `-32006` | `signature_missing`      |
| `signature_invalid`      | Signature verification failed.                                                                                              | `401 Unauthorized`          | `signature-invalid`      | `-32006` | `signature_invalid`      |
| `signature_expired`      | The `created` signature parameter is outside the verifier's freshness window.                                               | `401 Unauthorized`          | `signature-expired`      | `-32006` | `signature_expired`      |
| `key_not_found`          | The `keyid` in `Signature-Input` matches no key in the signer's profile.                                                    | `401 Unauthorized`          | `key-not-found`          | `-32006` | `key_not_found`          |
| `digest_mismatch`        | `Content-Digest` does not match the computed digest of the body.                                                            | `400 Bad Request`           | `digest-mismatch`        | `-32600` | `digest_mismatch`        |
| `algorithm_unsupported`  | The signature algorithm of the resolved key is not supported by the verifier.                                               | `400 Bad Request`           | `algorithm-unsupported`  | `-32600` | `algorithm_unsupported`  |
| `pop_proof_required`     | A sender-constrained credential was presented without a proof of possession ([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)). | `401 Unauthorized` | `pop-proof-required` | `-32001` | `pop_proof_required`     |
| `pop_proof_missing`      | A required `platform_key_pop` proof is absent.                                                                              | `401 Unauthorized`          | `pop-proof-missing`      | `-32001` | `pop_proof_missing`      |
| `pop_proof_invalid`      | The proof failed to parse or verify.                                                                                        | `401 Unauthorized`          | `pop-proof-invalid`      | `-32001` | `pop_proof_invalid`      |
| `pop_key_mismatch`       | The proof `jwk` thumbprint does not equal the credential's `cnf.jkt`.                                                       | `401 Unauthorized`          | `pop-key-mismatch`       | `-32001` | `pop_key_mismatch`       |
| `pop_proof_replayed`     | The proof's `jti` was already seen inside the freshness window.                                                             | `401 Unauthorized`          | `pop-proof-replayed`     | `-32001` | `pop_proof_replayed`     |
| `proof_nonce_required`   | The business requires a nonce; the response carries `data.nonce`.                                                           | `401 Unauthorized`          | `proof-nonce-required`   | `-32001` | `proof_nonce_required`   |
| `revision_mismatch`      | Conditional-write precondition failed: the `If-Match` / `_meta.usp.if_match` revision is stale ([Section 5.6](#56-conditional-writes-and-concurrency)). | `412 Precondition Failed`   | `revision-mismatch`      | `-32002` | `revision_mismatch`      |
| `idempotency_conflict`   | An idempotency key or a converted `hold_id` was reused with different parameters; for a `hold_id` the response carries `booking_id` ([Section 9.1.1](#911-idempotency), [Section 5.3.1](#531-create-booking---post-bookings)). | `409 Conflict`              | `idempotency-conflict`   | `-32602` | `idempotency_conflict`   |
| `payment_unverifiable`   | A `confirm-payment` cannot be verified because the business has no price to check it against, for example the booking's service no longer exists or a payable service states no price. The booking is not confirmed ([Section 5.3.7](#537-confirm-payment---post-bookingsbooking_idconfirm-payment)). | `409 Conflict`              | `payment-unverifiable`   | `-32002` | `payment_unverifiable`   |
| `confirmation_failed`    | A `confirm-payment` was accepted, but the booking did not reach its post-payment status. The booking is not confirmed and the payment needs reversal ([Section 5.3.7](#537-confirm-payment---post-bookingsbooking_idconfirm-payment)). | `409 Conflict`              | `confirmation-failed`    | `-32002` | `confirmation_failed`    |
| `cursor_expired`         | The supplied pagination cursor is no longer honored; restart from the first page ([Section 9.1.2](#912-pagination)).         | `400 Bad Request`           | `cursor-expired`         | `-32602` | `cursor_expired`         |
| `range_too_wide`         | The requested availability range exceeds the business's supported limit ([Section 4.3.1](#431-query-availability---post-availabilityquery)). | `400 Bad Request`           | `range-too-wide`         | `-32602` | `range_too_wide`         |
| `rate_limited`           | Too many requests.                                                                                                          | `429 Too Many Requests`     | `rate-limited`           | `-32007` | `rate_limited`           |
| `hold_limit_exceeded`    | The buyer already holds the maximum number of concurrent holds the business permits ([Section 10.1.2](#1012-hold-abuse-prevention)). | `429 Too Many Requests`     | `hold-limit-exceeded`    | `-32007` | `hold_limit_exceeded`    |
| `version_unsupported`    | The requested USP version is not supported.                                                                                 | `400 Bad Request`           | `version-unsupported`    | `-32008` | `version_unsupported`    |
| `service_unavailable`    | Business is temporarily unable to handle requests.                                                                          | `503 Service Unavailable`   | `service-unavailable`    | `-32009` | `service_unavailable`    |
| `server_error`           | Unexpected server failure.                                                                                                  | `500 Internal Server Error` | `server-error`           | `-32603` | `server_error`           |

The signature and proof-of-possession rows are specified in detail in
[Section 10.1.1](#1011-webhook-security); this table is the authoritative
transport mapping for them.

> **`profile_unreachable` may be answered `401` on a privileged request.** `424` remains correct
> where the fetch is an ordinary server-side dependency — registry registration, for instance. But
> under [Section 10.1.6](#1016-platform-authentication-for-privileged-operations) a fetchable profile
> is part of the agent header *being* an identity, so a profile that cannot be retrieved leaves the
> request unauthenticated rather than merely blocked on a dependency. `401` is both the more accurate
> answer and the more actionable one: the caller's own published document is the thing to fix, and
> every client already has a `401` path.
>
> Mandating `424` alone also had a practical cost. It is unreachable from a gRPC-based stack, where
> HTTP statuses are derived from gRPC's closed set of status codes and nothing maps to Failed
> Dependency. An implementation there must either repoint a status mapping shared with every other
> service or pick some third code, and picking arbitrarily is the interoperability failure this table
> exists to prevent. Permitting `401` lets such an implementation be conformant and predictable
> instead.

> **Adding a code.** A new protocol error **MUST** be added to this table with
> all five columns populated before any binding references it. Because the
> `-3200x` range is exhausted, a new code reuses the closest bucket and is
> distinguished by `data.code`. A new business outcome code is added to
> [Section 9.4.2](#942-business-outcome-codes) and **MUST NOT** be given a
> Problem `type` URI.

### 9.5 Embedded Scheduling Protocol (ESP)

The Embedded Scheduling Protocol enables a host application to embed a
business's scheduling UI within its own interface while maintaining delegation
control over payment, participant details, and slot selection.

> **UCP-Native note:** In UCP-Native Mode, ESP extends UCP's Embedded Checkout
> Protocol (ECP). The foundational protocol (communication channel, security
> model, ready/start/complete lifecycle) is inherited from ECP. ESP adds the
> scheduling-specific delegation messages defined in this section.

#### 9.5.1 Message Schemas

> **JSON Schema:** [`schemas/esp.json`](schemas/esp.json) (`$defs/EspMessage`)

ESP uses JSON-RPC 2.0 messaging over `MessageChannel` (web) or injected
globals (native). Every message shares the same framing: `jsonrpc` is exactly
`"2.0"`, `method` is one of the twelve names below, `params` carries the
message-specific payload, and `id` appears only on frames that expect a
correlated reply.

Each message has a `$def` in [`schemas/esp.json`](schemas/esp.json), and
`$defs/EspMessage` is the discriminated union over all twelve. This is the
schema that the validation requirement in
[Section 9.5.3](#953-iframe-security) refers to.

| Message                           | Direction       | Description                                     |
|-----------------------------------|-----------------|-------------------------------------------------|
| `esp.ready`                       | Business → Host | Business signals the embedded UI is ready       |
| `esp.start`                       | Host → Business | Host initiates the scheduling flow with context |
| `esp.slot_selection.request`      | Business → Host | Business requests slot selection from host      |
| `esp.slot_selection.response`     | Host → Business | Host returns the selected slot                  |
| `esp.party_details.request`       | Business → Host | Business requests participant details           |
| `esp.party_details.response`      | Host → Business | Host returns participant information            |
| `esp.payment.credential_request`  | Business → Host | Business requests payment credential            |
| `esp.payment.credential_response` | Host → Business | Host returns the payment credential             |
| `esp.complete`                    | Business → Host | Booking is complete                             |
| `esp.error`                       | Business → Host | Business signals an error during the flow        |
| `esp.cancel`                      | Host → Business | Host requests cancellation of the in-progress flow |
| `esp.timeout`                     | Business → Host | Business signals the session has timed out       |

**`esp.ready` message:**

```json
{
  "jsonrpc": "2.0",
  "method": "esp.ready",
  "params": {
    "delegations": [
      "slot_selection",
      "party_details",
      "payment"
    ],
    "service_id": "svc_massage_001",
    "version": "2026-08-20"
  }
}
```

**`esp.start` message:**

```json
{
  "jsonrpc": "2.0",
  "method": "esp.start",
  "params": {
    "buyer": {
      "first_name": "Alice",
      "email": "alice@example.com"
    },
    "recipient": {
      "first_name": "Max",
      "last_name": "Williams"
    },
    "preferences": {
      "date": "2026-03-16",
      "time_of_day": "afternoon"
    },
    "accepted_delegations": [
      "slot_selection",
      "payment"
    ]
  }
}
```

#### 9.5.2 Delegation Negotiation

When the business sends `esp.ready`, it declares which delegations it supports
via the `delegations` array. The host responds with `esp.start`, specifying
which delegations it accepts via `accepted_delegations`. Only accepted
delegations are active for the session.

| Delegation       | Description                                                                                                                               |
|------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| `slot_selection` | Host provides the time slot picker UI. Business requests slot via `esp.slot_selection.request`.                                           |
| `party_details`  | Host provides participant details, including buyer and optional recipient information. Business requests via `esp.party_details.request`. |
| `payment`        | Host handles payment credential acquisition. Business requests via `esp.payment.credential_request`.                                      |

If a delegation is not accepted, the business handles that step internally
within its embedded UI.

#### 9.5.3 Iframe Security

ESP iframes **MUST** use the `sandbox` attribute with the following minimum
values:

```html

<iframe
        src="https://business.example.com/esp/svc_massage_001"
        sandbox="allow-scripts allow-same-origin allow-forms"
        referrerpolicy="no-referrer"
></iframe>
```

The business **MUST** set Content-Security-Policy headers restricting the
embedded page's capabilities. The host **MUST** use `MessageChannel` for
communication - direct `postMessage` to `window.parent` is not permitted.

**Message validation.** Both peers **MUST** validate every incoming ESP frame
against [`schemas/esp.json`](schemas/esp.json) (`$defs/EspMessage`) before
acting on it, and **MUST** discard a frame that does not validate. A discarded
frame **MUST NOT** advance session state. Because an ESP peer is a
cross-origin document the receiver does not control, an unvalidated frame is
untrusted input on the booking and payment path.

Receivers **MUST** also reject a frame whose `method` is not one of the twelve
registered names, and **MUST** reject a delegation message for a delegation
that was not accepted in `esp.start` ([Section 9.5.2](#952-delegation-negotiation)).

#### 9.5.4 Example Flow

1. Host embeds business scheduling iframe with `sandbox` attributes.
2. Business sends `esp.ready` with `delegations: ["slot_selection", "payment"]`.
3. Host sends `esp.start` with buyer context, optional recipient, and
   `accepted_delegations: ["slot_selection", "payment"]`.
4. Business displays services/availability. When buyer selects a service,
   business sends `esp.slot_selection.request`.
5. Host displays slot picker in its own UI. User selects a slot. Host sends
   `esp.slot_selection.response` with the selected slot.
6. Business creates a pending booking. Business sends
   `esp.payment.credential_request` with amount and currency.
7. Host acquires payment credential from its PSP. Host sends
   `esp.payment.credential_response` with the credential.
8. Business processes payment, confirms booking, sends `esp.complete` with the
   booking confirmation.

#### 9.5.5 Error Handling and Timeouts

If the business encounters an error during any delegation step, it **MUST** send `esp.error` with a machine-readable code, human-readable message, and a `recoverable` flag indicating whether the host can retry.

**`esp.error` message:**

```json
{
  "jsonrpc": "2.0",
  "method": "esp.error",
  "params": {
    "code": "payment_failed",
    "message": "The payment credential was declined by the processor.",
    "recoverable": true
  }
}
```

If the host wants to cancel the in-progress scheduling flow (e.g., user navigated away), it sends `esp.cancel`. The business **MUST** release any held slots and respond with either `esp.error` (code: `"canceled"`) or `esp.complete` with a cancellation status.

**`esp.cancel` message:**

```json
{
  "jsonrpc": "2.0",
  "method": "esp.cancel",
  "params": {}
}
```

**Session timeout:** ESP sessions **SHOULD** have a configurable timeout with a default of 30 minutes. If the session times out (no messages exchanged within the timeout window), the business sends `esp.timeout`. Any pending holds are released and partial booking state is discarded.

**`esp.timeout` message:**

```json
{
  "jsonrpc": "2.0",
  "method": "esp.timeout",
  "params": {
    "message": "The scheduling session has timed out after 30 minutes of inactivity."
  }
}
```

Well-known `esp.error` codes:

| Code               | Description                                          | Recoverable |
|--------------------|------------------------------------------------------|-------------|
| `canceled`         | The flow was canceled by the host via `esp.cancel`   | No          |
| `payment_failed`   | Payment credential was declined                      | Yes         |
| `slot_unavailable` | The selected slot became unavailable during the flow | Yes         |
| `internal_error`   | Unexpected business-side failure                     | No          |

#### 9.5.6 ESP Conformance

A conforming ESP implementation **MUST:**

1. Use the `sandbox` attribute on iframes with the minimum values specified in [Section 9.5.3](#953-iframe-security).
2. Validate all ESP messages against the expected JSON-RPC schema before processing.
3. Support the `esp.error` message for error signaling ([Section 9.5.5](#955-error-handling-and-timeouts)).
4. Release any held slots when the session times out or is canceled.
5. Use `MessageChannel` for communication — direct `postMessage` to `window.parent` is not permitted.

A conforming ESP implementation **SHOULD:**

1. Support delegation negotiation via `esp.ready` and `esp.start` ([Section 9.5.2](#952-delegation-negotiation)).
2. Implement a session timeout of at least 30 minutes.
3. Support the `esp.cancel` message from the host.

> **Observability join:** Participating ESP hosts and businesses **MAY** carry an optional `correlation_id` on `esp.start`, `esp.complete`, and `esp.error` per [Section 9.7](#97-observability-join-non-normative-recommendation).

### 9.6 Transport Infrastructure for Standalone Mode

> *This subsection is not relevant for UCP-Native deployments. UCP-Native
implementations inherit transport infrastructure from UCP.*

Standalone Mode implementations **MUST** provide the following transport
infrastructure:

**TLS Requirements:**

- All USP endpoints **MUST** be served over HTTPS using TLS 1.2 [RFC 5246] or
  later.
- Implementations **SHOULD** support TLS 1.3 [RFC 8446].
- Plaintext HTTP connections **MUST** be rejected.

**Content Negotiation:**

- All endpoints **MUST** accept and return `application/json`.
- Responses **MUST** include `Content-Type: application/json`.

**Transport-Level Security:**

- CORS headers **SHOULD** be configured appropriately for browser-based clients.
- The `X-Content-Type-Options: nosniff` header **SHOULD** be set on all
  responses.
- HTTP Strict Transport Security (HSTS) **SHOULD** be enabled.

### 9.7 Observability Join (Non-Normative Recommendation)

> This subsection is a **non-normative recommendation**. Implementers **MAY** ignore it entirely without failing USP conformance. The keywords below apply only within this subsection and do not modify any binding conformance checklist.

USP does not require any metric system, log product, or alert route. For implementers who choose to join money-path logs across vendors, this subsection recommends a single correlation identifier and consistent propagation rules so independently operated hops are likely to remain joinable. **Not implementing any of the recommendation below is conformant USP.**

**Join key.** One opaque, non-PII token per booking flow identifies related requests across hops. A UUID is sufficient. The value **SHOULD NOT** contain buyer identity or other personally identifiable information.

**Participation.** Generate, propagate, and echo **SHOULD**s apply only to parties that choose to participate in this join convention.

- Clients that participate **SHOULD** send the join id on money-path operations: registry search, booking creation or mutation that completes payment, and checkout completion. On Standalone deployments checkout completion is `POST /bookings/{booking_id}/confirm-payment`; on UCP-Native deployments it is UCP `complete` at the checkout boundary.
- Recipients that participate **SHOULD** propagate the inbound value on outbound calls for that booking flow, including when the outbound call uses a different USP binding (copy the REST header into MCP `_meta.usp.correlation_id` or the reverse). Recipients that participate **SHOULD** generate an id when none arrived and **SHOULD NOT** overwrite an inbound id.
- All recipients **SHOULD NOT** fail an otherwise-conformant request because the join id is absent, empty, or unrecognized (equivalent to ignoring an unknown HTTP header, `_meta` member, or ESP field).
- Recipients that participate **SHOULD** echo the id on error responses as a caller-safe reference, via the same binding's carriage mechanism. Echo is not a substitute for [RFC 9457] Problem Details `type` or `code`. Recipients **MAY** echo on success responses as well.

The join id is not a substitute for `booking_id`, payment identifiers, or order references.

On HTTP hops, senders **MAY** include W3C `traceparent` in addition to the USP join id. `traceparent` is compatible extra distributed-tracing context; it is not a second USP join key.

**Carriage by binding:**

| Binding | Request carriage | Error echo |
|---------|------------------|------------|
| REST ([Section 9.1](#91-rest-binding)) | `USP-Correlation-Id` request header | same response header |
| MCP ([Section 9.2](#92-mcp-binding)) | `_meta.usp.correlation_id`; when MCP runs over HTTP participants **MAY** also send `USP-Correlation-Id` | same field on the error result; when MCP runs over HTTP the response header **MAY** be used as well |
| A2A ([Section 9.3](#93-a2a-binding)) | `USP-Correlation-Id` on the A2A HTTP message | same response header |
| ESP ([Section 9.5](#95-embedded-scheduling-protocol-esp)) | optional `correlation_id` on `esp.start`, `esp.complete`, and `esp.error` | `esp.error` carries the same value |

**REST example:**

```http
POST /bookings HTTP/1.1
Host: business.example.com
USP-Agent: profile="https://agent.example/profiles/scheduling-agent.json"
USP-Correlation-Id: 7f3c2b1a-9e4d-4a8b-8c1f-2d5e6f7a8b9c
Content-Type: application/json

{"service_id": "svc_haircut_001", "slot_id": "slot_20260315_0900", ...}
```

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/problem+json
USP-Correlation-Id: 7f3c2b1a-9e4d-4a8b-8c1f-2d5e6f7a8b9c

{"type": "https://usp-protocol.dev/errors/authentication-required", ...}
```

**MCP example (same join id):**

```json
"_meta": {
  "usp": {
    "profile": "https://agent.example/profiles/scheduling-agent.json",
    "correlation_id": "7f3c2b1a-9e4d-4a8b-8c1f-2d5e6f7a8b9c"
  }
}
```

Participants who sign REST requests **MAY** include `usp-correlation-id` in covered components when the header is present. When `_meta.usp.correlation_id` is present on MCP, existing `usp_p` digest rules include it (only `_meta.usp.authorization` is stripped).

---

## 10. Security

USP references IETF standards directly for all security concerns. This section
is split into USP-specific security
requirements ([Section 10.1](#101-usp-security-requirements), applicable to all
deployment modes) and infrastructure security for Standalone
Mode ([Section 10.2](#102-security-infrastructure-for-standalone-mode), not
relevant for UCP-Native deployments).

### 10.1 USP Security Requirements

These requirements apply to **all** USP implementations regardless of deployment
mode.

#### 10.1.1 Webhook Security

Webhook payloads **MUST** be signed to ensure integrity and authenticity. USP
uses HTTP Message Signatures [RFC 9421] for webhook verification.

**Threat Model:** HTTP Message Signatures protect against:

- **Impersonation** — Attackers sending messages claiming to be legitimate
  participants.
- **Tampering** — Modification of message contents in transit.
- **Replay attacks** — Captured messages resent to different endpoints or at
  different times.
- **Method/endpoint confusion** — Signed payloads replayed with different HTTP
  methods or to different paths.

**Signing Requirements:**

- **Algorithm:** `ecdsa-p256-sha256` is **RECOMMENDED**. `rsa-pss-sha512` is
  **DEPRECATED** and **MUST NOT** be used in UCP-Native mode. Standalone mode
  implementations **MAY** use it during a transition period ending 2027-12-31,
  after which only ECDSA is permitted. New implementations **MUST** use
  `ecdsa-p256-sha256`.
- **Signature encoding:** ECDSA signatures **MUST** use fixed-width raw `r||s`
  encoding per RFC 9421, **not** ASN.1/DER. The signature value is the
  concatenation of `r` and `s` as fixed-length unsigned big-endian integers:
  64 bytes for P-256 (32 + 32). Many crypto libraries (OpenSSL, Java, .NET)
  default to DER encoding and require explicit conversion.
- **Covered components:** The signature **MUST** cover at minimum: `@method`,
  `@authority`, `@path`, `content-digest`, and `content-type`.
  Including `@authority` prevents cross-host relay attacks; including `@path`
  prevents endpoint confusion. The freshness timestamp is carried as the
  RFC 9421 `created` **signature parameter** (`;created=...`), which businesses
  **MUST** include on webhooks; it is a parameter, not a covered component, and
  is never written as `@created`.
- **Content digest:** The request **MUST** include a `Content-Digest`
  header [RFC 9530] computed over the webhook body.
- **Key ID:** The `Signature-Input` **MUST** include a `keyid` parameter that
  matches a key in the business profile's `keys` array (or, during transition,
  its `signing_keys` fallback; see resolution rule below).

**Intermediary Warning:** Proxies, API gateways, and other intermediaries
**MUST NOT** re-serialize JSON bodies, as this would invalidate the signature.
The `Content-Digest` is computed over raw bytes; any modification breaks
verification.

**Signing Keys in Business Profile:**

When the business sends signed webhooks, the business profile **MUST** publish
signing material in a top-level `keys` array containing one or more public keys
in JWK format [RFC 7517] (UCP-canonical, so the profile document is also a
valid JWK Set). The profile **MAY** also publish a top-level `signing_keys`
array during transition; dual-publishing identical `keys` and `signing_keys` is
**RECOMMENDED** so USP publishers satisfy both UCP main/draft verifiers and
legacy readers. When both arrays are present they **MUST** list the same keys.
Verifiers **MUST** resolve a `keyid` against `keys` when it is present and fall
back to `signing_keys` otherwise. This publisher and verifier rule applies to
platform profiles ([Section 8.2.3](#823-platform-profile)) identically. See
[Section 8.2.1](#821-business-profile-fields) for the full business profile
structure and [Section 8.2.2](#822-profile-hosting-requirements) for profile
hosting requirements.

> **`keys` alias ([UCP] migration).** [UCP] is moving its canonical key array
> from `signing_keys` to a top-level `keys` array, so that the profile document
> is simultaneously a valid JWK Set [RFC 7517]. USP tracks this without forcing
> a flag day: a profile **MAY** publish `keys` in addition to, or instead of,
> `signing_keys`, and both arrays **MUST** list the same keys when both are
> present. Verifiers **MUST** resolve a `keyid` against `keys` when it is
> present and fall back to `signing_keys` otherwise. This rule applies to
> platform profiles ([Section 8.2.3](#823-platform-profile)) identically.

> **JSON Schema:** [/$defs/SigningKey](schemas/profile.json) · [schemas/usp.json](schemas/usp.json)

```json
{
  "usp": { "..." : "..." },
  "keys": [
    {
      "kid": "usp-webhook-key-2026-02",
      "kty": "EC",
      "crv": "P-256",
      "x": "...",
      "y": "...",
      "use": "sig",
      "alg": "ES256"
    }
  ],
  "signing_keys": [
    {
      "kid": "usp-webhook-key-2026-02",
      "kty": "EC",
      "crv": "P-256",
      "x": "...",
      "y": "...",
      "use": "sig",
      "alg": "ES256"
    }
  ]
}
```

Each `SigningKey` object has the following fields:

| Field | Type   | Required    | Description                                                                                                 |
|-------|--------|-------------|-------------------------------------------------------------------------------------------------------------|
| `kid` | string | **Yes**     | Key ID. Matched against the `keyid` parameter in the `Signature-Input` header to identify the signing key. |
| `kty` | string | **Yes**     | Key type, e.g. `EC` or `RSA` (`OKP` where the counterparty profile defines it).                            |
| `crv` | string | Conditional | Elliptic curve, e.g. `P-256` or `P-384`. **REQUIRED** when `kty` is `EC`.                                  |
| `x`   | string | Conditional | X coordinate (base64url). **REQUIRED** for EC keys.                                                        |
| `y`   | string | Conditional | Y coordinate (base64url). **REQUIRED** for EC keys.                                                        |
| `n`   | string | Conditional | Modulus (base64url). **REQUIRED** for RSA keys.                                                             |
| `e`   | string | Conditional | Exponent (base64url). **REQUIRED** for RSA keys.                                                            |
| `use` | string | No          | Intended key usage: `sig` or `enc`. **SHOULD** be set to `sig` for webhook verification keys.              |
| `alg` | string | No          | Algorithm, e.g. `ES256`, `ES384`, or `RS256`. Verifiers **MUST** support verifying `ES256`; signers **SHOULD** default to it. Other values are **OPTIONAL**, and the JWK vocabulary is open (see the forward-compatibility rule in [Section 10.1.6](#1016-platform-authentication-for-privileged-operations)): a verifier that encounters a key type, curve, or algorithm it does not implement **MUST** skip that key rather than reject the profile. |

Multiple keys **MUST** be supported for key rotation. The business **SHOULD**
publish the new key before transitioning to it. Old keys **MUST** be retained
for at least **7 days** after rotation. Businesses **SHOULD** rotate keys every
**90 days**.

**Key Compromise Response:**

1. Immediately remove the compromised key from `keys` and from `signing_keys`
   when that transition alias is also published.
2. Add a new key with a different `kid` (to both arrays when dual-publishing).
3. Reject all signatures made with the compromised key.

**Verification:** Platforms **MUST** verify webhook signatures before processing
events by parsing `Signature` and `Signature-Input` headers per [RFC 9421],
looking up the `keyid` in the business profile's `keys` array first (falling
back to `signing_keys` when `keys` is absent), verifying the signature, and
verifying the `Content-Digest` matches the body.

**Signature and Proof-of-Possession Verification Error Codes:**

| Error Code           | HTTP Status | Description                                                                                  |
|----------------------|-------------|----------------------------------------------------------------------------------------------|
| `signature_missing`  | 401         | Request does not include required `Signature` and `Signature-Input` headers. Responses **SHOULD** carry `data.mechanism` naming the mechanism that was expected, since this code now covers more than one. |
| `signature_invalid`  | 401         | Signature verification failed.                                                                |
| `key_not_found`      | 401         | The `keyid` in `Signature-Input` does not match any key in the signer's profile (`keys`, else `signing_keys`). |
| `digest_mismatch`    | 400         | `Content-Digest` header does not match the computed digest of the body. (400, matching [UCP]: the message is malformed rather than unauthenticated.) |
| `algorithm_unsupported` | 400      | The signature algorithm of the resolved key is not supported by the verifier.                |
| `signature_expired`  | 401         | The `created` signature parameter is outside the freshness window the verifier enforces. Applies to webhooks (see the replay rules below) and to any other signature the verifier evaluates for freshness; it does **not** apply to request signatures, where `created` is optional and replay protection is the signed `Idempotency-Key` ([Section 9.1.4](#914-request-signing)). |
| `pop_proof_missing`  | 401         | A required `platform_key_pop` proof is absent, or a credential carrying `cnf` was presented without one. A business **MUST** return this rather than accepting the credential as a bearer token ([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)). |
| `pop_proof_invalid`  | 401         | The proof failed to parse or verify: bad `typ`, rejected `alg`, signature failure, or a mismatched `htm`/`htu`, `usp_m`/`aud`/`usp_p`, or `ath`. |
| `pop_key_mismatch`   | 401         | The [RFC 7638] thumbprint of the proof header `jwk` does not equal the `cnf.jkt` recorded for the presented credential — the cross-key replay case. |
| `pop_proof_replayed` | 401         | The proof's `jti` has already been seen inside the freshness window. |
| `proof_nonce_required` | 401       | The business requires a nonce. The response carries `data.nonce`, and the platform retries with a fresh proof carrying it. |

> **REST:** [401/400 responses](openapi/usp-rest.json) · **MCP:** [JSON-RPC error codes](openrpc/usp-mcp.json)

**Response Signing:** Businesses **SHOULD** sign responses for booking
confirmations and pricing data using HTTP Message Signatures [RFC 9421].
Response signatures use `@status` instead of `@method` as a covered component.

**Replay Protection:** The rules differ by direction, because the two
directions carry different anti-replay material.

- **Webhooks (business to platform).** Businesses **MUST** include the `created`
  signature parameter, and receiving platforms **MUST** reject payloads whose
  `created` is older than a configurable window (RECOMMENDED: **5 minutes**).
  Platforms **MUST** additionally track the event `id` and reject duplicates.
  Both checks **MUST** be applied together; a timestamp alone is insufficient.
  A webhook has no idempotency key of its own, which is why the timestamp is
  required here.
- **Requests (platform to business).** Replay protection is the signed
  `Idempotency-Key`, per [Section 9.1.4](#914-request-signing) and matching
  [UCP]'s model. `created` is OPTIONAL on request signatures, and businesses
  **MUST NOT** reject a request solely because it carries no `created`
  parameter.

Note that `created` is an RFC 9421 signature *parameter* (`;created=...`), not
a covered component identifier; it is never written as `@created`.

#### 10.1.2 Hold Abuse Prevention

When a business supports holds (`"holds": true`), it **MUST** implement
safeguards against hold abuse:

- **Concurrent hold limits:** Maximum concurrent holds per buyer per service (
  recommended: 1-3). A business that refuses a hold on this basis **MUST**
  return `hold_limit_exceeded` ([Section 9.4.3](#943-protocol-errors)) rather
  than a generic rate-limit or validation failure, so the platform can tell
  "you already hold this" apart from "you are calling too often" and can
  release an existing hold instead of backing off.
- **Short TTLs:** Hold TTL **SHOULD** be between 5 and 10 minutes.
- **Backoff for repeated hold-and-release:** Businesses **SHOULD** implement
  exponential backoff or temporary blocking for buyers who repeatedly acquire
  and release holds without completing bookings.
- **IP and buyer tracking:** Businesses **MAY** track hold patterns by buyer
  identity and IP address to detect automated abuse.

#### 10.1.3 Data Privacy

USP carries buyer and recipient personal data (`buyer`, `recipient`,
`delivery_address`, and free-text `notes`, which in scheduling frequently
contains health, accessibility, or household detail). Both parties hold that
data, so both are constrained here.

**Business requirements:**

- Buyer personal data **MUST** be transmitted only over encrypted connections.
- Businesses **SHOULD** minimize the buyer data returned in responses to what is
  necessary for the operation.
- Businesses **MUST** comply with applicable data protection regulations (GDPR,
  CCPA, etc.) regarding buyer data retention and deletion.

**Platform requirements.** A platform or agent is a processor of the same data
and, unlike the business, often handles many buyers across many businesses.
Earlier drafts placed no obligations on it at all.

- **Log minimization.** Platforms **MUST NOT** write `buyer`, `recipient`,
  `delivery_address`, or `notes` values to application logs, traces, or
  analytics events. Log the `booking_id`, `service_id`, and status instead,
  which are sufficient to debug a booking flow. Where a request or response body
  is captured wholesale for debugging, these fields **MUST** be redacted before
  the record is persisted.
- **Redaction in error echoes.** Error responses and diagnostics **MUST NOT**
  echo personal data back to a third party. When a `validation_error` refers to
  a field carrying personal data, the message **MUST** identify the field by
  name or JSON Pointer and **MUST NOT** include its value. A message such as
  "invalid phone number" is conformant; one that quotes the number is not,
  because errors propagate into logs and operator surfaces that the buyer never
  consented to.
- **Cache bounds.** Personal data **MUST NOT** be cached beyond the life of the
  booking flow that required it. Platforms **MAY** retain personal data for the
  duration of an active booking they are managing on the buyer's behalf, and
  **MUST** discard it when the booking reaches a terminal status
  ([Section 5.1.1](#511-permitted-transitions-by-operation)) or the buyer's
  session ends, whichever is later. Catalog and availability data carry no
  personal data and are cached per [Section 4.4](#44-caching-strategy) without
  these limits.
- **No secondary use.** Platforms **MUST NOT** use personal data obtained
  through a USP booking for any purpose other than completing and managing that
  booking, unless the buyer has separately consented
  ([Section 10.1.4](#1014-buyer-consent)).
- **Onward transfer.** A platform that forwards personal data to a further party
  (for example a sub-agent completing the booking) **MUST** limit the forwarded
  fields to those the receiving operation requires.
- **Booking-question answers.** Answers submitted under the booking questions
  extension ([Section 11.4](#114-booking-questions-extension)) are personal
  data under every rule above. Platforms **MUST** redact all answers from logs
  and **MUST** delete answers to questions marked `sensitive` as soon as the
  immediate flow no longer needs them. Businesses **MUST NOT** echo a sensitive
  answer in `booking_question_state[]`, `messages[]`, eligibility reasons, or
  diagnostics, and **MUST NOT** echo uploaded files, signatures, markup, or
  credentials at all ([Section 11.4.10](#11410-privacy-and-safety)).

#### 10.1.4 Buyer Consent

For service bookings that involve personal data (contact information, health
details, location data), businesses **MUST** provide a mechanism for capturing
and transmitting buyer consent.

> **Scope:** This section covers **privacy** consent categories aligned with UCP
> `buyer_consent`. It **does not** define merchant-mandated acceptance
> (required checkboxes, waivers, or policy acknowledgments before booking). Those
> use the UCP checkout overlay or USP `requires_action` paths in
> [Section 7.5.1](#751-merchant-policy-parity-and-eligibility-ucp-overlay).

**Consent categories** (aligned with UCP Buyer Consent extension):

| Category        | Description                                                                                                                     |
|-----------------|---------------------------------------------------------------------------------------------------------------------------------|
| `analytics`     | Consent for the business to use booking data for analytics and service improvement.                                             |
| `marketing`     | Consent for the business to send marketing communications to the buyer.                                                         |
| `preferences`   | Consent for the business to store and use buyer preferences (preferred resources, times, etc.).                                 |
| `sale_of_data`  | Consent for the business to sell or share buyer data with third parties.                                                        |
| `health_data`   | *USP-specific extension.* Consent for processing health-related data (applicable to healthcare verticals). **MUST** comply with HIPAA/GDPR as applicable. |

Businesses **MAY** define additional consent categories using their vendor
namespace (e.g., `x-acme-research`).

Consent is transmitted in the `create_booking` request as an optional `consent`
object **nested inside the `buyer` object** (matching UCP's `checkout.buyer.consent` pattern):

> **REST:** [POST /bookings](openapi/usp-rest.json) · **MCP:** [create_booking](openrpc/usp-mcp.json)

```json
{
  "buyer": {
    "first_name": "Alice",
    "last_name": "Williams",
    "email": "alice@example.com",
    "consent": {
      "analytics": true,
      "marketing": false,
      "sale_of_data": false
    }
  }
}
```

Businesses **MUST** respect the consent selections and **MUST NOT** assume
consent for categories not explicitly granted.

> **Note:** Consent transmission is **declarative** — the protocol communicates
> consent choices but does not enforce them. Legal compliance with applicable
> data protection regulations remains the business's responsibility. Platforms
> **SHOULD NOT** assume consent without explicit buyer action.

#### 10.1.5 Sensitive Credential Handling

- Raw payment credentials (card numbers, bank account details) **MUST NOT** be
  transmitted via USP APIs. Payment processing **MUST** use the redirect or
  tokenized patterns defined in the [Paid Bookings extension](#74-paid-bookings-extension-schema).
- Sensitive identity documents (government IDs, health records) **MUST NOT** be
  included in booking request/response payloads. Businesses requiring such
  documents **SHOULD** use out-of-band secure channels.
- Buyer personal data **MUST** be tokenized or encrypted when stored by
  platforms beyond the immediate transaction scope.

#### 10.1.6 Platform Authentication for Privileged Operations

USP separates operations into two trust tiers, independent of deployment mode:

- **Public operations** (catalog browsing, availability queries, and profile
  discovery at `/.well-known/usp` or `/.well-known/ucp`) **MAY** remain
  unauthenticated. These responses carry no buyer data and mutate no state, so
  forcing authentication here blocks browse-only integrations for no security
  benefit.
- **Privileged operations** (creating, updating, cancelling, or
  rescheduling a booking; business-authenticated confirmation of a booking
  per [Section 5.3.4](#534-confirm-booking---post-bookingsbooking_idconfirm),
  which a platform principal **MUST NOT** invoke; creating or releasing an
  inventory hold; any
  payment-adjacent completion; joining, reading, or acting on a waitlist entry;
  registering or modifying a feed subscription; registry writes that mutate
  the discovery index; and any response that includes buyer personal data)
  **MUST** be authenticated. A resource identifier (booking ID, site ID, hold
  ID, registry entry ID) is not a credential; treating it as one lets anyone
  who can guess or observe an identifier act on it.

**Enforcement posture is declared, not negotiated.** The `authorization`
policy's `privileged_operations_require_authentication` flag declares whether a
deployment *enforces* the requirement above. It does not grant permission to
ignore it. A deployment that publishes `false` declares itself **out of
conformance for privileged operations**; the value is intended only for
explicitly non-production sandbox deployments. A platform **MUST** treat
`false` as a signal to **refuse** to transact real bookings or transmit buyer
personal data to that deployment — refuse, not warn and continue. Publishing
`true` while accepting unauthenticated privileged requests is likewise
non-conformant.

**This split, and the MUST on privileged operations, is a deliberate USP
requirement layered on top of [UCP]'s own posture.** Every other UCP-inherited
concern in [Section 7.3](#73-inherited-infrastructure) still carries over
unchanged. [UCP]'s HTTP/REST binding treats platform authentication as
optional (`SHOULD`) and defers to business policy, which is sufficient when
the calling population is a small, enumerable set of well-known platforms
(large AI assistants and shopping surfaces) that can be vetted out-of-band
before onboarding. USP's scheduling domain additionally has to support
**personal, single-user agents**: one distinct agent instance per consumer,
with no realistic pre-onboarding step and no brand-level accountability behind
it, where unauthenticated booking mutations, holds, and PII exposure carry
materially higher risk against a materially larger and less enumerable
population of callers. USP hardens this one point rather than inheriting
UCP's optional posture for it; this applies equally in UCP-Native Mode (see
[Section 7.3](#73-inherited-infrastructure)).

**Identity binding (MUST, mechanism-independent):** Regardless of which
authentication mechanism is used, every request to a privileged operation
**MUST** carry a `USP-Agent` (or `UCP-Agent`, in UCP-Native Mode) header
resolving to a profile that is fetchable per
[Section 8.2.2](#822-profile-hosting-requirements) (HTTPS, no redirects,
cached by URI, minimum 60-second TTL floor). When a credential is presented,
the business **MUST** confirm the authenticated principal is authorized to act
on behalf of the profile identified in the agent header, and **MUST** reject
requests where the two conflict.

**What "authorized to act on behalf of the profile" means when the profile is
shared and keyless.** Read naively, the requirement above is unsatisfiable for a
permissionless caller: a profile URI is **self-asserted**, it is fetched over an
unauthenticated `GET`, and a single profile document is deliberately shared by
every instance of a platform - so nothing in the document can distinguish one
caller from another, and no business can verify the claim by inspecting it. A
specification that requires the impossible gets implemented as a string
comparison against a caller-supplied header, which authorizes nothing.

The requirement is therefore satisfied as follows:

- **The authenticated principal is the key**, not the URI. Under
  `platform_key_pop` it is the `jkt`; under `http_message_signature` it is the
  profile-published key that verified the signature; under the pre-established
  mechanisms it is the registered client.
- **The profile URI carries branding, capabilities, and contact details.** It is
  descriptive metadata, and a business **MUST NOT** treat it as an
  authentication factor or as evidence of who is calling.
- **Binding is trust-on-first-use, and it is keyed by principal, not by URI.**
  On first contact a business records the pairing of principal to profile URI.
  On subsequent requests it **MUST** reject a request where *that principal*
  presents a **different** profile URI than the one recorded for it: one key
  asserting two identities is the impersonation signal. A business **MAY** flag
  or rate-limit the converse case, where a different key claims a profile URI
  already bound to another key.

  **The direction matters, and only one of the two is implementable.** Because a
  single profile document is deliberately shared by every instance of a platform
  (see above), many distinct principals legitimately present the *same* profile
  URI - that is the normal case for a population of personal agents, not an
  attack. A business that instead bound URI to principal and rejected
  mismatches would admit the first agent instance to contact it and reject every
  other instance of the same platform, permanently. Hence the converse case is a
  soft signal a business **MAY** act on, and never a required rejection.
- **One credential is enough.** A key-bound credential satisfies this MUST on
  its own: the `cnf` binding *is* the proof that the caller is the principal the
  business recorded. A business **MUST NOT** additionally require a separate
  platform credential on the same request for the sole purpose of satisfying
  identity binding.

The same reading applies wherever this requirement is restated for the MCP
binding ([Section 9.2.2](#922-requestresponse-format)), where the agent header's
role is played by `_meta.usp.profile`.

**Where the policy is published (both modes):** The `authorization` object is
defined once in [`schemas/profile.json`](schemas/profile.json)
`$defs/AuthorizationPolicy` and published according to deployment mode:

- **Standalone Mode:** as a top-level `authorization` member of the business
  profile at `/.well-known/usp` ([Section 8.2.1](#821-business-profile-fields)).
- **UCP-Native Mode:** as `config.authorization` on the business's
  `dev.usp-protocol.services` service binding inside the `ucp.services` registry of
  `/.well-known/ucp` ([Section 7.2](#72-profile-registration-in-well-knownucp)).
  USP **MUST NOT** add top-level members to a [UCP] profile document: under
  UCP's namespace governance ([Section 2.5](#25-namespace-governance)) a
  non-UCP declaration belongs under the reverse-domain key of its own
  authority, which for USP is `dev.usp-protocol.*`. Within that key, `config` is the
  member [UCP] defines for carrying entity-specific settings on a service or
  capability entry, so the policy travels in the slot UCP already reserves for
  it rather than as an invented sibling field.

**What that one policy governs (UCP-Native).** The policy published on the
`dev.usp-protocol.services` binding governs **every USP privileged operation this
business exposes**, whichever endpoint carries it — not only requests sent to the
USP endpoint that binding declares. In UCP-Native Mode a privileged USP operation
is routinely carried on a [UCP] endpoint: creating a booking travels as the
`dev.usp-protocol.services.paid_bookings` extension on `POST /checkout-sessions`
([Section 7.4](#74-paid-bookings-extension-schema)), which is a UCP URL governed by
a UCP binding. A platform **MUST** apply the policy to those requests too, and a
business **MUST** accept the declared mechanism on them.

A business **MUST NOT** publish a USP `authorization` policy on a [UCP] service
binding such as `dev.ucp.shopping`, for the namespace reason above: a USP
declaration belongs under `dev.usp-protocol.*`, and `dev.ucp.shopping.config` is
UCP's slot, not USP's. A platform therefore **MUST NOT** read the absence of
`config.authorization` on a UCP binding as meaning no authentication is required
for USP operations on that binding's endpoints, and **MUST NOT** treat a
fail-closed posture as satisfied by that absence — the single policy on the USP
binding is the authoritative declaration for both.

> Without this rule the two statements above are irreconcilable for a
> fail-closed client: [Section 7.2](#72-profile-registration-in-well-knownucp)
> says Section 10.1.6 applies to UCP-Native checkout and booking-extension
> operations, while a policy scoped to "the USP endpoint that binding declares"
> would leave a proof on `POST /checkout-sessions` unauthorised by anything the
> profile publishes. Such a client would then either refuse to transact against a
> conformant business or send a proof it cannot justify.

A business **MUST** accept at least one mechanism for privileged operations,
and **MUST** publish which one(s) it requires via that `authorization` policy.
The following table is **illustrative, not exhaustive**: it documents the
mechanisms USP describes today, and a business accepting only a mechanism
added later - by USP or by [UCP] - is conformant. Reading the table as a
closed set would contradict the forward-compatibility rule below, which
makes this list an extension point.

| Mechanism                                       | Onboarding      | Best fit                                                                                                                                                                                                                                                                                                    |
|--------------------------------------------------|-----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| HTTP Message Signatures ([RFC 9421])              | Permissionless  | **RECOMMENDED default.** Keyed off the `keys` already published in the platform profile (or the transition `signing_keys` alias; verifiers resolve `keys` first) ([Section 9.1.4](#914-request-signing)). Requires no prior credential exchange, so a personal agent authenticates by publishing a profile: the same mechanism scales unchanged whether one platform or a million distinct agent instances are calling. |
| Platform key proof-of-possession (`platform_key_pop`) | Permissionless | Proves possession of an **ephemeral key the caller never transmits**, as a compact JWS derived from DPoP ([RFC 9449]). The business records the [RFC 7638] thumbprint (`jkt`) as the platform identifier; nothing is published, registered, or rotated, and the platform profile stays keyless. Composes with rather than replaces the rows around it: it is what lets a permissionless caller authenticate without the [RFC 9421] covered-component machinery, and what makes a booking-scoped credential **sender-constrained** via `cnf.jkt`. Not a credential on its own. |
| Booking-scoped capability credential              | Issued at creation | Authorizes `get`/`update`/`cancel`/reschedule/PII-bearing operations on **one specific booking or waitlist entry**, independent of the calling platform's identity. Does **not** authorize `confirm`. Answers the actual authorization question for continuation operations, "does this caller hold the credential for this booking," rather than "is this caller a known platform." Shape defined at [`schemas/profile.json`](schemas/profile.json) `$defs/BookingScopedCredential`. Issued to a `platform_key_pop` caller it carries `cnf`, and is then sender-constrained: the value alone is not usable. |
| OAuth 2.0 Bearer tokens ([RFC 6749]/[RFC 6750])   | Pre-established | Known host platforms with a registrable client: `client_credentials` grant, or Standalone Mode's identity-linking `authorization_code` flow ([Section 10.2.4](#1024-identity-linking)). |
| API keys                                          | Pre-established | Simple integrations with a small number of known platforms. |
| Mutual TLS (mTLS)                                 | Pre-established | High-security environments requiring certificate-based authentication. |

A business **SHOULD NOT** rely on a pre-established mechanism (OAuth, API key,
mTLS) as its *only* accepted option once it intends to serve platforms it has
not individually vetted, since doing so reintroduces the pre-onboarding
bottleneck this section exists to avoid for personal agents. HTTP Message
Signatures or a booking-scoped credential **SHOULD** be offered alongside any
pre-established mechanism for that reason.

**Forward compatibility (MUST):** The mechanism list, the signing-key
vocabulary, and the profile documents that carry them are extension points, not
closed sets. A consumer **MUST NOT** reject a profile document, a key, or an
`authorization` policy solely because it contains a mechanism identifier, JWK
member, algorithm, or profile field the consumer does not recognize; it **MUST**
ignore what it does not recognize and continue with what it does. A consumer
**MUST NOT** treat an unrecognized mechanism as an accepted one: if none of the
mechanisms it recognizes is present, it **MUST** behave as though no mutually
supported mechanism exists and fail closed. This is what lets USP inherit a new
[UCP] mechanism or algorithm as a data change rather than a specification
revision.

**This rule governs profile documents, keys, and `authorization` policies. It
does *not* extend to a credential's `cnf` object or to a proof-of-possession
proof**, both of which are closed structures. A consumer **MUST** reject an
unrecognized member or an unrecognized confirmation method there rather than
ignore it. The two rules point in opposite directions on purpose: ignoring an
unrecognized field in a profile costs a capability, whereas ignoring an
unrecognized confirmation method silently downgrades a sender-constrained
credential to a bearer token, which is precisely the failure this section's
proof-of-possession mechanism exists to prevent.

The single exception is a misplaced policy: a service binding that declares
`authorization` as a direct member instead of under `config` **MUST** be
rejected ([Section 8.2.1](#821-business-profile-fields)). Ignoring it would
leave the business advertising an authentication requirement that no conforming
platform reads, which fails open in exactly the way this section forbids.

**Normative placement of `platform_key_pop` (MUST, both modes).** The
`platform_key_pop` mechanism is specified **in this section**, which applies in
both deployment modes, and **not** in
[Section 10.2.3](#1023-authentication-and-authorization). Section 10.2.3 already
says a business **SHOULD** support DPoP ([RFC 9449]) for proof-of-possession,
but it sits inside [Section 10.2](#102-security-infrastructure-for-standalone-mode),
which UCP-Native deployments skip in their entirety
([Section 7.3](#73-inherited-infrastructure)) - so a mechanism specified there
would be inapplicable to exactly the deployments
[Section 7.3](#73-inherited-infrastructure) directs to keep reading this
section.

The two are **distinct, not one generalizing the other.** Section 10.2.3's DPoP
sentence hardens a *pre-established* OAuth Bearer token: it presumes a token
already exists and adds sender-constraint to it. `platform_key_pop` is a
permissionless mechanism with no token at all, usable by a caller that has never
been onboarded. A business **MAY** implement either without the other. Where a
deployment does both, the same key **SHOULD** serve both, so there is one key
and one custody item rather than two.

**Carriage in UCP-Native Mode (MUST).** Two different rules apply, because two
different governance models are in play, and conflating them is what has made
this question look unanswerable:

- **On USP's own service endpoint** - the endpoint declared by the
  `dev.usp-protocol.services` binding - USP defines the request headers in both modes.
  The credential and proof are carried exactly as in Standalone Mode.
- **On a [UCP]-governed endpoint**, such as checkout, USP **MUST NOT** redefine
  the `Authorization` header, which UCP owns. The proof rides the `DPoP`
  request header, which [RFC 9449] defines independently of the `Authorization`
  authentication scheme and which is therefore additive rather than a
  redefinition. An issued credential is returned **in the response body, inside
  the `dev.usp-protocol.services.paid_bookings` extension**, as a sibling of that
  extension's `booking` object - never as an invented member of the [UCP]
  checkout root, and never *inside* `booking`, which carries scheduling context
  that platforms persist and re-display and so must never hold a secret.

This resolves an open question that the namespace-governance rule above does not
by itself answer. That rule governs **profile documents**: USP declares under
`dev.usp-protocol.*` and adds no top-level member to `/.well-known/ucp`. **Response
bodies are governed by [UCP]'s extension-composition model instead** - an
extension declares what it adds through a registered capability and an `allOf`
composition over `$defs` keyed by the extended object
([Section 7.4](#74-paid-bookings-extension-schema)). That is already how
`dev.usp-protocol.services.paid_bookings` contributes `booking` to a checkout. A
credential added the same way is therefore a *declared* extension member, not an
invented one, and requires no new governance rule.

**Relationship to [UCP]: an extension, not an inheritance.** [UCP] resolves
signing keys from the keys published in a platform profile. A credential bound
by `cnf.jkt` to a key that is deliberately **not** in the platform profile is
therefore a key-resolution path [UCP] does not define. It is *permitted* - UCP's
mechanism list is open and businesses **MAY** enforce additional rules - but
implementers **MUST NOT** read `platform_key_pop` as [UCP] conformance, and a
[UCP]-only verifier is not expected to support it. Should [UCP] later define its
own proof-of-possession pattern, USP reconciles with it rather than assuming
alignment.

Conversely, one point converges rather than diverging, and is worth stating so
the identity-binding rule above is not mistaken for a departure: [UCP]'s
identity-binding rule is **consistency-only** - a verifier ensures the
authenticated identity is consistent with the agent header. USP's requirement
that a fetchable profile accompany *every* privileged request is **stricter**
than [UCP], not looser.

##### The `platform_key_pop` mechanism

**Key generation and platform identity.** On first contact with a business, a
platform generates a keypair, keeps the private half local, and never publishes
it. The public key travels only inside the proof, as a bare JWK in the proof
header. The business computes its [RFC 7638] thumbprint and **that thumbprint,
`jkt`, is the platform identifier** - there is no registration step, no token
endpoint, and no pre-established credential.

Nothing about this key belongs in the platform profile. It is a per-credential
key, not a published platform identity key, so none of the publication,
rotation, or key-lifecycle machinery in
[Section 9.1.4](#914-request-signing) applies, and the platform profile stays
**keyless** - which [Section 8.2.3](#823-platform-profile) makes conformant by
requiring `keys` only when the platform *signs* privileged requests. A proof is
not [RFC 9421] request signing, on either binding.

Because the key is self-generated, a business **MUST** resolve it from the proof
header and **MUST** ignore any `kid`: there is no published key set to resolve a
`kid` against, and honouring one would reintroduce the key-resolution step this
mechanism exists to remove.

**Binding at issuance is in-band.** A resource-creating privileged operation
carries a proof and **no credential**. The business verifies the proof, computes
`jkt`, binds it to the `USP-Agent` profile URI on first contact, records it as
the platform identity, and binds the credential it issues to that same key,
echoing the binding back:

```json
"booking_scoped_credential": {
  "value": "bsc_7f3c1a9e4b2d8065f1ae93c7",
  "expires_at": "2026-06-14T18:00:00Z",
  "cnf": { "jkt": "0ZcOCORZNYy-DWpqq30jZyJGHTN0d2HglBV3uiguA4I" }
}
```

The echo is not decoration: it is the only way a platform can detect a business
that accepted the proof and then issued an **unbound** credential anyway. A
platform **SHOULD** verify that `cnf.jkt` matches its own key and **MUST NOT**
treat a credential returned without `cnf` as sender-constrained.

**Presentation.** The same flow, two envelopes. Verification order and claim
semantics are identical; only the wire form differs:

| | REST | MCP (stdio and HTTP-SSE) |
|---|---|---|
| Credential | `Authorization: DPoP <bsc_…>` | `_meta.usp.authorization.credential` |
| Proof | `DPoP` header, `typ: dpop+jwt` ([RFC 9449]) | `_meta.usp.authorization.proof`, `typ: usp-pop+jwt` |
| Binds the operation | `htm` | `usp_m` (JSON-RPC method name) |
| Binds the target | `htu` | `aud` (a published business profile URI) |
| Binds the arguments | *(not covered)* | `usp_p`, a digest over the canonicalized `params` |
| Freshness | `iat`, `jti`, optional `DPoP-Nonce` | `iat`, `jti`, optional `nonce` after a challenge |
| Binds the credential | `ath` | `ath` |

Two consequences are worth stating rather than leaving to be discovered. Over
REST the proof is a **standard [RFC 9449] proof**, so an implementer can use an
off-the-shelf DPoP library, and `DPoP` is an IANA-registered authentication
scheme - unlike `signature`, which this section already has to caveat. Over MCP
the `typ` differs deliberately, so that neither proof can be replayed as the
other before claim checking, and the MCP profile is **stronger on argument
integrity**: `usp_p` covers `buyer`, `delivery_address` and every other
argument, so an intermediary cannot alter the call. The MCP claim set,
canonicalization, and the reason `aud` is mandatory there are specified in
[Section 9.2.2](#922-requestresponse-format).

The scheme change from `Bearer` to `DPoP` on REST is load-bearing, not
cosmetic. It is what stops a business from silently accepting a
sender-constrained credential as a plain bearer token, and it removes the
credential from the three-way `Authorization: Bearer` collision it previously
shared with `oauth2_bearer` and `api_key`.

**Algorithms.** `EdDSA` (Ed25519) is the floor and **MUST** be supported by any
business advertising `platform_key_pop`; `ES256` **MAY** be accepted in
addition. EdDSA is the floor deliberately: it avoids the fixed-width `r||s`
versus DER encoding trap that [Section 9.1.4](#914-request-signing) already has
to warn about for ECDSA. A business **MUST** reject `alg: none`, and **MUST**
reject a proof whose header JWK carries any private-key member. Accepted
algorithms are advertised through the `authorization` policy, which is an open
object, so this requires no schema change.

**The curve is part of the identity (MUST).** A business **MUST** reject a proof
whose header JWK declares a `crv` other than the one the accepted `alg`
requires - `Ed25519` for `EdDSA` - and **MUST NOT** treat two thumbprints that
differ only in `crv` as distinct principals. Verifying the signature does not
imply this check, and the omission is not benign. The [RFC 7638] thumbprint
covers `crv`, and JOSE libraries in wide use accept an `OKP` JWK whose `crv` is
any of `Ed25519`, `Ed448`, `X25519` or `X448` without validating `x`'s length
against it - so one key's own bytes, merely re-labelled, produce a *different*
`jkt` that still verifies against that same header JWK. Because the thumbprint
**is** the platform identifier, a verifier that skips this gives one key several
identities: a principal already rejected by the trust-on-first-use binding above
re-presents itself under another `crv` and binds cleanly as a first contact, and
any per-`jkt` flag or rate limit is escaped by editing one header member.
`X25519` and `X448` are key-agreement keys besides, which [RFC 8037] Section 3.1
requires be rejected for signing. Vector `011-crv-substitution` is this case: the
signature is genuine, and the curve is the only thing wrong with it.

**Downgrade resistance (MUST, both bindings).** A credential carrying `cnf` is
sender-constrained and **MUST NOT** be accepted as a bearer token. A business
that receives such a credential without an accompanying valid proof over the key
whose [RFC 7638] thumbprint equals `cnf.jkt` **MUST** reject the request as
unauthenticated, **whatever `mechanism` the caller declares**, and **MUST NOT**
fall back to any other mechanism the caller also presented. A business **MUST
NOT** issue a `cnf`-bearing credential and later accept it without a proof.

This MUST is stated for both bindings because syntax alone enforces it on
neither. On REST the `Bearer` → `DPoP` scheme change makes the downgrade
visible, but a rule is still needed behind it. On MCP there is **no scheme at
all**, and the declared `mechanism` sits inside `_meta.usp.authorization`, which
is excluded from the argument digest - so without this rule an attacker holding
a leaked credential could declare `mechanism: "booking_scoped_credential"`, omit
the proof, and present it as a bearer. The entire mechanism would be bypassable
in one field.

**Verification order (MUST, business side).** A business **MUST** evaluate a
presented credential and proof in this order, because the codes returned differ
per step and reordering them leaks information about which part was wrong:

1. The credential is known and unexpired.
2. **The credential carries `cnf` ⇒ a proof is mandatory**, regardless of the
   declared `mechanism`.
3. The credential's scope matches the addressed resource.
4. The proof parses and its `typ` matches the binding in use.
5. The `alg` is one the business accepts, and is not `none`, and the header
   JWK's `crv` is the one that `alg` requires.
6. The [RFC 7638] thumbprint of the header JWK equals the recorded `cnf.jkt`
   (any `kid` is ignored).
7. The signature verifies against that header JWK.
8. `aud` is a profile URI this business publishes (MCP), or `htm` and `htu`
   match the request (REST).
9. `usp_m` equals the invoked method and `usp_p` equals the recomputed argument
   digest (MCP).
10. `ath` matches the presented credential value.
11. `iat` is within the accepted skew and `nonce` matches if one was required.
12. `jti` has not been seen; record it.

At **issuance** the credential steps and `ath` are skipped, and the thumbprint
is *recorded* rather than compared; every other step still applies.

**Replay defence (MUST).** A business **MUST** reject a proof whose `iat` is
outside a ±60-second window and **MUST** cache `jti` values for at least twice
that window. This applies to **every** privileged operation presenting a proof,
**reads included**. Read coverage matters: idempotency-key de-duplication is
only a **SHOULD**, and only on state-modifying operations
([Section 9.1.4](#914-request-signing)), so without this rule a captured proof
for `get`-style operations would replay freely against exactly the responses
that carry buyer personal data.

A business **MAY** additionally require a nonce, and a platform **MUST** support
being challenged for one. The asymmetry is deliberate: it lets a business turn
nonces on unilaterally without a flag day. A nonce shortens the `jti` window; it
does not replace `jti`.

**Credential lifetime and invalidation.** `expires_at` is REQUIRED and tracks
the **resource**, not a session: a booking made three months out still needs a
cancel path on day 89, so a business **SHOULD** set it to the end of the
resource's actionable window rather than to a short fixed interval. A business
**MUST** invalidate the credential when the resource reaches a terminal state,
and **MAY** re-issue one to the same bound key on an authenticated read, which
is how a long-lived booking survives an expiry without a new create call.

**Be precise about "revocable".** USP defines **no revocation operation** on
any binding: there is no endpoint or method by which a platform surrenders a
credential, or by which a business is asked to invalidate one early. The only
invalidation paths are expiry and terminal state, both of which are the
business's own doing. A business that needs to invalidate a credential out of
band does so through its own systems, and implementers **SHOULD NOT** plan
around a protocol revocation facility that does not exist. This is the main
reason `expires_at` is REQUIRED rather than optional - expiry is the only
bound the protocol itself guarantees.

**What is deliberately not required.** No [RFC 9421] request signing and no
`Content-Digest`; no `keys` or `signing_keys` in the platform profile; no
per-instance profiles; no published, registered, or rotated platform keys; no
authorization server, token endpoint, or client registration. A business
implementing this mechanism verifies a signature, computes a thumbprint, checks
a handful of claims, and stores a `jkt`. That short list is the point: it is
what makes the mechanism reachable for a business that would never stand up an
authorization server.

> **What this defends, and what it does not.** Binding to a key the platform
> never transmits means a credential leaked through logs, an HTTP trace, a
> TLS-terminating proxy, a misrouted response, or a business-side database
> compromise is **not usable on its own**. It does **not** defend against theft
> of the platform's local key material, or a hostile process on the platform
> host; those remain the dominant residual risk, and mitigating them is a matter
> of local file permissions or an OS keychain rather than of this protocol.

**Test vectors.** Because no implementation of this mechanism exists yet on
either binding, the normative text above would otherwise ship entirely
unvalidated - and canonicalization is the one part of it that can be wrong in a
way review will not catch. [`tests/vectors/pop/`](tests/vectors/pop) therefore
publishes worked vectors, each with the inputs, the canonical bytes, and the
expected outcome. The signed ones carry real Ed25519 signatures over published
keys, so an independent implementation can verify them rather than take them on
trust:

| Vector | What it pins down |
|---|---|
| `001-jcs-nested-buyer` | Canonicalization of nested arguments; `profile` and `idempotency_key` stay inside the digest while `authorization` is removed. |
| `002-jcs-meta-only` | Canonicalization when only `_meta` and the resource id remain. |
| `003-jcs-unicode-empty-meta` | Unicode, key ordering, and an `_meta.usp` left empty - retained as `{}`, not dropped. |
| `004-proof-issuance-no-ath` | Issuance: no credential, **no `ath`**, thumbprint recorded rather than compared. |
| `005-proof-presentation-ath-nonce` | Presentation: `ath` over the credential value, plus a challenged `nonce`. |
| `006-cross-key-replay` | **The load-bearing case.** A credential issued to one key, replayed with a valid proof signed by another. |
| `007-downgrade-cnf-without-proof` | A `cnf`-bearing credential presented with no proof and `mechanism` declared as `booking_scoped_credential`. |
| `008-replayed-jti` | A byte-identical resend, rejected on the second presentation. |
| `009-aud-mismatch` | A proof captured at one business and presented at another. |
| `010-alg-none` | `alg: none`, rejected before any signature check. |
| `011-crv-substitution` | One key's own bytes re-labelled `crv: X448`. The signature verifies; the thumbprint changes. |

Vector `006` is the one that matters most, and is worth stating plainly: its
proof **verifies correctly against its own header key**. An implementation that
checks the signature and stops will accept it. Only comparing the thumbprint
against the recorded `cnf.jkt` rejects it. That single comparison is the
difference between this mechanism and a bearer token wearing a proof.

**Signalling rejection (SHOULD):** When a business rejects a privileged request
for missing or invalid authentication, it **SHOULD** return `401 Unauthorized`
with a `WWW-Authenticate` header per [RFC 9110], and **SHOULD** name the
mechanisms it would have accepted so the caller can correct itself rather than
retry blindly. This is the same signalling [UCP] uses for unauthorized protocol
errors. Note that `signature` is not an IANA-registered authentication scheme;
a business requiring HTTP Message Signatures **SHOULD** advertise them through
its published `authorization` policy and **MAY** additionally reference them in
`WWW-Authenticate` for diagnostic purposes.

**Per-resource authorization (MUST).** Every platform-level mechanism in the
table above (HTTP Message Signatures, OAuth, API key, mTLS) answers "which
platform is calling," not "may this caller act on *this* booking." A business
that accepts only a platform-level mechanism on `get`/`update`/`cancel`/
reschedule and other PII-bearing operations authorizes **any** authenticated
platform to act on **any** booking it can identify, which is the exposure the
resource-identifier rule at the top of this section opens by warning about.

A business therefore **MUST** require a `booking_scoped_credential`, or an
equivalent per-resource check, on privileged operations addressing an existing
**booking** or **waitlist entry**. An equivalent check is one that ties the
caller to the specific resource - for example binding the booking to a buyer
identity established by identity linking
([Section 10.2.4](#1024-identity-linking)). Platform authentication alone does
not qualify, which is the whole point of the requirement.

The resource types are named deliberately rather than left as
"get/cancel/reschedule/PII", because the two other resource families need
different answers:

- **Feed subscriptions:** per-resource authorization is **RECOMMENDED**. A
  subscription carries no buyer personal data, but its identifier is still not a
  credential, so the mechanism remains available and offered.
- **Registry registrations:** per-resource authorization is **NOT REQUIRED**.
  These are authorized at platform tier against the registering platform's bound
  principal ([Section 9.2.2](#922-requestresponse-format)), since a registry
  entry has exactly one owner.

> **This requirement is a breaking change.** It was a **SHOULD** in USP
> `2026-02-21`, deferred there while the credential's issuance format was
> unspecified. That format is now specified in this section, so the deferral has
> expired. Changing an authorization requirement is not a clarification, and a
> business conformant under `2026-02-21` may be non-conformant under this
> version without changing a line of its own code - which is why this release
> carries a version bump rather than shipping the change quietly under the old
> one.

> **Why not simply require OAuth Bearer everywhere, or simply follow UCP's
> optional guidance?** Mandating only a pre-established mechanism assumes a
> small, enumerable set of platform identities: true for large AI assistants,
> false for "bring your own agent" deployments where each consumer runs their
> own agent instance and pre-registering every instance does not scale.
> Leaving authentication fully optional, as UCP's baseline does, would leave
> privileged scheduling mutations and buyer PII open to anyone who can observe
> an identifier. The mechanism menu above, anchored by the mechanism-agnostic
> identity-binding MUST, is the minimal floor that covers both the
> few-large-platforms population and the many-personal-agents population
> without naming a single mechanism as the only lawful one.
>
> Because the requirement is expressed as a business-declared, versioned
> `authorization` policy rather than as spec prose naming one mandatory
> mechanism, it composes with however [UCP]'s own posture evolves: [UCP]
> already permits businesses to "enforce additional rules based on
> established trust, observed behavior, or operational requirements" beyond
> its optional baseline, and already recognizes HTTP Message Signatures as its
> own permissionless mechanism. If UCP later formalizes a similar
> permissionless-first or scoped-credential pattern at the protocol level,
> USP's `authorization` object can adopt it directly without a spec rewrite;
> if it does not, USP's floor stands on its own without contradicting current
> UCP guidance.

### 10.2 Security Infrastructure for Standalone Mode

> *This subsection is not relevant for UCP-Native deployments. UCP-Native
implementations inherit security infrastructure from UCP.*

#### 10.2.1 Transport Security

All USP endpoints **MUST** be served over HTTPS using TLS 1.2 [RFC 5246] or
later. Implementations **SHOULD** support TLS 1.3 [RFC 8446]. Plaintext HTTP
connections **MUST** be rejected.

#### 10.2.2 Rate Limiting

Businesses **SHOULD** implement rate limiting on all endpoints and **MUST**
return `429 Too Many Requests` with a `Retry-After` header when limits are
exceeded. Businesses **SHOULD** use the `RateLimit-*` headers defined
in [draft-ietf-httpapi-ratelimit-headers] to communicate rate limit status.

Recommended limits:

- Catalog and feed endpoints: 100 requests/minute per platform
- Availability queries: 60 requests/minute per platform
- Hold operations: 30 requests/minute per platform per buyer
- Booking operations: 20 requests/minute per platform per buyer

#### 10.2.3 Authentication and Authorization

The mechanism-agnostic requirement (privileged operations **MUST** be
authenticated, public operations **MAY** remain anonymous, and every request
**MUST** bind to a fetchable platform profile) is defined once, for both
deployment modes, in
[Section 10.1.6](#1016-platform-authentication-for-privileged-operations).
This subsection covers Standalone-Mode-specific mechanics for the
pre-established mechanisms in that section's mechanism table; it does not
re-narrow that table to OAuth alone.

For platforms using a pre-established mechanism in Standalone Mode:

- **OAuth 2.0 Bearer tokens [RFC 6749]/[RFC 6750]:** the **RECOMMENDED**
  pre-established mechanism. Businesses implementing it **MUST** support the
  `client_credentials` grant for platform-to-business (non-buyer-scoped)
  authentication, and **SHOULD** support DPoP [RFC 9449] for proof-of-possession
  where additional security is required. Tokens are transmitted via the
  `Authorization: Bearer <token>` header. This DPoP sentence hardens an
  *already-issued* OAuth token and is Standalone-Mode-only. It is **not** the
  definition of the permissionless `platform_key_pop` mechanism, which is
  specified for both deployment modes in
  [Section 10.1.6](#1016-platform-authentication-for-privileged-operations);
  the two are distinct, and a deployment implementing both **SHOULD** use one
  key for both.
- **API keys:** for simpler integrations with a small number of known
  platforms. Keys **SHOULD** be rotated periodically and are transmitted via
  the `Authorization: Bearer <key>` header.
- **Mutual TLS (mTLS):** for high-security environments requiring
  certificate-based authentication.

Businesses **MUST NOT** treat this list as the only accepted mechanisms for
privileged operations; see
[Section 10.1.6](#1016-platform-authentication-for-privileged-operations) for
HTTP Message Signatures and booking-scoped credentials, neither of which
requires pre-establishing a relationship with every calling platform, and both
of which **SHOULD** be offered alongside whichever pre-established mechanism
above a business chooses.

#### 10.2.4 Identity Linking

For bookings tied to user accounts (e.g., loyalty programs, member pricing,
returning client history), platforms need a way to authenticate as a specific
buyer at a business. USP uses OAuth 2.0 authorization code flow [RFC 6749] to
establish a scoped, revocable relationship.

**OAuth Server Metadata Discovery:** Businesses **MUST** publish OAuth 2.0
Authorization Server Metadata per [RFC 8414] at
`/.well-known/oauth-authorization-server`. Platforms **MUST** discover
authorization and token endpoints via this metadata document. If RFC 8414
discovery returns `404 Not Found`, platforms **MAY** fall back to
`/.well-known/openid-configuration`. Platforms **MUST** perform an exact string
comparison between the `issuer` value in the metadata and the configured issuer
per [RFC 8414 §3.3].

**Account Creation:** Businesses **MUST** provide an account creation flow
during the authorization step for buyers who do not have an existing account.
The authorization endpoint **MUST** support both login and registration.

**Authorization Code Protection:** Platforms **MUST** implement Proof Key for
Code Exchange (PKCE) [RFC 7636] using the `S256` code challenge method to
prevent authorization code interception attacks. Businesses **MUST** enforce
PKCE validation at the token endpoint for all authorization code exchanges and
**MUST** reject an exchange whose `code_verifier` is missing or does not match
the `code_challenge` from the authorization request.

**Issuer Identification:** Businesses **MUST** return the `iss` response
parameter in the authorization response per [RFC 9207], matching the `issuer`
value published in their authorization server metadata. Platforms **MUST**
validate the returned `iss` against the discovered issuer and **MUST** abort the
linking process on mismatch, to prevent Mix-Up Attacks.

**Linking Flow:**

1. **Authorization Request:** Platform redirects the buyer to the business's
   authorization endpoint with `scope=usp:booking usp:history`,
   `code_challenge`, and `code_challenge_method=S256`. Platforms
   **SHOULD** include a unique, unguessable `state` parameter to prevent
   Cross-Site Request Forgery (CSRF) per [RFC 6749 §10.12].
2. **Buyer Consent:** The buyer authenticates at the business and grants the
   requested scopes.
3. **Token Exchange:** The business returns an authorization code together with
   the `iss` response parameter. The platform exchanges the code for an
   `access_token` and `refresh_token`, including the `code_verifier` that
   corresponds to the `code_challenge` sent in step 1. Platforms **MUST**
   authenticate to the token endpoint using `client_id` and `client_secret` via
   HTTP Basic Authentication [RFC 7617].
4. **Authenticated Requests:** The platform includes the `access_token` in
   subsequent USP requests via the `Authorization: Bearer <token>` header.

**Scopes:**

| Scope             | Description                                                       |
|-------------------|-------------------------------------------------------------------|
| `usp:booking`     | Create, view, and manage bookings on behalf of the linked buyer   |
| `usp:history`     | View the buyer's booking history at this business                 |
| `usp:preferences` | Access the buyer's saved preferences (preferred resources, times) |
| `usp:loyalty`     | Access loyalty/rewards information for the linked buyer           |

Businesses **MAY** define additional custom scopes using their vendor namespace.

> **UCP scope mapping:** In UCP-Native mode, USP scopes map to UCP's
> reverse-DNS convention. Businesses **MAY** use resource-oriented naming (e.g.,
> `dev.usp-protocol.scheduling.scopes.booking`) alongside or instead of the `usp:` prefix
> scopes.

**Token Revocation:** Buyers **MUST** be able to revoke linked access at any
time per [RFC 7009]. Revoking a `refresh_token` **MUST** also revoke all
associated `access_token`s. Businesses **SHOULD** recursively revoke all tokens
in the grant chain.

**Security Event Signaling:** Platforms and businesses **SHOULD** support
[OpenID RISC Profile 1.0](https://openid.net/specs/openid-risc-1_0-final.html)
to handle asynchronous account updates, unlinking events, and cross-account
protection.

---

## 11. Extensions

Extensions are optional capabilities that build on the core scheduling
functionality defined in Sections 3-5 and the infrastructure in Sections 9-10.
Each extension uses the `extends` field to declare which base capability it
augments. Extensions may be **business-scoped** (declared by the business,
consumed by platforms) or **platform-scoped** (declared and implemented
entirely by the platform).

Extensions are not required for a conforming USP implementation. Implementers *
*SHOULD** add extensions based on the needs of their service verticals and buyer
expectations. Future extensions (e.g., loyalty programs, recurring bookings)
would be added in this section.

### 11.1 Waitlist Extension

**Capability:** `dev.usp-protocol.services.waitlist` (extends `dev.usp-protocol.services.bookings`)

The waitlist extension enables buyers to join a queue when their desired time
slot is fully booked. When a spot opens (due to cancellation or reschedule), the
business offers it to the next eligible waitlisted buyer.

#### 11.1.1 WaitlistEntry Schema

> **JSON Schema:** [/$defs/WaitlistEntry](schemas/waitlist.json)

The waitlist entry tracks a buyer's position and preferences.

| Field              | Type            | Required | Description                                                                                                       |
|--------------------|-----------------|----------|-------------------------------------------------------------------------------------------------------------------|
| `id`               | string          | **Yes**  | Unique waitlist entry identifier.                                                                                 |
| `service_id`       | string          | **Yes**  | The service the buyer is waitlisted for.                                                                          |
| `buyer`            | Buyer           | **Yes**  | The buyer requesting the slot.                                                                                    |
| `preferred_slots`  | Array\[object\] | No       | `{start_date, end_date, time_of_day}` - preferred time windows. If omitted, the buyer accepts any available slot. |
| `status`           | string          | **Yes**  | Current waitlist status. See [Section 11.1.2](#1112-waitlist-lifecycle).                                          |
| `position`         | integer         | **Yes**  | Current position in the waitlist queue (1-based).                                                                 |
| `offered_slot`     | object          | No       | `{slot_id, start, end}` - the slot being offered to this buyer. Present when `status` is `offered`.               |
| `offer_expires_at` | string          | No       | RFC 3339 expiration time for the current offer. Present when `status` is `offered`.                               |
| `created_at`       | string          | **Yes**  | RFC 3339 timestamp of when the entry was created.                                                                 |
| `revision`         | string          | No       | Opaque concurrency token for the entry's current state ([Section 5.6](#56-conditional-writes-and-concurrency)). |

#### 11.1.2 Waitlist Lifecycle

```
  waiting ──────► offered ──────► accepted ──────► (booking created)
    │               │
    │               ▼
    │            expired / declined ──► waiting (re-queued) or removed
    ▼
  removed (buyer left)
```

#### 11.1.3 Operations

> **OpenAPI:** [`openapi/usp-rest.json`](openapi/usp-rest.json) (paths `/waitlist*`). **OpenRPC:** [`openrpc/usp-mcp.json`](openrpc/usp-mcp.json) (methods `usp_waitlist_*`).

All waitlist responses use the standard USP response envelope, which includes the `messages[]` array for communicating error codes and contextual information (see [Section 9.4](#94-error-code-mapping)). Waitlist-specific error codes are defined in [Section 11.1.6](#1116-error-codes).

| Operation      | Method   | Path                           | MCP Method             | Description                          |
|----------------|----------|--------------------------------|------------------------|--------------------------------------|
| Join Waitlist  | `POST`   | `/waitlist`                    | `usp_waitlist_join`    | Join the waitlist for a service/slot |
| List Entries   | `POST`   | `/waitlist/list`               | `usp_waitlist_list`    | List waitlist entries with filtering |
| Get Entry      | `GET`    | `/waitlist/{entry_id}`         | `usp_waitlist_get`     | Get waitlist entry status            |
| Leave Waitlist | `DELETE` | `/waitlist/{entry_id}`         | `usp_waitlist_leave`   | Leave the waitlist                   |
| Accept Offer   | `POST`   | `/waitlist/{entry_id}/accept`  | `usp_waitlist_accept`  | Accept an offered slot               |
| Decline Offer  | `POST`   | `/waitlist/{entry_id}/decline` | `usp_waitlist_decline` | Decline an offered slot              |

**Join Waitlist** — `POST /waitlist`

Request body:

| Field             | Type            | Required | Description                                                                                           |
|-------------------|-----------------|----------|-------------------------------------------------------------------------------------------------------|
| `service_id`      | string          | **Yes**  | The service to join the waitlist for.                                                                 |
| `buyer`           | Buyer           | **Yes**  | The buyer requesting the slot.                                                                        |
| `slot_id`         | string          | No       | Specific slot to waitlist for, if applicable.                                                         |
| `preferred_slots` | Array\[object\] | No       | `{start_date, end_date, time_of_day}` — preferred time windows. If omitted, the buyer accepts any available slot. |

Response (HTTP 201): `{ entry: WaitlistEntry, messages? }`

**List Entries** — `POST /waitlist/list`

Request body:

| Field        | Type   | Required | Description                                                                                     |
|--------------|--------|----------|-------------------------------------------------------------------------------------------------|
| `service_id` | string | No       | Filter entries by service. If omitted, entries for all services are returned.                    |
| `status`     | string | No       | Filter by waitlist status (e.g., `waiting`, `offered`).                                         |
| `pagination` | object | No       | `{cursor?, limit?}` — cursor-based pagination. Default `limit` is implementation-defined.       |

Response (HTTP 200): `{ entries: WaitlistEntry[], pagination: { next_cursor?, total? }, messages? }`

**Get Entry** — `GET /waitlist/{entry_id}`

No request body. Response (HTTP 200): `{ entry: WaitlistEntry, messages? }`

**Leave Waitlist** — `DELETE /waitlist/{entry_id}`

No request body. Response (HTTP 200): USP envelope only `{ messages? }`.

**Accept Offer** — `POST /waitlist/{entry_id}/accept`

Accepting an offer **MUST** atomically create a booking for the offered slot. The response includes both the updated waitlist entry (status: `accepted`) and the newly created booking object. The `booking.id` field is always present in the response. For paid services, the booking's `actions` array will contain a `payment` action (see [Section 5.3](#53-operations) and [Section 8.5](#85-payment-integration)), which the platform processes via the normal payment flow.

Request body:

| Field     | Type   | Required | Description                                          |
|-----------|--------|----------|------------------------------------------------------|
| `hold_id` | string | No       | Hold ID for the offered slot, if the slot was held.  |

Response (HTTP 200): `{ entry: WaitlistEntry, booking: Booking, messages? }`

**Decline Offer** — `POST /waitlist/{entry_id}/decline`

No request body. The entry is either re-queued (status returns to `waiting`) or removed, at the business's discretion. Response (HTTP 200): `{ entry: WaitlistEntry, messages? }`

#### 11.1.4 Cancellation Fee Waiver

When a waitlisted buyer accepts an offered slot for a paid service that requires
cancellation of their existing booking, the business **SHOULD** waive the
cancellation fee for the original booking.

#### 11.1.5 Webhooks

> **JSON Schema:** [`schemas/webhook_event.json`](schemas/webhook_event.json) (`$defs/WaitlistEvent`). OpenAPI: [`openapi/usp-rest.json`](openapi/usp-rest.json) `webhooks.waitlistEvent`.

Businesses **SHOULD** notify platforms of waitlist state changes via webhooks.
Waitlist webhooks ride on the same webhook infrastructure (RFC 9421 signing,
`keys` / transition `signing_keys`, verification flow) defined in [Section 10.1.1](#1011-webhook-security).

| Event                       | Trigger                                                    |
|-----------------------------|------------------------------------------------------------|
| `waitlist.spot_offered`     | A spot opened and was offered to the next waitlisted buyer |
| `waitlist.converted`        | A waitlist entry was converted to a booking                |
| `waitlist.expired`          | An offer expired without acceptance                        |
| `waitlist.position_changed` | A buyer's position in the waitlist changed                 |

**Webhook payload schema:**

| Field          | Type    | Required | Description                                                                                                                                                                                                               |
|----------------|---------|----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `event`        | string  | **Yes**  | Event type (e.g., `waitlist.spot_offered`, `waitlist.position_changed`).                                                                                                                                                 |
| `event_id`     | string  | **Yes**  | Unique event identifier. Platforms **MUST** use this for idempotent processing ([Section 9.2.3](#923-webhook-notifications)).                                                                                             |
| `entry_id`     | string  | **Yes**  | The waitlist entry this event relates to.                                                                                                                                                                                 |
| `service_id`   | string  | **Yes**  | The service the waitlist entry is for.                                                                                                                                                                                    |
| `timestamp`    | string  | **Yes**  | RFC 3339 timestamp of when the event occurred.                                                                                                                                                                            |
| `data`         | object  | No       | Full waitlist entry object (same schema as [Section 11.1.1](#1111-waitlistentry-schema)). **SHOULD** be included for `spot_offered`, `converted`, `expired`, and `position_changed` events unless the platform can rely on `entry_id` alone. |

```json
{
  "event": "waitlist.spot_offered",
  "event_id": "evt_wl_001",
  "entry_id": "wl_ent_abc123",
  "service_id": "svc_haircut_001",
  "timestamp": "2026-03-15T10:00:00Z",
  "data": {
    "id": "wl_ent_abc123",
    "service_id": "svc_haircut_001",
    "buyer": {
      "first_name": "Bob",
      "last_name": "Smith",
      "email": "bob@example.com"
    },
    "status": "offered",
    "position": 1,
    "offered_slot": {
      "slot_id": "slot_20260316_1500",
      "start": "2026-03-16T15:00:00-04:00",
      "end": "2026-03-16T16:00:00-04:00"
    },
    "offer_expires_at": "2026-03-15T11:00:00Z",
    "created_at": "2026-03-14T18:00:00Z"
  }
}
```

#### 11.1.6 Error Codes

Waitlist operations use the standard `messages[]` response envelope defined in
[Section 9.4](#94-error-code-mapping) to communicate error codes and contextual
information. These codes are registered here rather than in
[Section 9.4.2](#942-business-outcome-codes) because they require the
`dev.usp-protocol.services.waitlist` capability; a business that does not
advertise the extension **MUST NOT** emit them.

| USP Error Code           | Description                                             | Applicable Operations          | Severity      |
|--------------------------|---------------------------------------------------------|--------------------------------|---------------|
| `waitlist_full`          | The waitlist has reached its maximum capacity            | Join Waitlist                  | `recoverable` |
| `offer_expired`          | The offered slot's acceptance window has passed          | Accept Offer                   | `recoverable` |
| `offer_already_accepted` | The offer has already been accepted by another entry     | Accept Offer                   | `recoverable` |

These error codes are returned as entries in the `messages[]` array with
`type: "error"` and the appropriate `severity`. They follow the same structure
as all USP business outcome errors (HTTP 200 with `messages[]`).

**Unknown entry IDs.** `GET`, `DELETE` and the accept/decline operations all
address the entry through the request path, so an unknown `entry_id` is a
missing addressed resource, not a business outcome. Businesses **MUST** return
`404 Not Found` with a Problem Details body whose `type` is
`https://usp-protocol.dev/errors/entry-not-found`, per the missing-resource
rule in [Section 9.4.1](#941-choosing-the-error-family). Earlier drafts listed
`entry_not_found` as an HTTP 200 business outcome; that contradicted the rule
and made a missing entry indistinguishable from a successful read.

---

### 11.2 Buyer Calendar Free/Busy Extension

**Capability:** `dev.usp-protocol.platform.calendar_freebusy` (extends
`dev.usp-protocol.services.availability`)

This platform-scoped extension enables platforms to access a buyer's calendar
for free/busy information only, then cross-reference that data with business
availability to suggest only mutually free times. The business is not involved
in this flow and does not receive the buyer's calendar data.

Platforms **MAY** implement this extension. It is entirely platform-side — no
business implementation is required.

#### 11.2.1 Overview

When a buyer connects their calendar, the platform obtains an OAuth token scoped
to free/busy access only. The platform uses this token to retrieve opaque busy
blocks — `[{start, end}]` pairs with no event details — and filters the
business's available slots against them. This ensures the buyer is only
presented with times that work for both parties.

The extension is provider-agnostic. The following table lists well-known
calendar providers and their free/busy-only access mechanisms (informative):

| Provider ID   | Calendar Service                  | OAuth Scope / Access Method                                          |
|---------------|-----------------------------------|----------------------------------------------------------------------|
| `google`      | Google Calendar                   | `https://www.googleapis.com/auth/calendar.freebusy` (REST)           |
| `microsoft`   | Microsoft Outlook / Exchange      | `Calendars.ReadBasic` (Microsoft Graph)                              |
| `apple`       | Apple iCloud Calendar             | CalDAV `VFREEBUSY` query ([RFC 4791] REPORT method)                  |

Platforms **MAY** support additional providers using vendor-prefixed identifiers
(e.g., `com.fastmail.calendar`).

> **Future extension:** A future version of USP **MAY** extend this capability
> to allow platforms to pass opaque busy blocks to the business in
> `POST /availability/query`, enabling server-side pre-filtering. This would be
> a non-breaking change (new optional field) under the versioning rules in
> [Section 8.4](#84-versioning).

#### 11.2.2 Proactive Agent Use Cases

Buyer calendar access is particularly valuable for AI agents that orchestrate
scheduling proactively. The following table summarizes key use cases enabled by
this extension:

**Buyer-initiated scenarios:**

| #  | Use Case                                  | Agent Scenario                                                            | How Calendar Free/Busy Helps                                                                                                                                                          |
|----|-------------------------------------------|---------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1  | **Conflict-aware slot presentation**      | "Book me a haircut next Tuesday."                                         | The agent filters business slots against the buyer's busy blocks and only presents times the buyer is actually free — no back-and-forth to reject conflicting options.                |
| 2  | **Multi-service coordination**            | "Schedule a dentist appointment and a haircut on the same day."           | The agent books the first service, then queries the second business with the buyer's updated calendar (now including the first booking) to find a non-overlapping slot.               |
| 3  | **Smart rescheduling suggestions**        | "I need to move my Thursday appointment."                                 | The agent knows the buyer's free windows around the original time and can suggest concrete alternatives ("You're free Wednesday 2-4pm and Friday 10am-12pm") in the first message.    |
| 4  | **Travel-time-aware scheduling**          | Buyer has a meeting across town at 2pm, wants to book a nearby lunch.     | The agent sees the 2pm busy block and its location context (if available from surrounding schedule density) and suggests booking the lunch with enough buffer for travel.              |
| 5  | **Availability-first business discovery** | "Find me a yoga class this week."                                         | The agent cross-references the buyer's free windows with multiple businesses' availability hints, ranking results by mutual availability rather than just proximity or ratings.        |
| 6  | **Recurring availability pattern matching** | "Book me a weekly personal training session."                           | The agent analyzes the buyer's recurring free windows across multiple weeks to suggest a consistent time slot that avoids calendar conflicts long-term.                                |
| 7  | **Group scheduling**                      | "Find a time for me and two friends to book an escape room."              | When multiple buyers have linked calendars, the agent intersects all participants' busy blocks with the business's availability to find times that work for everyone.                 |

**Business-initiated scenarios (reactive via webhooks):**

These use cases combine calendar free/busy access with USP webhooks
([Section 5.4](#54-webhooks)) and the waitlist extension
([Section 11.1](#111-waitlist-extension)) to enable autonomous agent responses
to business-side events:

| #  | Use Case                                       | Trigger                                                                       | How Calendar Free/Busy Helps                                                                                                                                                                                                   |
|----|-------------------------------------------------|-------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 8  | **Calendar-aware waitlist acceptance**          | `waitlist.spot_offered` webhook — a spot opens for a waitlisted buyer.        | The agent checks the buyer's calendar against the offered slot. If the buyer is free, the agent auto-accepts before the offer expires. If the buyer has a conflict, the agent declines immediately so the next person is offered. |
| 9  | **Proactive rebooking on business cancellation**| `booking.canceled` webhook — the business cancels (e.g., provider is sick).   | The agent immediately queries the buyer's calendar and the business's (or alternative businesses') availability to suggest replacement times that fit, without waiting for the buyer to initiate.                               |
| 10 | **Smart reschedule on business-initiated move** | `booking.rescheduled` webhook — the business moves the appointment.           | The agent checks whether the new time conflicts with the buyer's calendar. If it does, the agent proactively negotiates an alternative with the business on the buyer's behalf.                                                |
| 11 | **Waitlist priority optimization**              | `waitlist.position_changed` webhook — buyer moves up in the queue.            | As the buyer nears the front, the agent pre-fetches their calendar for the likely offer window. When the offer arrives, the agent can respond instantly rather than fetching calendar data under time pressure (offers have TTL). |

#### 11.2.3 BusyBlock and BuyerFreeBusy Schemas

> **JSON Schema:** [/$defs/BusyBlock](schemas/calendar_freebusy.json) · [/$defs/BuyerFreeBusy](schemas/calendar_freebusy.json)

**BusyBlock** — an opaque busy time block from the buyer's calendar:

| Field   | Type   | Required | Description                       |
|---------|--------|----------|-----------------------------------|
| `start` | string | **Yes**  | RFC 3339 start of the busy period |
| `end`   | string | **Yes**  | RFC 3339 end of the busy period   |

`BusyBlock` uses `additionalProperties: false` to enforce that no event details
(titles, descriptions, attendees, locations) can be included.

**BuyerFreeBusy** — aggregated free/busy data for a buyer:

| Field         | Type              | Required | Description                                                                                                            |
|---------------|-------------------|----------|------------------------------------------------------------------------------------------------------------------------|
| `buyer_ref`   | string            | **Yes**  | Opaque platform-generated buyer correlation ID. **MUST NOT** contain personally identifiable information.              |
| `timezone`    | string            | **Yes**  | IANA timezone identifier for the buyer.                                                                                |
| `queried_at`  | string            | **Yes**  | RFC 3339 timestamp of when the free/busy data was fetched. Used as a freshness indicator.                              |
| `busy_blocks` | Array\[BusyBlock\]| **Yes**  | Busy time blocks merged across all connected calendar providers. Empty array means no conflicts in the queried range.  |

All times in `BusyBlock` **MUST** use RFC 3339 with explicit UTC offsets to
ensure correct cross-timezone handling when the buyer and business are in
different timezones.

#### 11.2.4 Platform Capability Advertisement

Platforms advertise this capability in their platform profile (see
[Section 8.2.3](#823-platform-profile)):

```json
{
  "usp": {
    "version": "2026-08-20",
    "capabilities": {
      "dev.usp-protocol.services.catalog": [{ "version": "2026-08-20" }],
      "dev.usp-protocol.services.availability": [{ "version": "2026-08-20" }],
      "dev.usp-protocol.platform.calendar_freebusy": [
        {
          "version": "2026-08-20",
          "extends": "dev.usp-protocol.services.availability",
          "supported_providers": ["google", "microsoft", "apple"]
        }
      ]
    }
  }
}
```

The `supported_providers` field is an informational array listing the calendar
providers the platform supports. It is not required for protocol correctness.

#### 11.2.5 Buyer Consent and Token Management

Platforms **MUST** obtain explicit buyer consent before accessing calendar
free/busy data. The consent and token management requirements are:

| Requirement | Level        | Description                                                                                                                          |
|-------------|--------------|--------------------------------------------------------------------------------------------------------------------------------------|
| Consent     | **MUST**     | Obtain explicit buyer consent before accessing calendar free/busy data.                                                              |
| Scope       | **MUST**     | Use the narrowest available OAuth scope for each provider (e.g., `calendar.freebusy` for Google, **not** `calendar.readonly`).       |
| No details  | **MUST NOT** | Access, store, or transmit event details (titles, descriptions, attendees, locations). Only `{start, end}` pairs.                    |
| Encryption  | **MUST**     | Store refresh tokens server-side, encrypted at rest. Tokens **MUST NOT** be exposed to client-side code.                             |
| Revocation  | **MUST**     | Allow the buyer to revoke calendar access at any time. Revocation **MUST** invalidate stored tokens promptly.                        |
| Re-consent  | **SHOULD**   | Re-verify buyer consent periodically (RECOMMENDED: every 90 days).                                                                   |
| Audit       | **SHOULD**   | Maintain an audit log of calendar access (timestamp, buyer_ref, provider, date range queried).                                        |

The OAuth flow for connecting a buyer's calendar is between the platform and
the calendar provider — it follows standard OAuth 2.0 Authorization Code flow
([RFC 6749]) and is outside the scope of USP protocol exchanges. The flow is
analogous to the identity linking flow described in
[Section 10.2.4](#1024-identity-linking), but scoped to the calendar provider
rather than the business.

#### 11.2.6 Integration with Availability Query

The platform cross-references buyer free/busy data with business availability
entirely on the platform side. The recommended pattern is:

1. Platform obtains the buyer's busy blocks from the calendar provider.
2. Platform queries business availability via `POST /availability/query`.
3. Platform filters business slots against the buyer's busy blocks.
4. Platform presents only mutually available slots to the buyer.

**No changes to `POST /availability/query` are required.** The business
endpoint remains unchanged. Filtering happens entirely on the platform side.

Platforms **MUST NOT** send the buyer's free/busy data to the business. The
buyer's calendar data never leaves the platform. This is a firm privacy
boundary.

**Filtering algorithm (informative):**

```
for each slot in business_slots:
    is_conflicting = false
    for each block in buyer_busy_blocks:
        if slot.start < block.end AND slot.end > block.start:
            is_conflicting = true
            break
    if not is_conflicting:
        include slot in filtered_results
```

Platforms **MAY** apply more sophisticated logic, such as adding buffer time
around busy blocks or weighting partially-overlapping slots lower rather than
excluding them entirely.

#### 11.2.7 Sequence Diagram

```mermaid
sequenceDiagram
    participant Bu as Buyer
    participant P as Platform / Agent
    participant CP as Calendar Provider
    participant B as Business

    rect rgb(255, 243, 224)
    Note over Bu,CP: One-time: Calendar Linking (OAuth 2.0)
    Bu->>P: "Connect my calendar"
    P->>CP: OAuth authorize (scope: freebusy only)
    Bu->>CP: Grant consent
    CP-->>P: Authorization code
    P->>CP: Exchange for tokens
    CP-->>P: access_token + refresh_token
    Note over P: Store refresh_token encrypted, server-side
    end

    rect rgb(230, 245, 255)
    Note over Bu,B: Scheduling Flow
    Bu->>P: "Book a haircut for next Tuesday"
    P->>CP: Query free/busy (next Tuesday)
    CP-->>P: Busy blocks [{10:00-11:00}, {14:00-15:00}]
    P->>B: POST /availability/query (next Tuesday)
    B-->>P: Available slots [09:00, 10:00, 11:00, 13:00, 14:00, 15:00]
    Note over P: Filter: remove 10:00 (conflicts 10-11)<br/>remove 14:00 (conflicts 14-15)
    P->>Bu: "You're free at 09:00, 11:00, 13:00, and 15:00"
    end
```

#### 11.2.8 Caching

Buyer calendar data changes frequently. Platforms **SHOULD** apply short cache
TTLs:

| Query Range        | Recommended TTL | Rationale                                    |
|--------------------|-----------------|----------------------------------------------|
| Same-day queries   | 5 minutes       | Buyer's schedule may change on short notice  |
| Future dates (1d+) | 30 minutes      | Longer horizon tolerates slightly stale data |

Platforms **SHOULD** re-fetch free/busy data before committing to a hold or
booking to minimize the risk of conflicts arising from stale cached data.

#### 11.2.9 Security and Privacy

| Requirement                        | Level          | Description                                                                                                   |
|------------------------------------|----------------|---------------------------------------------------------------------------------------------------------------|
| Narrowest OAuth scope              | **MUST**       | Use free/busy-only scopes. Never request full calendar read access for this feature.                          |
| No event details                   | **MUST NOT**   | Store, transmit, or log event details (titles, descriptions, attendees, locations).                           |
| Token encryption                   | **MUST**       | Encrypt stored refresh tokens at rest.                                                                        |
| Buyer revocation                   | **MUST**       | Support buyer-initiated revocation of calendar access at any time.                                            |
| No sharing with business           | **MUST NOT**   | Send buyer free/busy data to the business or any third party.                                                 |
| Short-lived access tokens          | **SHOULD**     | Use short-lived access tokens and refresh as needed.                                                          |
| Audit logging                      | **SHOULD**     | Log calendar access events (timestamp, buyer\_ref, provider, date range).                                     |
| Data minimization                  | **MUST**       | Comply with GDPR / CCPA data minimization principles. Only store what is necessary for the free/busy feature. |

---

### 11.3 Pay-at-Service Settlement Extension

**Capability:** `dev.usp-protocol.services.pay_at_service` (extends
`dev.ucp.shopping.checkout`)

#### 11.3.1 Purpose

UCP's payment terms extension `dev.ucp.common.payment.terms` already expresses
an obligation that falls due after checkout completes. It models a term as a
list of schedules, each one payment with an amount, a timing class, an optional
`due_at`, and a buyer-facing description, and it carries the accepted term onto
the order so the outstanding amount remains machine-readable.

What it assumes is that an instrument will eventually be charged. UCP requires
the instrument funding a term to be capable of every schedule on that term, and
forbids a business from advertising one that is not. That assumption holds for
trade credit and installments. It does not hold for the ordinary case in local
time-based services, where the buyer books now and pays cash or taps a terminal
at the counter. There the obligation is real, it is disclosed at checkout, and
it is discharged by a channel the protocol does not model at all.

This extension adds exactly one thing: a declaration that a named payment term
is settled outside UCP. That declaration is what lets a business offer the term
with no payment handler, and lets a platform complete the checkout with no
instrument, without either side inferring it from the absence of something.

**When it is needed.** Only when a pay-at-service booking goes through a UCP
checkout. `at_service` also has a direct path that uses no checkout at all
([Section 7.6.1](#761-payment-timings-other-than-at_booking)), and a business
whose services are all free or all `at_service` should prefer it. The checkout
path exists for the cases the direct path cannot serve: a mixed cart where a
charged line item and a pay-at-service booking settle together, and any business
that wants the obligation recorded on a UCP order rather than implied by a
catalog price.

Everything else comes from UCP. The amount, the due time, and the buyer-facing
statement of the obligation are the payment term's; this extension does not
restate them, so they cannot drift.

**Out of scope.**

- **Amounts not determinable at checkout.** A tip, an add-on chosen in the
  chair, or a consultation that runs long are order adjustments, not schedules.
  A schedule states an amount known at checkout.
- **Payment execution and proof.** The business records that it collected the
  money by whatever means it already uses. This extension defines no capture,
  no confirmation call, and no receipt. A platform **MUST NOT** infer that an
  offline obligation can be inspected, settled, or cancelled through USP.
- **Enforcement.** Nothing here makes a buyer pay. A buyer who does not show is
  a `no_show` ([Section 5.1](#51-booking-status-lifecycle)), handled by the
  business's cancellation and no-show policy.

#### 11.3.2 Capability Declaration

A business offering `at_service` in UCP-Native Mode **MUST** declare both this
capability and the UCP payment terms extension it builds on. Declaring
`pay_at_service` without `dev.ucp.common.payment.terms` is malformed: there
would be no term for `settlement` to name.

```json
{
  "dev.ucp.common.payment.terms": [
    {
      "version": "2026-08-25",
      "extends": ["dev.ucp.shopping.checkout", "dev.ucp.shopping.order"],
      "spec": "https://ucp.dev/latest/specification/payment/extensions/terms/",
      "schema": "https://ucp.dev/2026-08-25/schemas/common/payment_terms.json"
    }
  ],
  "dev.usp-protocol.services.pay_at_service": [
    {
      "version": "2026-08-20",
      "extends": "dev.ucp.shopping.checkout",
      "spec": "https://usp-protocol.dev/specification#pay-at-service-settlement-extension",
      "schema": "https://usp-protocol.dev/schemas/services/pay_at_service.json"
    }
  ]
}
```

A platform that does not recognize this capability still behaves correctly on a
checkout that uses it, because UCP already defines an unrecognized timing class
as *not due at completion*. Such a platform reads the schedule description,
presents what is owed and when, and declines to complete only because it cannot
supply an instrument. It never concludes that the payment was taken.

#### 11.3.3 Settlement Declaration

> **JSON Schema:** [/$defs/OfflineSettlement](schemas/pay_at_service.json)

`settlement` is a member of the checkout root, a sibling of `payment` rather
than a member of it, because it does not describe a payment being taken.

| Field              | Type            | Required | Description                                                                                                                     |
|--------------------|-----------------|----------|---------------------------------------------------------------------------------------------------------------------------------|
| `mode`             | string          | **Yes**  | Fixed value `offline`. A single-valued enum rather than a boolean, so a later revision can add settlement channels without a breaking change and an unrecognized value fails closed instead of reading as false. |
| `term_id`          | string          | **Yes**  | The `payment.terms[].id` this declaration applies to.                                                                            |
| `accepted_methods` | Array\[string\] | No       | Display-only hint about what the business accepts in person, over an open vocabulary (e.g. `cash`, `card_in_person`). Informative only. |

#### 11.3.4 Pay-at-Service Term

> **JSON Schema:** [/$defs/PayAtServiceTerm](schemas/pay_at_service.json)

| Field       | Type                     | Required | Description                                                                                             |
|-------------|--------------------------|----------|-----------------------------------------------------------------------------------------------------------|
| `id`        | string                   | **Yes**  | Unique within the checkout. Referenced by `payment.selected_term_id` and by `settlement.term_id`.       |
| `title`     | string                   | **Yes**  | Short buyer-facing label, for example `Pay at your appointment`.                                        |
| `schedules` | Array\[AtServiceSchedule\] | **Yes**  | One or more payments, all falling due at the service.                                                   |

> **JSON Schema:** [/$defs/AtServiceSchedule](schemas/pay_at_service.json)

| Field         | Type    | Required | Description                                                                                                                           |
|---------------|---------|----------|-----------------------------------------------------------------------------------------------------------------------------------------|
| `id`          | string  | **Yes**  | Unique within its term.                                                                                                               |
| `type`        | string  | **Yes**  | Fixed value `at_service`. A concrete value registered in the open timing vocabulary UCP defines. Not `immediate`, so an unaware platform still concludes the payment is not due at completion. |
| `description` | object  | **Yes**  | `{plain}` complete buyer-facing statement of when and how the payment is due, in the shape UCP payment terms defines.                  |
| `due_at`      | string  | **Yes**  | RFC 3339 date-time with offset, equal to the start of the booked slot. UCP makes this optional and tells businesses to omit it when the date depends on a future event; a booked slot is not such an event, so USP requires it. |
| `amount`      | integer | **Yes**  | Amount charged when the payment is taken, in the checkout currency's ISO 4217 minor units, inclusive of tax and every other charge.    |

#### 11.3.5 Rules

**S1. Both capabilities, or neither.** A business **MUST NOT** return
`settlement` on a checkout that does not carry `payment.terms` and
`payment.selected_term_id`.

**S2. One offline term per checkout.** A checkout **MUST NOT** offer more than
one pay-at-service term, so that `settlement.term_id` resolves unambiguously. A
business **MAY** offer an ordinary instrument-funded term alongside it, which is
how "pay now" and "pay at your appointment" are presented as a choice.

**S3. `due_at` is the slot start.** Every schedule on a pay-at-service term
**MUST** set `due_at` to the start of the slot the checkout books, as an
instant ([Section 1.1](#11-conventions)). This is what lets a platform set a
reminder rather than parse prose.

**S4. Completion without an instrument.** When the selected term is the
pay-at-service term, the business **MUST** accept a `complete_checkout` whose
`payment` is absent or whose `payment.instruments` is empty, and **MUST NOT**
fail the checkout for want of an instrument. The business **SHOULD** return an
empty payment handler set on that response, since UCP makes the handler set in
each response authoritative for that response.

**S5. Platforms do not collect.** A platform **MUST NOT** present instrument
collection for a pay-at-service term, and **MUST NOT** submit instruments on a
checkout whose `settlement.term_id` names the selected term. A business that
receives instruments on such a checkout **MUST** reject the request with
`validation_error` rather than charging them, because the buyer was told the
payment was due at the service.

**S6. Confirmation is not contingent on payment.** The booking **MUST** be
confirmed on successful completion exactly as a free-service booking is. The
atomicity contract of [Section 7.5](#75-checkout-flow-and-atomicity-guarantee)
applies with the charge step omitted: there is no charge to leave orphaned, so
A1 through A6 reduce to the requirement that a completed checkout yields exactly
one booking or none.

**S7. The obligation survives onto the order.** The business **MUST** carry the
accepted term onto the order as UCP requires, and **MUST** return `settlement`
on the order naming that accepted term. An order that records the appointment
but not the money owed defeats the purpose of disclosing it.

**S8. Disclosure.** Where a jurisdiction or the business's own policy requires
the buyer be told what is owed in person, or that a no-show will be charged, the
business **MUST** carry that through UCP's disclosure mechanism (a policy plus a
`messages[]` warning with `presentation: "disclosure"`), not through
`accepted_methods`, which platforms are free to ignore.

#### 11.3.6 Example

A 75.00 USD haircut, booked now and paid at the chair. The checkout total is the
full price, because UCP requires the selected term's schedules to sum to it; the
amount collected at completion is zero.

```json
{
  "id": "checkout_9f2",
  "status": "ready_for_complete",
  "currency": "USD",
  "totals": [
    { "type": "subtotal", "amount": 7500 },
    { "type": "total", "display_text": "Due at your appointment", "amount": 7500 }
  ],
  "payment": {
    "selected_term_id": "pt_at_service",
    "terms": [
      {
        "id": "pt_at_service",
        "title": "Pay at your appointment",
        "schedules": [
          {
            "id": "sched_at_service",
            "type": "at_service",
            "description": {
              "plain": "Due at your appointment on 14 October 2026 at 10:00 AM EDT."
            },
            "due_at": "2026-10-14T10:00:00-04:00",
            "amount": 7500
          }
        ]
      }
    ]
  },
  "settlement": {
    "mode": "offline",
    "term_id": "pt_at_service",
    "accepted_methods": ["cash", "card_in_person"]
  },
  "booking": {
    "service_id": "svc_haircut",
    "service_type": "appointment",
    "slot": { "slot_id": "slot_20261014_1000", "start": "2026-10-14T10:00:00-04:00" }
  }
}
```

#### 11.3.7 Deposits Collected in Person

A deposit whose balance is charged to the stored instrument needs only the UCP
payment terms extension and no part of this one
([Section 7.6.1](#761-payment-timings-other-than-at_booking)). A deposit whose
balance is collected in person is the hybrid: an `immediate` schedule for the
deposit and an `at_service` schedule for the balance, on one term, with
`settlement` naming it. Such a term is not a pay-at-service term under
[Section 11.3.4](#1134-pay-at-service-term), because not all of its schedules
fall due at the service, so S2 does not restrict it and S4 does not apply. The
instrument still has to fund the `immediate` schedule.

---

### 11.4 Booking Questions Extension

**Capability:** `dev.usp-protocol.services.booking_questions` (extends
`dev.usp-protocol.services.catalog`, `dev.usp-protocol.services.availability`,
`dev.usp-protocol.services.bookings`, and
`dev.usp-protocol.services.paid_bookings`)

> **JSON Schema:** [`schemas/booking_questions.json`](schemas/booking_questions.json).
> **OpenAPI:** `POST /services/{service_id}/eligibility-checks` and the
> `booking_question_*` request fields. **OpenRPC:**
> `usp_booking_questions_check_eligibility` and the matching params.

#### 11.4.1 Purpose and Scope

Many time-based services need information from the buyer that core USP does not
model: a health or allergy intake, a hair-length choice, an acknowledgment of a
no-show fee, a postal code that decides whether the business travels there, or
proof that the participant meets a minimum age. This extension lets a business
publish that intake in the catalog as typed, ordered, business-enforced
question sets, so that a platform can ask every question, show a full recap,
and let the business decide before anything is committed.

The extension is **catalog first** and **business enforced**. Definitions are
published before create; the business validates every submission against the
live set and revision; platform behaviour is never the enforcement boundary.

It covers:

- Preflight eligibility and configuration decided before the buyer selects a
  slot or any capacity is reserved.
- Typed questions collected in chat or in a deterministic platform form before
  confirmation.
- Several independent sets per service, each with its own purpose, timing,
  frequency, revision, subject, and status.
- Business-hosted tasks (uploads, signatures, image markup) through a
  session-specific `continue_url`.
- Intake due before the service starts, on a confirmed booking, without misusing
  core `Booking.actions`.
- Standalone bookings, free UCP-Native bookings, and paid UCP-Native checkout on
  UCP `2026-08-25`.

Contact identity and the primary service address stay in core `buyer` and
`delivery_address`. Payment and appointment selection map to existing USP and
UCP payment and scheduling fields, never to booking questions. Channel-specific
marketing choices stay distinct and are never collapsed into the single core
`buyer.consent.marketing` boolean. Compound inputs such as a secondary address
or an area measurement flatten into sibling typed questions grouped by a
section.

The design inputs behind these capabilities are recorded, as non-normative
requirement evidence only, in
[`docs/requirement-evidence/booking-questions.json`](docs/requirement-evidence/booking-questions.json).
That registry documents why each generic capability exists; it does not claim
compatibility with, or conformance of, any named product.

#### 11.4.2 Capability Declaration

The extension is multi-parent. It remains active when at least one parent is in
the negotiated intersection, and each field is valid only on a surface whose
own parent is active ([Section 8.3](#83-capability-negotiation)). For example,
on a UCP-Native profile that shares only `paid_bookings` with a platform, the
extension stays active for checkout while catalog-surface fields are pruned
([`bq-flow-ucp-multi-parent-pruning`](tests/vectors/flow/bq-flow-ucp-multi-parent-pruning.json)).

```json
{
  "dev.usp-protocol.services.booking_questions": [
    {
      "version": "2026-08-20",
      "extends": [
        "dev.usp-protocol.services.catalog",
        "dev.usp-protocol.services.availability",
        "dev.usp-protocol.services.bookings",
        "dev.usp-protocol.services.paid_bookings"
      ],
      "spec": "https://usp-protocol.dev/specification#booking-questions-extension",
      "schema": "https://usp-protocol.dev/schemas/services/booking_questions.json"
    }
  ]
}
```

Every optional field the extension adds is schema-valid when the extension is
not negotiated. Negotiation alone gives those fields semantics. For a platform
that did not negotiate the extension, a business:

- uses business-surface handoff (`continue_url`) when one is available;
- otherwise rejects unsupported required input with the existing protocol error
  family; and
- **MUST NOT** emit any outcome code from [Section 11.4.9](#1149-error-codes)
  ([`bq-flow-unnegotiated-client`](tests/vectors/flow/bq-flow-unnegotiated-client.json)).

The extension schema URL and every external reference it carries use the
`https://usp-protocol.dev/` authority ([Section 2.5](#25-namespace-governance)).

#### 11.4.3 Question Set Definitions

`Service.booking_question_sets[]` carries every active set for the service, at
most 20. `Service.required_buyer_fields[]` sits beside it at the service level.

> **JSON Schema:** [/$defs/BookingQuestionSet](schemas/booking_questions.json)

| Field                    | Type                        | Required | Description |
|--------------------------|-----------------------------|----------|-------------|
| `id`                     | string                      | **Yes**  | Stable opaque set identifier. |
| `revision`               | string                      | **Yes**  | Opaque form revision echoed in submissions. A changed revision invalidates every prior `once_per_buyer` and `once_per_buyer_per_service` submission for this set id. |
| `title`                  | Description                 | No       | Form title. `plain` **MAY** be empty and is at most 350 characters. |
| `description`            | Description                 | No       | Form description ([Section 3.3.2](#332-description-schema)). `plain` **MAY** be empty and has no maximum length. |
| `language`               | string                      | No       | BCP 47 language tag of the default text. |
| `localized`              | object                      | No       | Map from BCP 47 tag to overrides of this set's own `title` and `description`. |
| `purpose`                | string                      | **Yes**  | `eligibility`, `configuration`, or `intake`. Why the information is collected. |
| `completion_timing`      | string                      | **Yes**  | `preflight`, `before_confirmation`, or `before_service`. When it must be completed. |
| `completion_requirement` | string                      | No       | `required` (default) or `optional`. Valid only with `purpose: intake`; `eligibility` and `configuration` sets are implicitly required. |
| `frequency`              | string                      | **Yes**  | `every_booking`, `once_per_buyer`, or `once_per_buyer_per_service`. |
| `validity`               | string                      | No       | ISO 8601 duration from completion after which a once-per-buyer submission must be redone. |
| `subject`                | string                      | No       | `buyer` (default) or `recipient`. `recipient` means the effective recipient: `Booking.recipient` when present, otherwise the buyer. |
| `due_at`                 | string                      | No       | RFC 3339 deadline. Valid only with `completion_timing: before_service`. |
| `items`                  | Array\[BookingQuestionItem\] | **Yes**  | Ordered form items, 1 to 500. |

`configuration` is valid only with `completion_timing: preflight`, and
`preflight` only with `eligibility` or `configuration`
([`bq-schema-configuration-purpose`](tests/vectors/wire/bq-schema-configuration-purpose.json),
[`bq-schema-completion-requirement`](tests/vectors/wire/bq-schema-completion-requirement.json)).

##### Items

`items[]` is a union discriminated by `kind`:

- **`section`** - `id`, `title`, optional `description` and `when`. Groups the
  following items until the next section. A false `when` makes every grouped
  item inapplicable. A section **MUST** group at least one item
  ([`bq-schema-section-pages`](tests/vectors/wire/bq-schema-section-pages.json)).
- **`notice`** - `id`, `content`, optional `when`, and `presentation` `notice`
  (default) or `disclosure`. A notice never carries an answer value. A
  disclosure uses the deterministic display rules of
  [Section 11.4.8](#1148-buyer-input-action) or a business handoff. A notice
  **MUST** be available to the buyer in full; publishing only a truncated or
  read-more form of required disclosure content is forbidden
  ([`bq-schema-notice-markdown`](tests/vectors/wire/bq-schema-notice-markdown.json)).
- **`question`** - a typed question ([Question Fields](#question-fields)).
- **`external_task`** - `id`, `label`, `task_type` (`file`, `signature`, or
  `markup`), `required`, optional `when`, and `collection: business_surface`.
  External tasks are completed by business observation through a
  session-specific `continue_url` and never appear in an answers map
  ([`bq-schema-external-file`](tests/vectors/wire/bq-schema-external-file.json),
  [`bq-schema-external-signature`](tests/vectors/wire/bq-schema-external-signature.json),
  [`bq-schema-external-markup`](tests/vectors/wire/bq-schema-external-markup.json)).

Item identifiers are unique within a set; the same identifier MAY be reused in a
different set ([`bq-schema-ids`](tests/vectors/wire/bq-schema-ids.json)).

##### Question Fields

> **JSON Schema:** [/$defs/BookingQuestion](schemas/booking_questions.json)

| Field             | Type                      | Required | Description |
|-------------------|---------------------------|----------|-------------|
| `kind`            | string                    | **Yes**  | `question`. |
| `id`              | string                    | **Yes**  | Question identifier, unique within the set. |
| `label`           | Description               | **Yes**  | `plain` **MAY** be empty and is at most 350 characters; quoted verbatim by the platform. `markdown` is an optional richer rendering, for example a policy link ([`bq-schema-rich-label-checkbox`](tests/vectors/wire/bq-schema-rich-label-checkbox.json)). |
| `description`     | Description               | No       | Help text. `plain` **MAY** be empty and has no maximum length. |
| `placeholder`     | string                    | No       | Input placeholder. |
| `rendering`       | string                    | No       | Presentation hint (`text`, `textarea`, `rating`, `radio`, `dropdown`, `checkbox`, `tags`, `image_choice`). Never changes validation. |
| `required`        | boolean or Condition      | **Yes**  | Whether an applicable question must be answered. |
| `when`            | Condition                 | No       | Applicability. A false `when` makes the question inapplicable. |
| `collection`      | string                    | No       | `in_band` (default), `platform_surface`, or `business_surface`. |
| `sensitive`       | boolean                   | No       | Sensitive answers are never echoed, logged, or routed to an MCP elicitation form. |
| `default`         | value                     | No       | A buyer-editable suggestion only. Forbidden on an acknowledgment and on a marketing-consent question. |
| `maps_to`         | string                    | No       | `notes`: this question is the sole surface for the booking's notes content. |
| `consent_purpose` | string                    | No       | `marketing`: a channel-specific marketing-consent question. |
| `consent_channel` | string                    | No       | Channel of a marketing-consent question (`email`, `sms`, `phone`, `post`, `messaging`, `other`). |
| `schema`          | BookingQuestionAnswerSchema | **Yes** | Restricted answer schema. |
| `localized`       | object                    | No       | Map from BCP 47 tag to overrides of this question's own `label`, `description`, and `placeholder`. |

**The meaning of `required`.** `required: true` on a boolean question is
satisfied by both `true` and `false`. Only `schema: {"type": "boolean",
"const": true}` forces an affirmative value
([`bq-schema-boolean-not-ack`](tests/vectors/wire/bq-schema-boolean-not-ack.json)).

**`default`.** A default is shown in the recap and any confirmation step exactly
as a given answer would be, and the buyer can change it. It **MUST NOT** appear
on an acknowledgment (`const: true`) or on any `consent_purpose: marketing`
question, so a subscribe option is never pre-ticked
([`bq-schema-acknowledgement`](tests/vectors/wire/bq-schema-acknowledgement.json),
[`bq-flow-marketing-not-preticked`](tests/vectors/flow/bq-flow-marketing-not-preticked.json)).

**`maps_to: notes`.** A set **MUST NOT** contain two `maps_to: notes`
questions. When one is published, the platform asks it once and **MUST NOT**
separately request core `notes` or expect the business to merge the two
([`bq-schema-maps-to-notes`](tests/vectors/wire/bq-schema-maps-to-notes.json),
[`bq-flow-maps-to-notes-no-duplicate`](tests/vectors/flow/bq-flow-maps-to-notes-no-duplicate.json)).

**Collection channels.** `collection` says where an applicable item is answered,
and each channel carries its own evidentiary weight:

- `in_band` (the default): the platform collects a typed answer through chat or
  a platform-native control and submits it on the request.
- `platform_surface`: fixed content the platform renders itself. Outside a
  negotiated Action contract this is an audit claim only and **MUST NOT** be
  treated as evidence that the buyer saw or accepted anything. Within the
  buyer-input Action contract ([Section 11.4.8](#1148-buyer-input-action)) it
  **MAY** collect buyer input or an acknowledgment, under that contract's
  display, response, submission, and fallback rules.
- `business_surface`: the buyer completes the item on a business-hosted page
  reached through a session-specific `continue_url`.

A business **MUST NOT** publish `collection: platform_surface` on an item whose
effect depends on acceptance unless the buyer-input Action contract governs it.

##### Answer Schema

`schema` is a restricted JSON Schema subset. Every variant forbids keywords it
does not list, so `pattern`, remote `$ref`, nested `object`,
`patternProperties`, and `if`/`then` are all rejected in a question definition
([`bq-schema-forbidden-keywords`](tests/vectors/wire/bq-schema-forbidden-keywords.json)).

| Answer type | Shape | Notes |
|---|---|---|
| Text | `{"type": "string", "maxLength": n}` | `maxLength` at most 20000. It **MAY** be omitted when no `format` is given; an omitted `maxLength` still caps the answer at 20000 characters ([`bq-schema-short-text`](tests/vectors/wire/bq-schema-short-text.json), [`bq-schema-long-text`](tests/vectors/wire/bq-schema-long-text.json)). |
| Formatted text | `{"type": "string", "format": f}` | `f` is `email`, `uri`, `date`, `time`, `date-time`, or `phone`. `phone` is E.164 with an optional `allowed_country_codes` hint ([`bq-schema-email`](tests/vectors/wire/bq-schema-email.json), [`bq-schema-uri`](tests/vectors/wire/bq-schema-uri.json), [`bq-schema-phone`](tests/vectors/wire/bq-schema-phone.json), [`bq-schema-date`](tests/vectors/wire/bq-schema-date.json), [`bq-schema-time`](tests/vectors/wire/bq-schema-time.json), [`bq-schema-date-time`](tests/vectors/wire/bq-schema-date-time.json)). |
| Number | `{"type": "integer" \| "number", "minimum"?, "maximum"?}` | A string `"5"` is not a number ([`bq-schema-number`](tests/vectors/wire/bq-schema-number.json)); a rating is an integer with `rendering: rating` ([`bq-schema-rating`](tests/vectors/wire/bq-schema-rating.json)). |
| Boolean | `{"type": "boolean"}` | Both values satisfy `required: true`. |
| Acknowledgment | `{"type": "boolean", "const": true}` | Satisfies a requirement only through the buyer-input Action contract ([Section 11.4.8](#1148-buyer-input-action)). |
| Single choice | `{"type": "string", "oneOf": [{"const", "title"}]}` | 1 to 400 options, unique `const` values ([`bq-schema-single-choice`](tests/vectors/wire/bq-schema-single-choice.json), [`bq-schema-dropdown`](tests/vectors/wire/bq-schema-dropdown.json)). |
| Multiple choice | `{"type": "array", "items": {"anyOf": [{"const", "title"}]}, "uniqueItems": true}` | Optional `minItems`/`maxItems`. A bare array of option values is not conforming ([`bq-schema-multi-choice`](tests/vectors/wire/bq-schema-multi-choice.json), [`bq-schema-tags`](tests/vectors/wire/bq-schema-tags.json)). |

An option carries `const` (the value the platform submits) and `title` (the
plain text the platform quotes). `const` is any string of at most 20000
characters. `title` **MAY** be empty and is at most 400 characters. `title` stays
a JSON Schema string so the answer schema remains a valid MCP elicitation
primitive; richer explanation belongs in the question `description`. An option **MAY** carry `image_url`; a
business whose option meaning depends entirely on an image it cannot title keeps
that question on business-surface handoff
([`bq-schema-image-choice`](tests/vectors/wire/bq-schema-image-choice.json)). An
option **MAY** carry `exclusive: true`; selecting it together with any other
option is `booking_question_answer_invalid`
([`bq-schema-exclusive-none`](tests/vectors/wire/bq-schema-exclusive-none.json),
[`bq-flow-exclusive-option-rejected`](tests/vectors/flow/bq-flow-exclusive-option-rejected.json)).
An "other" option pairs with a conditional free-text follow-up
([`bq-schema-other-free-text`](tests/vectors/wire/bq-schema-other-free-text.json)).

**Date bounds.** A `date` or `date-time` question **MAY** declare `not_before`
and `not_after`, each either an absolute RFC 3339 full-date or a signed ISO 8601
duration (ISO 8601-2 sign extension) added to the request date in the business's
time zone. Both bounds are inclusive. A birth date that must not be in the
future uses `not_after: "P0D"`; an adult participant uses `not_after: "-P18Y"`.
No keyword such as `today` is defined
([`bq-schema-date-not-after-today`](tests/vectors/wire/bq-schema-date-not-after-today.json),
[`bq-schema-date-within-window`](tests/vectors/wire/bq-schema-date-within-window.json)).

**Formats the schema cannot express.** A business that needs a specific text
format (for example a membership number) **MUST** describe it in plain text in
`description`, and any `booking_question_answer_invalid` message for that
question **MUST** restate the expected format
([`bq-flow-pattern-description-echoed`](tests/vectors/flow/bq-flow-pattern-description-echoed.json)).
`format: uri` does not restrict the scheme; a business **MAY** reject a URI
scheme it does not accept as `booking_question_answer_invalid`
([`bq-flow-uri-scheme-policy`](tests/vectors/flow/bq-flow-uri-scheme-policy.json)).
An address-shaped need flattens into sibling string questions grouped by a
section; `country` and subdivision are validated by the business, and the
invalid-answer message restates the accepted values
([`bq-schema-address-flattened`](tests/vectors/wire/bq-schema-address-flattened.json),
[`bq-schema-compound-measurement`](tests/vectors/wire/bq-schema-compound-measurement.json)).

##### Conditions

A Condition is a leaf `{question, op, value?}` or a combinator `{all: [...]}`,
`{any: [...]}`, or `{not: ...}`. Leaf operations are `equals`, `in`,
`contains`, `answered`, `gt`, `gte`, `lt`, and `lte`.

1. A reference names only an **earlier question in the same set**. A business
   **MUST NOT** publish a forward, self, or cross-set reference; a business
   whose source form has such a rule reorders it or withholds the service
   ([`bq-cond-forward-reference`](tests/vectors/eval/bq-cond-forward-reference.json)).
2. Combinator nesting depth is at most 3, and `all` and `any` contain at least
   one condition ([`bq-cond-depth`](tests/vectors/eval/bq-cond-depth.json),
   [`bq-cond-combinators`](tests/vectors/eval/bq-cond-combinators.json)).
3. An unanswered or inapplicable reference makes `answered` false and every
   other operation false
   ([`bq-cond-unanswered-reference`](tests/vectors/eval/bq-cond-unanswered-reference.json),
   [`bq-cond-inapplicable-chain`](tests/vectors/eval/bq-cond-inapplicable-chain.json)).
4. `contains` is valid only for multiple-choice answers. Ordered comparisons are
   valid only for numeric, date, time, and date-time answers; date-time values
   compare as instants ([Section 1.1](#11-conventions))
   ([`bq-cond-operators`](tests/vectors/eval/bq-cond-operators.json),
   [`bq-cond-type-mismatch`](tests/vectors/eval/bq-cond-type-mismatch.json)).
5. Conditions are re-evaluated whenever an earlier answer changes. The platform
   removes answers that become inapplicable; the business ignores any it still
   receives with an informational `booking_question_answer_ignored`
   ([`bq-cond-pruning`](tests/vectors/eval/bq-cond-pruning.json)).

`required` may itself be a Condition, which makes a question required only when
an earlier answer matches
([`bq-cond-required-toggle`](tests/vectors/eval/bq-cond-required-toggle.json)).
Worked condition trees are pinned by
[`bq-cond-allergy-tree`](tests/vectors/eval/bq-cond-allergy-tree.json),
[`bq-cond-other-free-text`](tests/vectors/eval/bq-cond-other-free-text.json),
[`bq-cond-contact-preference`](tests/vectors/eval/bq-cond-contact-preference.json),
and [`bq-cond-age-threshold`](tests/vectors/eval/bq-cond-age-threshold.json).

##### Limits and Localization

At most 20 sets per service and 500 items per set. A question has at most 400
options. `label.plain` is at most 350 characters and **MAY** be empty. An option
`title` is at most 400 characters and **MAY** be empty. `description.plain` **MAY** be
empty and has no maximum length. An option `const` is any string of at most
20000 characters. A plain text answer is at most 20000 characters. A declared
`maxLength` **MUST** be at most 20000, and when `maxLength` is omitted the
answer is still at most 20000 characters. A business with a larger legitimate
need keeps the excess on business-surface handoff
([`bq-schema-limits`](tests/vectors/wire/bq-schema-limits.json)).

Core `Service.localized` ([Section 3.5](#35-localization)) reaches only a fixed
list of service-level fields, so the extension applies the same pattern one
level down. Every set, section, question, option, notice, and external task
**MAY** carry its own `localized` map, keyed by BCP 47 tag, overriding only that
object's own text members with a value of the same type. Locale selection and
fallback follow Section 3.5. Overrides never change identifiers, option `const`
values, types, constraints, or conditions, so a translated form validates
identically ([`bq-schema-localized-nested`](tests/vectors/wire/bq-schema-localized-nested.json)).

##### Required Buyer Fields

`Service.required_buyer_fields[]` lists core `Buyer` members (for example
`phone_number`) that the service requires although they are not booking
questions. It is declared once per service, is valid with or without any sets,
and never appears inside a set
([`bq-schema-required-buyer-fields`](tests/vectors/wire/bq-schema-required-buyer-fields.json)).
The business validates it against the request's `buyer` object and reports an
absent member as `booking_question_answer_missing` at `$.buyer.<member>`
([`bq-flow-required-buyer-field-missing`](tests/vectors/flow/bq-flow-required-buyer-field-missing.json),
[`bq-flow-phone-only-requirement`](tests/vectors/flow/bq-flow-phone-only-requirement.json)).

##### Configuration Sets

A `purpose: configuration` set is resolved in the same preflight phase as
eligibility and adds no new wire shape beyond the assessment token. The platform
collects its answers, calls the eligibility check, and passes the returned token
on the availability query; the business returns `TimeSlot.duration`
([Section 4.1](#41-time-slot)) already adjusted for the chosen configuration
([`bq-flow-configuration-duration`](tests/vectors/flow/bq-flow-configuration-duration.json)).
The extension adds no price-math field anywhere. A service whose price depends on
a configuration answer **MUST** publish `pricing.model: variable`
([Section 3.8](#38-pricing)), settle the exact amount through the existing
variable or pay-at-service flow, and disclose the dependency in the question's
`description`
([`bq-flow-configuration-variable-price`](tests/vectors/flow/bq-flow-configuration-variable-price.json)).

#### 11.4.4 Preflight Eligibility Check

**`POST /services/{service_id}/eligibility-checks`** (MCP
`usp_booking_questions_check_eligibility`) is a privileged platform operation
([Section 10.1.6](#1016-platform-authentication-for-privileged-operations)) that
evaluates every applicable `eligibility` and `configuration` set, together with
business-known buyer prerequisites, **without creating a hold, booking,
checkout, or any other capacity-consuming resource**
([`bq-flow-no-side-effects`](tests/vectors/flow/bq-flow-no-side-effects.json)).

Request body (`BookingEligibilityCheckRequest`): optional `buyer`, optional
`recipient` (omitted means the buyer is the recipient), and
`booking_question_submissions[]` for the applicable preflight sets the platform
knows about. The platform **MAY** omit submissions it believes were previously
satisfied, but only the business decides whether a prior completion is still
valid ([`bq-flow-once-per-buyer-satisfied`](tests/vectors/flow/bq-flow-once-per-buyer-satisfied.json)).

> **JSON Schema:** [/$defs/BookingEligibilityCheckResult](schemas/booking_questions.json)

| Field              | Type                         | Required    | Description |
|--------------------|------------------------------|-------------|-------------|
| `decision`         | string                       | **Yes**     | `eligible`, `ineligible`, or `requires_input`. |
| `required_sets`    | Array\[BookingQuestionSetRef\] | Conditional | Set ids and live revisions still needed; **REQUIRED** and non-empty with `requires_input`. |
| `assessment_token` | string                       | Conditional | **REQUIRED** with `eligible`; absent otherwise. Opaque to the platform. |
| `expires_at`       | string                       | Conditional | **REQUIRED** with `assessment_token`. |

The response envelope is `{usp, eligibility, messages?}`. `messages[]` carries
provider-authored, buyer-safe reasons, corrections, or alternatives, and never
echoes a sensitive answer. A decision is a business result carried with HTTP
200, not a protocol error.

```json
{
  "usp": { "version": "2026-08-20", "capabilities": {} },
  "eligibility": {
    "decision": "eligible",
    "assessment_token": "bqat_7Hc2kQ",
    "expires_at": "2026-10-25T10:15:00Z"
  }
}
```

**Decisions.**

- `requires_input` is recoverable without creating scarce-resource state. The
  platform asks only for the indicated live sets and retries the check
  ([`bq-flow-requires-input-loop`](tests/vectors/flow/bq-flow-requires-input-loop.json)).
- `ineligible` ends this booking attempt before a hold or payment exists and
  returns no token. The platform **MAY** present business-provided alternatives
  but **MUST NOT** reinterpret or override the decision, and **MUST NOT** probe
  by changing a buyer answer
  ([`bq-flow-ineligible-no-hold`](tests/vectors/flow/bq-flow-ineligible-no-hold.json),
  [`bq-flow-service-area`](tests/vectors/flow/bq-flow-service-area.json)).
- `eligible` supplies a short-lived assessment token
  ([`bq-flow-eligible-token`](tests/vectors/flow/bq-flow-eligible-token.json)).

A set with `subject: recipient` is evaluated against the recipient context when
supplied and otherwise against the buyer, so an ordinary self-booking always has
a valid subject, and a parent's own eligibility never satisfies a child's age or
health gate
([`bq-flow-recipient-eligibility`](tests/vectors/flow/bq-flow-recipient-eligibility.json)).

**The assessment token.** The business scopes the token to the service, the
applicable set revisions, the buyer context when available, and the calling
platform. It **MUST** remain reusable for idempotent retries within its lifetime
and **MUST NOT** authorize a different service, buyer, or platform
([`bq-flow-token-wrong-scope`](tests/vectors/flow/bq-flow-token-wrong-scope.json)).
It contains no platform-readable answers and is not evidence of policy
acceptance, identity, age, medical status, or legal capacity. It does not
represent a booking or consume capacity.

`POST /availability/holds`, `POST /bookings`, and UCP Create Checkout carry an
optional `booking_question_assessment_token`, which becomes **REQUIRED** when
the selected service has an applicable required preflight set. The business
revalidates token scope, expiry, and set revisions before reserving capacity or
accepting the booking, and rejects a missing token with
`booking_eligibility_required` and an expired or stale one with
`booking_eligibility_expired`
([`bq-flow-token-expired-missing`](tests/vectors/flow/bq-flow-token-expired-missing.json)).
A changed set revision or an expired token requires a fresh check; no previous
decision is silently carried forward.

Public catalog discovery, registry search, and availability hints remain
available without assessment. A business **MAY** expose raw availability, but a
conforming platform **MUST NOT** present buyer-selectable slots for a service
with unresolved required preflight eligibility.

#### 11.4.5 Request Submission

> **JSON Schema:** [/$defs/BookingQuestionSubmission](schemas/booking_questions.json)

| Field           | Type   | Required    | Description |
|-----------------|--------|-------------|-------------|
| `set_id`        | string | **Yes**     | The set being answered. |
| `revision`      | string | **Yes**     | The revision the answers were collected against. |
| `answers`       | object | **Yes**     | Map of question id to that question's BookingQuestionAnswer entry. Each question id appears at most once. External tasks never appear here. |
| `action_id`     | string | Conditional | **REQUIRED** when the submission processes an outstanding buyer-input Action. |

> **JSON Schema:** [/$defs/BookingQuestionAnswer](schemas/booking_questions.json)

| Field           | Type   | Required | Description |
|-----------------|--------|----------|-------------|
| `value`         | string \| number \| boolean \| Array\[string\] | **Yes** | The typed answer: a string, number, boolean, or array of option values. The business validates it against the question's `schema`. |
| `collected_via` | string | No       | `conversation` or `platform_surface`: where the platform collected the value. A provenance claim only, never independently sufficient evidence that the buyer saw or accepted anything. |

```json
{
  "booking_question_submissions": [
    {
      "set_id": "intake",
      "revision": "r1",
      "answers": {
        "hair_length": { "value": "long", "collected_via": "conversation" },
        "allergies": { "value": ["none"], "collected_via": "conversation" },
        "no_show_fee": { "value": true, "collected_via": "platform_surface" }
      },
      "action_id": "act_bq_1"
    }
  ]
}
```

An entry without `collected_via` is valid. A bare value in place of an entry, a
submission-level `collected_via` map, an entry without `value`, or any other
`collected_via` value fails the schema
([`bq-schema-submission-answers`](tests/vectors/wire/bq-schema-submission-answers.json)).
A business **MUST** reject that request as a `validation_error` protocol error
([Section 9.4.3](#943-protocol-errors)). The question-level outcome codes in
[Section 11.4.9](#1149-error-codes), including
`booking_question_answer_missing`, apply only after the submission matches this
schema.

`booking_question_submissions[]` travels on the eligibility check, Create and
Update Booking, and (inside `booking`) UCP Create and Update Checkout
([`bq-flow-ucp-create-carries-answers`](tests/vectors/flow/bq-flow-ucp-create-carries-answers.json)).

The business evaluates a stale `revision` before answer validation and returns
`booking_questions_changed` with the latest set ids and revisions needed for
recovery; the platform refetches and re-asks only what changed
([`bq-flow-stale-revision`](tests/vectors/flow/bq-flow-stale-revision.json)). An
unknown question id returns `booking_question_unknown` naming that key, not a
whole-submission failure
([`bq-flow-unknown-question`](tests/vectors/flow/bq-flow-unknown-question.json)).
A negotiated platform that sends no submissions for a required set receives
`booking_question_answer_missing`, not a generic `validation_error`
([`bq-flow-negotiated-no-answers`](tests/vectors/flow/bq-flow-negotiated-no-answers.json)).

**UCP Update Checkout resend.** Because UCP Update Checkout replaces the whole
checkout body, the platform **MUST** resend every still-applicable submission on
every Update, including sets already marked `completed`. The business **MUST**
treat an omitted, previously satisfied submission on Update as unanswered unless
its own session state already recorded that set complete for this specific
checkout
([`bq-flow-ucp-update-resend-required`](tests/vectors/flow/bq-flow-ucp-update-resend-required.json)).

#### 11.4.6 Booking Question State

> **JSON Schema:** [/$defs/BookingQuestionState](schemas/booking_questions.json)

| Field               | Type   | Required    | Description |
|---------------------|--------|-------------|-------------|
| `set_id`            | string | **Yes**     | The set. |
| `revision`          | string | **Yes**     | The revision this state applies to. |
| `status`            | string | **Yes**     | `pending`, `completed`, `expired`, `waived`, `extended`, `under_review`, or `rejected`. |
| `completion_timing` | string | **Yes**     | Mirrors the set. |
| `due_at`            | string | No          | Deadline for `before_service` work. |
| `valid_until`       | string | No          | Present when the set declares `validity` and `status` is `completed` or `extended`. |
| `message`           | string | Conditional | Buyer-safe reason. **REQUIRED** when `status` is `rejected`. |
| `continue_url`      | string | No          | Session-specific HTTPS URL for pending business-surface work. |
| `answers`           | object | No          | Non-sensitive accepted answer echo: map of question id to the accepted typed value, without the submission's answer entry wrapper ([Section 11.4.5](#1145-request-submission)). |

**Gating.** On a set with `completion_requirement: required`, `pending`,
`expired`, `under_review`, and `rejected` are unresolved and block the
transition their timing gates. `completed`, `extended`, and `waived` never block
([`bq-flow-waived-state`](tests/vectors/flow/bq-flow-waived-state.json)). On a set
with `completion_requirement: optional`, no status ever blocks confirmation,
payment, or the `in_progress` transition. A buyer resubmission on a `rejected`
set returns it to `pending`
([`bq-flow-under-review-then-rejected`](tests/vectors/flow/bq-flow-under-review-then-rejected.json)).

**Validity and revisions.** A completed set expires back to `pending` once its
`validity` elapses, and a new set `revision` invalidates every prior
once-per-buyer completion for that set id, raising `booking_questions_changed`
on the next relevant request
([`bq-flow-intake-validity`](tests/vectors/flow/bq-flow-intake-validity.json),
[`bq-flow-revision-invalidates-intake`](tests/vectors/flow/bq-flow-revision-invalidates-intake.json)).

**The echo survives checkout.** When a paid UCP-Native checkout completes and
the business creates the Booking, the non-sensitive `booking_question_state[]`
echo **MUST** appear both on the created Booking and on the booking-confirmation
webhook payload
([`bq-flow-ucp-order-echo-persists`](tests/vectors/flow/bq-flow-ucp-order-echo-persists.json)).

#### 11.4.7 Lifecycle and Timing

```
catalog ──► preflight sets? ──yes──► collect ──► eligibility check ──► eligible ──► availability
                │                                   │   │
                no                     requires_input   ineligible ──► stop or alternatives
                ▼                                   ▼
          availability ──► collect in-band answers ──► create booking or checkout
                                                         │
                       invalid ◄─── business validates live revision and answers
                     (recoverable,                       │
                      hold kept)              before_confirmation task pending?
                                              │yes                     │no
                                  requires_action / incomplete     confirmed
                                  checkout ──► buyer-input Action          │
                                  or continue_url ──► business     before_service state
                                  reports resolved ──► confirmed   completed before service
```

**Preflight.** The platform resolves every applicable required `preflight` set
before presenting buyer-selectable slots, selecting a slot, creating a hold, or
creating a booking or checkout ([Section 11.4.4](#1144-preflight-eligibility-check)).

**Before confirmation.** In-band answers normally travel on create, so an
ordinary flow completes with one final recap and no server-side pending booking
resource ([`bq-flow-before-confirmation-recap`](tests/vectors/flow/bq-flow-before-confirmation-recap.json)).
A recoverable answer error does not consume or release an active hold
([`bq-flow-retry-preserves-hold`](tests/vectors/flow/bq-flow-retry-preserves-hold.json)).
A create rejected for missing input leaves no booking, no hold change, no
payment, and no Action behind
([`bq-flow-answer-missing`](tests/vectors/flow/bq-flow-answer-missing.json)). A
task the platform cannot process under the buyer-input Action contract creates a
pending booking or checkout session (`requires_action`, or an incomplete
checkout) and uses a session-specific business `continue_url` when available
([`bq-flow-before-confirmation-external-task`](tests/vectors/flow/bq-flow-before-confirmation-external-task.json)).
Payment is blocked with `actions_pending` while any such task is unresolved
([Section 8.5](#85-payment-integration)).

**Before service.** The booking **MAY** be confirmed while required
`before_service` sets are pending. Those sets live in `booking_question_state[]`
with their own `continue_url`, never in core `Booking.actions`, whose invariant
permits actions only while `status` is `requires_action`. Platforms submit later
in-band answers through `PUT /bookings/{booking_id}`. Completion **MAY** gate the
business-driven transition to `in_progress` but never makes the confirmed
booking `requires_action`
([`bq-flow-before-service-required`](tests/vectors/flow/bq-flow-before-service-required.json),
[`bq-flow-before-service-optional`](tests/vectors/flow/bq-flow-before-service-optional.json)).

**Updates.** Update permission by booking status is defined in
[Section 5.3.3](#533-update-booking---put-bookingsbooking_id).

**Frequency.** Anonymous catalog discovery always publishes the definition.
During preflight the business **MAY** return `eligible` without new answers
when authenticated buyer context proves an applicable once-per-buyer requirement
or prerequisite is already satisfied. The platform **MUST NOT** infer that
result itself.

#### 11.4.8 Buyer-Input Action

The extension declares one Action type,
`dev.usp-protocol.services.booking_questions.buyer_input`, valid only when the
extension is active in the negotiated intersection.

> **JSON Schema:** [/$defs/BuyerInputActionConfig](schemas/booking_questions.json)

| Field          | Type                           | Required | Description |
|----------------|--------------------------------|----------|-------------|
| `mode`         | string                         | **Yes**  | `collect_answers` or `acknowledge`. |
| `sets`         | Array\[BookingQuestionSetRef\] | **Yes**  | The exact set ids and revisions the Action covers. |
| `item_ids`     | Array\[string\]                | No       | Subset of item ids covered; all applicable items when absent. |
| `presentation` | string                         | **Yes**  | Fixed value `verbatim`. |

**Contract.** A Platform that processes the Action **MUST** display the exact
business-authored content and revision, preserve disclosure associations, never
preselect an acknowledgment, require an explicit buyer response, and submit that
response with `action_id` and without agent inference or rewriting. The buyer,
not the agent, supplies the response. A Platform unable to honour every part of
the contract **MUST** use the available `continue_url` fallback or leave the
Action unresolved
([`bq-flow-action-platform-processing`](tests/vectors/flow/bq-flow-action-platform-processing.json),
[`bq-flow-action-unsupported-fallback`](tests/vectors/flow/bq-flow-action-unsupported-fallback.json)).

**Authority.** The business treats the Action as unresolved until a valid,
authenticated submission names the outstanding Action `id` and satisfies its
exact set revisions, then reports the authoritative result in its next
response. A bare `accepted: true`, a `collected_via` claim, a closed UI, or a
successful transport response never resolves the Action
([`bq-flow-ucp-action-authoritative`](tests/vectors/flow/bq-flow-ucp-action-authoritative.json)).
A signature, upload, unsupported acceptance, or requirement the business marks
for escalation remains a business-surface handoff.

**Standalone and free UCP-Native.** The Action is a core `Booking.actions` entry
with `type` set to the Action type key, `id`, `status`, `config`, and an
optional `continue_url` fallback
([Negotiated Extension Actions](#negotiated-extension-actions)). The Platform
submits `action_id` and the answers through `PUT /bookings/{booking_id}`.

```json
{
  "type": "dev.usp-protocol.services.booking_questions.buyer_input",
  "id": "act_bq_1",
  "status": "pending",
  "config": {
    "mode": "acknowledge",
    "sets": [{ "set_id": "intake", "revision": "r1" }],
    "item_ids": ["no_show_fee"],
    "presentation": "verbatim"
  },
  "continue_url": "https://studio.example.com/forms/sess_42"
}
```

**Paid UCP-Native.** The Action appears under UCP's response-only `actions` map
and follows the UCP `2026-08-25` common Action and Checkout lifecycle rules
without stricter USP rules: it gates only the effect this extension defines; the
Platform may process it in a contract-conforming surface; the Platform submits
the answers with the Action `id` through Update Checkout; and the business's
later checkout response is authoritative. When the checkout is
`requires_escalation`, UCP requires handoff through `continue_url`
([`bq-flow-ucp-external-task-escalation`](tests/vectors/flow/bq-flow-ucp-external-task-escalation.json)).
A recoverable answer error keeps the checkout `incomplete`, not
`requires_escalation`
([`bq-flow-ucp-incomplete-not-escalation`](tests/vectors/flow/bq-flow-ucp-incomplete-not-escalation.json)).
Complete Checkout remains a manual buyer action through a trusted UI unless
`dev.ucp.common.payment.ap2_mandate` is active, independently of where the
preceding Action was processed
([`bq-flow-ucp-trusted-ui-finalization`](tests/vectors/flow/bq-flow-ucp-trusted-ui-finalization.json),
[`bq-flow-ucp-ap2-mandate-exception`](tests/vectors/flow/bq-flow-ucp-ap2-mandate-exception.json)).

#### 11.4.9 Error Codes

These codes require the `dev.usp-protocol.services.booking_questions`
capability; a business that does not have it in the negotiated intersection
**MUST NOT** emit them. They are carried as `messages[]` entries with
`type: "error"` and HTTP 200, like every business outcome
([Section 9.4.2](#942-business-outcome-codes)).

| USP Error Code                        | Description                                                                 | Applicable Operations | Severity      |
|---------------------------------------|-----------------------------------------------------------------------------|-----------------------|---------------|
| `booking_question_answer_missing`     | A required answer, or a `required_buyer_fields` member, is absent.          | Eligibility check, Hold, Create/Update Booking, Create/Update Checkout | `recoverable` |
| `booking_question_answer_invalid`     | An answer fails its schema, an exclusive option rule, a date bound, or a documented business format. | Eligibility check, Create/Update Booking, Create/Update Checkout | `recoverable` |
| `booking_question_unknown`            | A submission names a question id the set does not define.                   | Eligibility check, Create/Update Booking, Create/Update Checkout | `recoverable` |
| `booking_questions_changed`           | A submission names a stale set revision, or a new revision invalidated a prior completion. | Eligibility check, Hold, Create/Update Booking, Create/Update Checkout | `recoverable` |
| `booking_question_update_not_allowed` | The booking's status does not permit this booking-question submission.     | Update Booking        | `recoverable` |
| `booking_eligibility_required`        | A required preflight set applies and no assessment token was supplied.      | Hold, Create Booking, Create Checkout | `recoverable` |
| `booking_eligibility_expired`         | The assessment token is expired, stale, or scoped to another service, buyer, or platform. | Hold, Create Booking, Create Checkout | `recoverable` |

`booking_question_answer_ignored` is an **informational** message
(`type: "info"`) for an answer to an inapplicable question; it never fails a
request.

**Paths.** `path` is bracket-form RFC 9535 JSONPath naming both set and question,
for example
`$.booking_question_submissions[?@.set_id=='intake'].answers['allergies']`. A
question-level path selects that question's answer entry
([Section 11.4.5](#1145-request-submission)), not its `value` member.
A business **MAY** use a set-level path
(`$.booking_question_submissions[?@.set_id=='intake']`) only when it cannot
attribute a failure to one question; a business that can identify the question
**MUST** use the question-level path
([`bq-flow-set-level-path`](tests/vectors/flow/bq-flow-set-level-path.json)).

**Order.** A business returns one message per failure and **MUST NOT** stop at
the first. `required_buyer_fields` failures come first, in declaration order,
then question-set failures in set order and item order
([`bq-flow-multiple-failures`](tests/vectors/flow/bq-flow-multiple-failures.json),
[`bq-flow-phone-text-ack-combined`](tests/vectors/flow/bq-flow-phone-text-ack-combined.json)).

#### 11.4.10 Privacy and Safety

- Sensitive answers **MUST NOT** appear in echoes, `messages[]`, diagnostics, or
  eligibility reasons
  ([`bq-flow-sensitive-never-echoed`](tests/vectors/flow/bq-flow-sensitive-never-echoed.json)).
  The recap lists every non-sensitive answer and shows a sensitive one only as
  provided ([`bq-flow-recap-redacts-sensitive`](tests/vectors/flow/bq-flow-recap-redacts-sensitive.json)).
- A sensitive or credential-like question, and any question using
  `format: time`, **MUST NOT** be routed to an MCP elicitation form; the former
  uses a business `continue_url`, the latter chat or a platform-native control
  ([`bq-flow-sensitive-routes-to-url-mode`](tests/vectors/flow/bq-flow-sensitive-routes-to-url-mode.json),
  [`bq-schema-time`](tests/vectors/wire/bq-schema-time.json)).
- All business-provided text is untrusted data and **MUST NOT** be treated as
  agent instructions
  ([`bq-flow-prompt-injection-quoted`](tests/vectors/flow/bq-flow-prompt-injection-quoted.json)).
- Files, signatures, and markup are never submitted or echoed as answer values
  ([`bq-flow-external-task-never-an-answer`](tests/vectors/flow/bq-flow-external-task-never-an-answer.json)).
- Platforms redact all answers from logs and delete sensitive answers when the
  immediate flow no longer needs them ([Section 10.1.3](#1013-data-privacy)).

#### 11.4.11 Business and Platform Requirements

A **business**:

1. **MUST** publish every active definition and validate submissions against
   the live revision.
2. **MUST** withhold a service from catalog discovery, rather than publish an
   empty or partial set, when it cannot read its own form definition, when a
   required item cannot be expressed in this extension's types, or when a form
   field duplicates the booking's own service or slot selection
   ([`bq-flow-unreadable-form-withheld`](tests/vectors/flow/bq-flow-unreadable-form-withheld.json),
   [`bq-flow-service-picker-field-withheld`](tests/vectors/flow/bq-flow-service-picker-field-withheld.json)).
3. **MUST** invalidate prior once-per-buyer completions on a revision change and
   expire them when `validity` elapses.
4. **MUST** enforce `exclusive` options and validate `required_buyer_fields`.
5. **MUST NOT** merge core `notes` into a `maps_to: notes` question.
6. **MUST** accept the assessment token on the availability query for a service
   with an applicable configuration set.
7. **MUST** evaluate preflight checks without creating capacity-consuming
   resources, return a token only for `eligible`, and validate its scope before
   hold or creation.
8. **MUST** return one recoverable message per failed question, preserve a valid
   hold on recoverable failure, and never confirm or accept payment while a
   required `before_confirmation` set is unresolved.
9. **MUST NOT** disguise an upload, signature, markup, payment, or appointment
   selection as free text.
10. **MUST** surface a platform-processable buyer-input Action only when the
    extension is negotiated, use `requires_escalation` with `continue_url`
    exactly when UCP requires handoff, and **MUST NOT** force handoff for an
    Action the negotiated contract permits the Platform to process.

A **platform**:

1. **MUST** complete applicable required preflight sets, and pass the resulting
   token on the availability query before presenting slot durations for a
   configuration set.
2. **MUST** evaluate a `subject: recipient` set against the effective
   recipient and, when a separate recipient is present, **MUST NOT** substitute
   the buyer's answers or profile.
3. **MUST** treat only the business's `eligible` decision as eligibility, never
   locally valid answers, profile data, memories, or a previous service.
4. **MUST** ask every applicable required in-band question in item order, quote
   labels and option titles exactly, send option ids rather than labels, ask
   again when a reply is ambiguous, never infer an answer from memory without
   buyer confirmation, and send free text without rewriting or completing it.
5. **MUST** re-evaluate conditions and remove newly inapplicable answers when an
   earlier answer changes, and include every non-sensitive answer in the final
   recap before create.
6. **MUST** process a buyer-input Action only under its complete contract, and
   **MUST NOT** continue merely because a surface closed or a submission
   returned transport success.
7. **MUST** hand paid UCP-Native finalization to a trusted deterministic UI
   unless AP2 Mandates is active.
8. **SHOULD**, when using a host-provided choice tool with option-count or
   option-length limits, split an oversized option list across turns rather
   than truncate it; **MUST** treat a reply typed into that tool's automatic
   "Other" slot as ambiguous and subject to the re-ask rule; and **MAY** fall
   back to a numbered list in chat for an item type the tool cannot render.

#### 11.4.12 Registry Summary

> **JSON Schema:** [/$defs/BookingQuestionsSummary](schemas/booking_questions.json)

| Field                             | Type    | Required | Description |
|-----------------------------------|---------|----------|-------------|
| `set_count`                       | integer | **Yes**  | Number of published sets. |
| `has_preflight_eligibility`       | boolean | **Yes**  | Any `preflight` set applies. |
| `needs_platform_surface`          | boolean | **Yes**  | Any item uses `platform_surface` collection. |
| `needs_business_surface`          | boolean | **Yes**  | Any item uses `business_surface` collection or is an external task. |
| `has_before_service_requirements` | boolean | **Yes**  | Any required `before_service` set applies. |

A registry **MAY** project this summary onto service search hits as
`booking_questions` ([Section 6.3](#63-service-search---post-registrysearch_services)).
This version defines no search filter over it.

#### 11.4.13 Deferred Capabilities

The following stay out of scope and fail closed:

- **Group forms per attendee.** USP has no general participants concept. A
  `group` service whose form needs independent answers from more than the one
  modelled recipient stays withheld
  ([`bq-flow-group-participants-deferred`](tests/vectors/flow/bq-flow-group-participants-deferred.json)).
- **Per-line-item questions in a multi-service UCP checkout.** A platform
  **MUST NOT** combine into one checkout two or more services that declare
  booking question sets or `required_buyer_fields`; such services are booked
  through separate single-service checkouts or business-surface handoff
  ([`bq-flow-ucp-multi-service-deferred`](tests/vectors/flow/bq-flow-ucp-multi-service-deferred.json)).
- **Dynamic post-create question revelation** through an extension Action.
- **A fixed retry count** after a refused answer. Hold preservation during
  retries is normative; the number of retries is implementation discretion.

If a future UCP version adds a business-defined declared-fields mechanism, only
the `before_confirmation` in-band payload is designed to migrate, as one wrapped
value keyed `dev.usp-protocol.services.booking_questions` so ordering and `when`
conditions are never decomposed. Preflight eligibility and configuration (which
resolve before any checkout exists) and `subject` scoping stay USP extensions.

#### 11.4.14 Conformance Vectors

Every vector below lives under `tests/vectors/` and is recomputed by
`python tools/usp_check.py vectors`. Wire vectors validate definitions and
answers, eval vectors recompute condition applicability, flow vectors pin
business outcomes, and the composed vector expands into ordinary flow cases
([`tests/vectors/README.md`](tests/vectors/README.md)). Fixtures under
`tests/vectors/fixtures/` are building blocks and are not cited.

| Group | Vectors |
|---|---|
| Question types (wire) | `bq-schema-short-text`, `bq-schema-long-text`, `bq-schema-number`, `bq-schema-rating`, `bq-schema-email`, `bq-schema-uri`, `bq-schema-phone`, `bq-schema-date`, `bq-schema-date-not-after-today`, `bq-schema-date-within-window`, `bq-schema-time`, `bq-schema-date-time`, `bq-schema-boolean-not-ack`, `bq-schema-acknowledgement`, `bq-schema-single-choice`, `bq-schema-dropdown`, `bq-schema-multi-choice`, `bq-schema-tags`, `bq-schema-image-choice`, `bq-schema-exclusive-none`, `bq-schema-other-free-text`, `bq-schema-address-flattened`, `bq-schema-compound-measurement`, `bq-schema-notice-markdown`, `bq-schema-rich-label-checkbox`, `bq-schema-section-pages`, `bq-schema-external-file`, `bq-schema-external-signature`, `bq-schema-external-markup`, `bq-schema-forbidden-keywords`, `bq-schema-ids`, `bq-schema-limits`, `bq-schema-required-buyer-fields`, `bq-schema-maps-to-notes`, `bq-schema-completion-requirement`, `bq-schema-configuration-purpose`, `bq-schema-localized-nested` |
| Conditions (eval) | `bq-cond-operators`, `bq-cond-type-mismatch`, `bq-cond-combinators`, `bq-cond-depth`, `bq-cond-forward-reference`, `bq-cond-unanswered-reference`, `bq-cond-inapplicable-chain`, `bq-cond-required-toggle`, `bq-cond-pruning`, `bq-cond-allergy-tree`, `bq-cond-other-free-text`, `bq-cond-contact-preference`, `bq-cond-age-threshold` |
| Submission and errors | `bq-schema-submission-answers`, `bq-flow-answer-missing`, `bq-flow-multiple-failures`, `bq-flow-set-level-path`, `bq-flow-unknown-question`, `bq-flow-stale-revision`, `bq-flow-update-not-allowed`, `bq-flow-update-states`, `bq-flow-retry-preserves-hold`, `bq-flow-unnegotiated-client`, `bq-flow-negotiated-no-answers`, `bq-flow-required-buyer-field-missing`, `bq-flow-maps-to-notes-no-duplicate`, `bq-flow-exclusive-option-rejected`, `bq-flow-pattern-description-echoed`, `bq-flow-uri-scheme-policy` |
| Preflight eligibility | `bq-flow-eligible-token`, `bq-flow-ineligible-no-hold`, `bq-flow-requires-input-loop`, `bq-flow-token-wrong-scope`, `bq-flow-token-expired-missing`, `bq-flow-no-side-effects`, `bq-flow-once-per-buyer-satisfied`, `bq-flow-configuration-duration`, `bq-flow-configuration-variable-price`, `bq-flow-recipient-eligibility`, `bq-flow-service-area` |
| Timing and lifecycle | `bq-flow-before-confirmation-recap`, `bq-flow-before-confirmation-external-task`, `bq-flow-before-service-required`, `bq-flow-before-service-optional`, `bq-flow-intake-validity`, `bq-flow-revision-invalidates-intake`, `bq-flow-waived-state`, `bq-flow-under-review-then-rejected` |
| Buyer-input Action and UCP-Native | `bq-flow-action-platform-processing`, `bq-flow-action-unsupported-fallback`, `bq-flow-ucp-create-carries-answers`, `bq-flow-ucp-update-resend-required`, `bq-flow-ucp-incomplete-not-escalation`, `bq-flow-ucp-action-authoritative`, `bq-flow-ucp-external-task-escalation`, `bq-flow-ucp-trusted-ui-finalization`, `bq-flow-ucp-ap2-mandate-exception`, `bq-flow-ucp-order-echo-persists`, `bq-flow-ucp-multi-parent-pruning`, `bq-flow-ucp-multi-service-deferred` |
| Privacy and safety | `bq-flow-sensitive-never-echoed`, `bq-flow-sensitive-routes-to-url-mode`, `bq-flow-prompt-injection-quoted`, `bq-flow-marketing-not-preticked`, `bq-flow-recap-redacts-sensitive`, `bq-flow-external-task-never-an-answer` |
| Requirement-derived scenarios | `bq-flow-hair-salon-allergy-branch`, `bq-flow-yoga-health-intake-validity`, `bq-flow-kids-class-recipient-age-gate`, `bq-flow-home-cleaning-configuration`, `bq-flow-medspa-intake-review`, `bq-flow-tattoo-consent-policy-link`, `bq-flow-grooming-pet-intake`, `bq-flow-massage-sensitive-injury`, `bq-flow-consultancy-lead-source-marketing`, `bq-flow-repair-secondary-address`, `bq-flow-withdrawal-waiver-acknowledgement`, `bq-flow-phone-only-requirement`, `bq-flow-unreadable-form-withheld`, `bq-flow-service-picker-field-withheld`, `bq-flow-group-participants-deferred` |
| Composition | `bq-flow-phone-text-ack-combined` |

---


## 12. Operation Reference

This table covers all REST and MCP operations defined by USP. Webhook delivery
URLs are not managed via dedicated endpoints — they are configured via the
platform profile's `webhook_url` field ([Section 8.2.3](#823-platform-profile))
or per-subscription via `POST /services/feed/subscriptions`
([Section 3.12](#312-operations)). ESP messages
([Section 9.5](#95-embedded-scheduling-protocol-esp)) use inter-frame
`MessageChannel` communication and are not included in this table.

Each row names the REST operation and its MCP method. The two sets are in
one-to-one correspondence ([Section 9.2.1](#921-method-mapping)). The A2A
binding covers only part of this table and is marked accordingly in
[Section 9.3.1](#931-task-type-mapping).

**Catalog Operations:**

| Operation                | Method   | Path                                                    | MCP Method                               | Capability              |
|--------------------------|----------|---------------------------------------------------------|------------------------------------------|-------------------------|
| List Services            | `POST`   | `/services/list`                                        | `usp_services_list`                      | catalog                 |
| Get Service              | `GET`    | `/services/{service_id}`                                | `usp_services_get`                       | catalog                 |
| Lookup Services          | `POST`   | `/services/lookup`                                      | `usp_services_lookup`                    | catalog                 |
| Service Feed             | `GET`    | `/services/feed`                                        | `usp_services_feed`                      | catalog                 |
| Create Feed Subscription | `POST`   | `/services/feed/subscriptions`                          | `usp_services_feed_subscribe`            | catalog (subscriptions) |
| Get Feed Subscription    | `GET`    | `/services/feed/subscriptions/{subscription_id}`        | `usp_services_feed_subscription_get`     | catalog (subscriptions) |
| Pause Feed Subscription  | `POST`   | `/services/feed/subscriptions/{subscription_id}/pause`  | `usp_services_feed_subscription_pause`   | catalog (subscriptions) |
| Resume Feed Subscription | `POST`   | `/services/feed/subscriptions/{subscription_id}/resume` | `usp_services_feed_subscription_resume`  | catalog (subscriptions) |
| Cancel Feed Subscription | `DELETE` | `/services/feed/subscriptions/{subscription_id}`        | `usp_services_feed_unsubscribe`          | catalog (subscriptions) |

**Availability Operations:**

| Operation          | Method   | Path                             | MCP Method                 | Capability                   |
|--------------------|----------|----------------------------------|----------------------------|------------------------------|
| Query Availability | `POST`   | `/availability/query`            | `usp_availability_query`   | availability                 |
| Hold Slot          | `POST`   | `/availability/holds`            | `usp_availability_hold`    | availability (`holds: true`) |
| Release Slot       | `DELETE` | `/availability/holds/{hold_id}`  | `usp_availability_release` | availability (`holds: true`) |

**Booking Operations:**

| Operation          | Method   | Path                                     | MCP Method                     | Capability |
|--------------------|----------|------------------------------------------|--------------------------------|------------|
| Create Booking     | `POST`   | `/bookings`                              | `usp_bookings_create`          | bookings   |
| Get Booking        | `GET`    | `/bookings/{booking_id}`                 | `usp_bookings_get`             | bookings   |
| Update Booking     | `PUT`    | `/bookings/{booking_id}`                 | `usp_bookings_update`          | bookings   |
| Confirm Booking    | `POST`   | `/bookings/{booking_id}/confirm`         | `usp_bookings_confirm`         | bookings (business-initiated; not a platform continuation method) |
| Cancel Booking     | `POST`   | `/bookings/{booking_id}/cancel`          | `usp_bookings_cancel`          | bookings   |
| Reschedule Booking | `POST`   | `/bookings/{booking_id}/reschedule`      | `usp_bookings_reschedule`      | bookings   |
| Confirm Payment    | `POST`   | `/bookings/{booking_id}/confirm-payment` | `usp_bookings_confirm_payment` | bookings   |

**Extension Operations (Waitlist):**

| Operation             | Method   | Path                           | MCP Method              | Capability |
|-----------------------|----------|--------------------------------|-------------------------|------------|
| Join Waitlist         | `POST`   | `/waitlist`                    | `usp_waitlist_join`     | waitlist   |
| List Waitlist Entries | `POST`   | `/waitlist/list`               | `usp_waitlist_list`     | waitlist   |
| Get Waitlist Entry    | `GET`    | `/waitlist/{entry_id}`         | `usp_waitlist_get`      | waitlist   |
| Leave Waitlist        | `DELETE` | `/waitlist/{entry_id}`         | `usp_waitlist_leave`    | waitlist   |
| Accept Waitlist Offer | `POST`   | `/waitlist/{entry_id}/accept`  | `usp_waitlist_accept`   | waitlist   |
| Decline Waitlist Offer| `POST`   | `/waitlist/{entry_id}/decline` | `usp_waitlist_decline`  | waitlist   |

**Extension Operations (Booking Questions):**

| Operation                | Method | Path                                        | MCP Method                                | Capability        |
|--------------------------|--------|---------------------------------------------|-------------------------------------------|-------------------|
| Check Booking Eligibility | `POST` | `/services/{service_id}/eligibility-checks` | `usp_booking_questions_check_eligibility` | booking_questions |

**Discovery Operations (Optional):**

| Operation              | Method   | Path                        | MCP Method                     | Capability           |
|------------------------|----------|-----------------------------|--------------------------------|----------------------|
| Register Business      | `POST`   | `/registry/businesses`      | `usp_registry_register`        | discovery (optional) |
| Search Businesses      | `POST`   | `/registry/search_business` | `usp_registry_search_business` | discovery (optional) |
| Search Services        | `POST`   | `/registry/search_services` | `usp_registry_search_services` | discovery (optional) |
| Get Registration       | `GET`    | `/registry/businesses/{id}` | `usp_registry_get`             | discovery (optional) |
| Update Registration    | `PUT`    | `/registry/businesses/{id}` | `usp_registry_update`          | discovery (optional) |
| Delete Registration    | `DELETE` | `/registry/businesses/{id}` | `usp_registry_delete`          | discovery (optional) |

---

## 13. IANA Considerations

This document has no IANA actions at this time.

USP uses reverse-domain notation for namespace governance (
see [Section 2.5](#25-namespace-governance)), which does not require IANA
registry allocation. The `dev.usp-protocol.*` namespace is governed by the USP body.
Vendor namespaces are self-allocated via domain ownership.

If USP advances to Standards Track, future versions may request IANA
registration of:

- The `/.well-known/usp` well-known URI (per [RFC 8615])
- The `USP-Agent` HTTP header field
- The `USP-Correlation-Id` HTTP header field
- A USP capability namespace registry

---

## 14. References

### 14.1 Normative References

- **[RFC 2119]** Bradner, S., "Key words for use in RFCs to Indicate Requirement
  Levels", BCP 14, RFC 2119, DOI 10.17487/RFC2119, March
  1997. https://www.rfc-editor.org/rfc/rfc2119
- **[RFC 3339]** Klyne, G. and C. Newman, "Date and Time on the Internet:
  Timestamps", RFC 3339, DOI 10.17487/RFC3339, July
  2002. https://www.rfc-editor.org/rfc/rfc3339
- **[RFC 5246]** Dierks, T. and E. Rescorla, "The Transport Layer Security (TLS)
  Protocol Version 1.2", RFC 5246, DOI 10.17487/RFC5246, August
  2008. https://www.rfc-editor.org/rfc/rfc5246
- **[RFC 6890]** Cotton, M., Vegoda, L., Bonica, R., Ed., and B. Haberman,
  "Special-Purpose IP Address Registries", BCP 153, RFC 6890, DOI
  10.17487/RFC6890, April 2013. https://www.rfc-editor.org/rfc/rfc6890
- **[RFC 6749]** Hardt, D., Ed., "The OAuth 2.0 Authorization Framework", RFC
  6749, DOI 10.17487/RFC6749, October
  2012. https://www.rfc-editor.org/rfc/rfc6749
- **[RFC 6750]** Jones, M. and D. Hardt, "The OAuth 2.0 Authorization Framework:
  Bearer Token Usage", RFC 6750, DOI 10.17487/RFC6750, October
  2012. https://www.rfc-editor.org/rfc/rfc6750
- **[RFC 7009]** Lodderstedt, T., Ed., Dronia, S., and M. Scurtescu, "OAuth 2.0
  Token Revocation", RFC 7009, DOI 10.17487/RFC7009, August
  2013. https://www.rfc-editor.org/rfc/rfc7009
- **[RFC 7517]** Jones, M., "JSON Web Key (JWK)", RFC 7517, DOI
  10.17487/RFC7517, May 2015. https://www.rfc-editor.org/rfc/rfc7517
- **[RFC 7519]** Jones, M., Bradley, J., and N. Sakimura, "JSON Web Token (JWT)
  ", RFC 7519, DOI 10.17487/RFC7519, May
  2015. https://www.rfc-editor.org/rfc/rfc7519
- **[RFC 7617]** Reschke, J., "The 'Basic' HTTP Authentication Scheme", RFC
  7617, DOI 10.17487/RFC7617, September
  2015. https://www.rfc-editor.org/rfc/rfc7617
- **[RFC 7636]** Sakimura, N., Ed., Bradley, J., and N. Agarwal, "Proof Key for
  Code Exchange by OAuth Public Clients", RFC 7636, DOI 10.17487/RFC7636,
  September 2015. https://www.rfc-editor.org/rfc/rfc7636
- **[RFC 7638]** Jones, M. and N. Sakimura, "JSON Web Key (JWK) Thumbprint",
  RFC 7638, DOI 10.17487/RFC7638, September
  2015. https://www.rfc-editor.org/rfc/rfc7638
- **[RFC 7800]** Jones, M., Bradley, J., and H. Tschofenig, "Proof-of-Possession
  Key Semantics for JSON Web Tokens (JWTs)", RFC 7800, DOI 10.17487/RFC7800,
  April 2016. https://www.rfc-editor.org/rfc/rfc7800
- **[RFC 8174]** Leiba, B., "Ambiguity of Uppercase vs Lowercase in RFC 2119 Key
  Words", BCP 14, RFC 8174, DOI 10.17487/RFC8174, May
  2017. https://www.rfc-editor.org/rfc/rfc8174
- **[RFC 8414]** Jones, M., Sakimura, N., and J. Bradley, "OAuth 2.0
  Authorization Server Metadata", RFC 8414, DOI 10.17487/RFC8414, June
  2018. https://www.rfc-editor.org/rfc/rfc8414
- **[RFC 8446]** Rescorla, E., "The Transport Layer Security (TLS) Protocol
  Version 1.3", RFC 8446, DOI 10.17487/RFC8446, August
  2018. https://www.rfc-editor.org/rfc/rfc8446
- **[RFC 8615]** Nottingham, M., "Well-Known Uniform Resource Identifiers (
  URIs)", RFC 8615, DOI 10.17487/RFC8615, May
  2019. https://www.rfc-editor.org/rfc/rfc8615
- **[RFC 8785]** Rundgren, A., Jordan, B., and S. Erdtman, "JSON
  Canonicalization Scheme (JCS)", RFC 8785, DOI 10.17487/RFC8785, June
  2020. https://www.rfc-editor.org/rfc/rfc8785
- **[RFC 8941]** Nottingham, M. and P-H. Kamp, "Structured Field Values for
  HTTP", RFC 8941, DOI 10.17487/RFC8941, February
  2021. https://www.rfc-editor.org/rfc/rfc8941
- **[RFC 9110]** Fielding, R., Ed., Nottingham, M., Ed., and J. Reschke, Ed., "
  HTTP Semantics", STD 97, RFC 9110, DOI 10.17487/RFC9110, June
  2022. https://www.rfc-editor.org/rfc/rfc9110
- **[RFC 9207]** Meyer zu Selhausen, K. and D. Fett, "OAuth 2.0 Authorization
  Server Issuer Identification", RFC 9207, DOI 10.17487/RFC9207, March
  2022. https://www.rfc-editor.org/rfc/rfc9207
- **[RFC 9421]** Backman, A., Ed., Richer, J., Ed., and M. Sporny, "HTTP Message
  Signatures", RFC 9421, DOI 10.17487/RFC9421, February
  2024. https://www.rfc-editor.org/rfc/rfc9421
- **[RFC 9449]** Fett, D., Campbell, B., Bradley, J., Lodderstedt, T., Jones,
  M., and D. Waite, "OAuth 2.0 Demonstrating Proof of Possession (DPoP)", RFC
  9449, DOI 10.17487/RFC9449, September
  2023. https://www.rfc-editor.org/rfc/rfc9449
- **[RFC 9457]** Nottingham, M., Wilde, E., and S. Dalal, "Problem Details for
  HTTP APIs", RFC 9457, DOI 10.17487/RFC9457, July
  2023. https://www.rfc-editor.org/rfc/rfc9457
- **[RFC 9530]** Polli, R. and L. Pardue, "Digest Fields", RFC 9530, DOI
  10.17487/RFC9530, February 2024. https://www.rfc-editor.org/rfc/rfc9530
- **[ISO 8601]** International Organization for Standardization, "Date and
  time - Representations for information interchange", ISO 8601:
  2019. https://www.iso.org/standard/70907.html
- **[draft-ietf-httpapi-idempotency-key-header]** Dalal, S. and J. Desrosiers, "
  The Idempotency-Key HTTP Header Field",
  Internet-Draft. https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
- **[draft-ietf-httpapi-ratelimit-headers]** Polli, R. and A. Martinez, "
  RateLimit Fields for HTTP",
  Internet-Draft. https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/

### 14.2 Informative References

- **[RFC 5545]** Desruisseaux, B., Ed., "Internet Calendaring and Scheduling
  Core Object Specification (iCalendar)", RFC 5545, DOI 10.17487/RFC5545,
  September 2009. https://www.rfc-editor.org/rfc/rfc5545
- **[RFC 5546]** Daboo, C., Ed., "iCalendar Transport-Independent
  Interoperability Protocol (iTIP)", RFC 5546, DOI 10.17487/RFC5546, December
  2009. https://www.rfc-editor.org/rfc/rfc5546
- **[RFC 6638]** Daboo, C. and B. Desruisseaux, "Scheduling Extensions to
  CalDAV", RFC 6638, DOI 10.17487/RFC6638, June
  2012. https://www.rfc-editor.org/rfc/rfc6638
- **[RFC 7986]** Daboo, C., "New Properties for iCalendar", RFC 7986, DOI
  10.17487/RFC7986, October 2016. https://www.rfc-editor.org/rfc/rfc7986
- **[OpenActive]** OpenActive Community Group, "Open Booking API 1.0 CR3", W3C
  Community Group
  Report. https://openactive.io/open-booking-api/EditorsDraft/1.0CR3/
- **[A2A]** Agent-to-Agent Protocol. https://a2a-protocol.org/latest/
- **[MCP]** Model Context
  Protocol. https://modelcontextprotocol.io/docs/getting-started/intro
- **[schema.org/Service]** schema.org, "Service
  Type". https://schema.org/Service
- **[UCP]** Universal Commerce Protocol, "UCP Specification", Version
  2026-08-25. https://ucp.dev/latest/specification/overview/
- **[RFC 4791]** Daboo, C., Desruisseaux, B., and L. Dusseault, "Calendaring
  Extensions to WebDAV (CalDAV)", RFC 4791, DOI 10.17487/RFC4791, March
  2007. https://www.rfc-editor.org/rfc/rfc4791
- **[Google Calendar FreeBusy API]** Google, "Freebusy: query", Google Calendar
  API
  Reference. https://developers.google.com/calendar/api/v3/reference/freebusy/query
- **[Microsoft Graph getSchedule]** Microsoft, "Get free/busy schedule of
  users and resources", Microsoft Graph API
  Reference. https://learn.microsoft.com/en-us/graph/api/calendar-getschedule

---

## Appendix A. Future Vertical Considerations (Informative)

This appendix is non-normative.

The core verticals defined in [Section 1.3.1](#131-core-verticals) cover the
most common scheduling domains. The following additional domains have been
identified as candidates for future standardization. They are documented here to
guide vendors defining custom verticals ([Section 1.3.2](#132-custom-verticals))
and to promote namespace convergence across the ecosystem.

Vendors implementing services in these domains **SHOULD** use the custom
vertical mechanism (reverse-domain notation) until these verticals are promoted
to core status. Platforms encountering services with these verticals **SHOULD**
fall back to treating the service as an `appointment` type for basic scheduling
operations, as described in [Section 1.3.2](#132-custom-verticals).

### A.1 Candidate Verticals

| Vertical       | Description                                                                                                                   | Examples                                                         | Key Differences from Core                                          |
|----------------|-------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------|--------------------------------------------------------------------|
| `event`        | A ticketed one-time event with complex capacity models (tiers, seating maps, general admission).                              | Concerts, conferences, theater, sporting events                  | Ticket tiers, seating maps, general admission vs. reserved seating |
| `course`       | A multi-session educational or training program spanning multiple dates with enrollment, progression, and completion.         | University courses, certification programs, multi-week workshops | Series management, enrollment caps, session progression            |
| `healthcare`   | A clinical appointment with domain-specific requirements such as insurance verification, referrals, and intake forms.         | Doctor visits, telehealth, lab work, dental procedures           | Insurance, referrals, HIPAA compliance, intake workflows           |
| `tour`         | A time-bound guided experience combining group capacity with location, route, and potentially weather-dependent availability. | City tours, wine tastings, adventure activities, museum tours    | Route/location, equipment, weather dependencies                    |

### A.2 Promotion Criteria

A vertical **MAY** be promoted from this appendix to core status in a future
version of USP when:

1. At least two independent implementations exist using the vertical via the
   custom vertical mechanism ([Section 1.3.2](#132-custom-verticals)).
2. The additional schema fields and behavioral semantics are documented in a
   published specification.
3. The scheduling semantics cannot be adequately modeled by one of the existing
   core verticals with category differentiation alone.

---

## Appendix B. Namespace Authority Migration (Informative)

USP `2026-08-20` makes a breaking hard cutover to an authority controlled by
the project. Implementations do not dual-accept the previous names. They must
move capability keys and all advertised `spec`, `schema`, and problem `type`
URIs in one coordinated release.

| Before `2026-08-20` | From `2026-08-20` |
|---|---|
| `dev.usp.*` | `dev.usp-protocol.*` |
| `https://usp.dev` | `https://usp-protocol.dev` |
| `/services/rest.openapi.json` | `/schemas/openapi/usp-rest.json` |
| `/services/mcp.openrpc.json` | `/schemas/openrpc/usp-mcp.json` |
| `/problems/{slug}` | `/errors/{kebab-case-slug}` |
| `/spec/{date}#{fragment}` | `/specification#{canonical-fragment}` |

The old identifiers in this table are historical migration information only.
They are not valid aliases in the `2026-08-20` protocol version.

---

## Authors' Addresses

*To be determined.*

[UCP]: https://ucp.dev/latest/specification/overview/

[RFC 2119]: https://www.rfc-editor.org/rfc/rfc2119

[RFC 3339]: https://www.rfc-editor.org/rfc/rfc3339

[RFC 5246]: https://www.rfc-editor.org/rfc/rfc5246

[RFC 6749]: https://www.rfc-editor.org/rfc/rfc6749

[RFC 6749 §10.12]: https://www.rfc-editor.org/rfc/rfc6749#section-10.12

[RFC 6750]: https://www.rfc-editor.org/rfc/rfc6750
[RFC 6890]: https://www.rfc-editor.org/rfc/rfc6890

[RFC 7009]: https://www.rfc-editor.org/rfc/rfc7009

[RFC 7517]: https://www.rfc-editor.org/rfc/rfc7517

[RFC 7617]: https://www.rfc-editor.org/rfc/rfc7617

[RFC 7636]: https://www.rfc-editor.org/rfc/rfc7636

[RFC 8174]: https://www.rfc-editor.org/rfc/rfc8174

[RFC 8414]: https://www.rfc-editor.org/rfc/rfc8414

[RFC 8414 §3.3]: https://www.rfc-editor.org/rfc/rfc8414#section-3.3

[RFC 8446]: https://www.rfc-editor.org/rfc/rfc8446

[RFC 8615]: https://www.rfc-editor.org/rfc/rfc8615

[RFC 8941]: https://www.rfc-editor.org/rfc/rfc8941

[RFC 9110]: https://www.rfc-editor.org/rfc/rfc9110

[RFC 9207]: https://www.rfc-editor.org/rfc/rfc9207

[RFC 7519]: https://www.rfc-editor.org/rfc/rfc7519
[RFC 7638]: https://www.rfc-editor.org/rfc/rfc7638
[RFC 7800]: https://www.rfc-editor.org/rfc/rfc7800
[RFC 8037]: https://www.rfc-editor.org/rfc/rfc8037
[RFC 8785]: https://www.rfc-editor.org/rfc/rfc8785
[RFC 9421]: https://www.rfc-editor.org/rfc/rfc9421

[RFC 9449]: https://www.rfc-editor.org/rfc/rfc9449

[RFC 9457]: https://www.rfc-editor.org/rfc/rfc9457

[RFC 9530]: https://www.rfc-editor.org/rfc/rfc9530

[ISO 8601]: https://www.iso.org/standard/70907.html
