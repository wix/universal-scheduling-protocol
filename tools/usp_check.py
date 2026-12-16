#!/usr/bin/env python3
"""Conformance checks for the USP specification repository.

Five subcommands, each useful on its own:

  schemas   Parse every JSON artefact, compile every file under schemas/ as a
            JSON Schema, assert the protocol version literal agrees across
            the five places that assert this repository's version identity,
            and instance-validate the §7.2 UCP profile examples against
            business_schema.

  refs      Resolve every $ref two ways - by JSON Schema $id base-URI rules and
            by filesystem path - and fail when the two disagree. Every $id under
            schemas/ declares a directory (services/, platform/) that the flat
            on-disk layout does not have, so a cross-level $ref can resolve on
            one strategy and 404 on the other. Also reports unreferenced $defs
            and enforces the CLAUDE.md rule that binding components.schemas
            entries are thin single $refs.

  vectors   Validate tests/vectors/ against the schemas, recompute every
            published JCS digest, and assert each vector's reject_code and id
            are actually reachable from the normative text. Booking-questions
            wire, eval, flow, and compose vectors are recomputed by
            usp_booking_questions.py, which also validates fixtures and the
            docs/requirement-evidence/ registries. --expand <id> prints the
            expanded cases of one compose vector.

  authority Enforce the owned origin and capability namespace, canonical URL
            layout, published artifact coverage, playground scenario
            reachability, problem
            pages, and stale-identifier absence.

  coherence Catch the three drifts that read as healthy prose: a field table
            naming a field its cited $def does not have, a binding growing an
            operation the other binding or §12 never hears about, and a binding
            emitting an error code the §9.4 matrix does not define. Each is
            invisible to review because each document is self-consistent.

Accepted pre-existing failures live one per line in tools/known-issues.txt.
That file is an explicit, reviewable debt ledger - not a suppression flag - and
emptying it is the acceptance criterion for the hygiene commit that closes the
last of them.
"""

from __future__ import annotations

import argparse
import base64
import functools
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

import usp_booking_questions as bq

REPO = Path(__file__).resolve().parent.parent
KNOWN_ISSUES = Path(__file__).resolve().parent / "known-issues.txt"

SCHEMA_DIR = REPO / "schemas"
OPENAPI = REPO / "openapi" / "usp-rest.json"
OPENRPC = REPO / "openrpc" / "usp-mcp.json"
SPEC = REPO / "specification.md"
README = REPO / "README.md"
ROADMAP = REPO / "site-docs" / "roadmap.md"
SITE = REPO / "site"
USP_ORIGIN = "https://usp-protocol.dev"

# JSON trees that must parse. Globs are relative to the repository root.
PARSE_GLOBS = [
    "schemas/*.json",
    "openapi/*.json",
    "openrpc/*.json",
    "docs/*.json",
    "docs/requirement-evidence/*.json",
    "site-docs/playground/scenarios/*.json",
]

# Binding-local schemas with no upstream $def in schemas/. These are the only
# sanctioned exceptions to the CLAUDE.md "thin $ref" rule: they describe MCP
# envelope shapes, not domain data, so there is nothing in schemas/ to point at.
BINDING_LOCAL_SCHEMAS = {
    "McpAuthorization",
    "McpUspMetaPublic",
    "McpUspMetaPrivilegedPlatform",
    "McpUspMetaPrivilegedPlatformNoIdempotency",
    "McpUspMetaPrivilegedScoped",
    "McpUspMetaPrivilegedScopedNoIdempotency",
}

# $defs that are deliberately informative - published for implementers to read
# rather than to be $ref'd from anywhere. Distinct from tools/known-issues.txt,
# which records debt that is meant to be paid off.
INFORMATIVE_DEFS = {
    ("calendar_freebusy.json", "CalendarProviderConfig"),
}

# $refs pointing outside this repository are recorded, never resolved.
EXTERNAL_REF_PREFIXES = ("https://ucp.dev/", "http://ucp.dev/")

USP_SCHEMA_BASE = f"{USP_ORIGIN}/schemas/"

# The reserved dev.usp-protocol.* names. Checked two ways: they must appear in the
# published namespace registry (authority), and they must satisfy every propertyNames
# pattern that governs a capability or service key map (schemas). The second is what a
# namespace rename breaks silently -- the 2026-08-20 cutover to dev.usp-protocol.* left
# these patterns hyphen-hostile, so the profile the specification tells implementers to
# publish did not validate against the specification's own schema.
RESERVED_NAMESPACE_NAMES = {
    "dev.usp-protocol.services",
    "dev.usp-protocol.services.catalog",
    "dev.usp-protocol.services.catalog.subscriptions",
    "dev.usp-protocol.services.availability",
    "dev.usp-protocol.services.bookings",
    "dev.usp-protocol.services.paid_bookings",
    "dev.usp-protocol.services.waitlist",
    "dev.usp-protocol.services.booking_questions",
    "dev.usp-protocol.discovery.registry",
    "dev.usp-protocol.platform.calendar_freebusy",
}

# Third-party namespaces the specification's own examples use, which the same patterns
# govern whenever a profile carries them alongside ours.
FOREIGN_NAMESPACE_NAMES = {
    "dev.ucp.shopping",
    "dev.ucp.shopping.checkout",
    "dev.ucp.shopping.order",
    "dev.ucp.common.payment.terms",
    "dev.ucp.common.identity_linking",
    "com.stripe.payments",
}


class Findings:
    """Collects failures, filtering those listed in tools/known-issues.txt."""

    def __init__(self) -> None:
        self.failures: list[str] = []
        self.suppressed: list[str] = []
        self.known = self._load_known()

    @staticmethod
    def _load_known() -> set[str]:
        if not KNOWN_ISSUES.exists():
            return set()
        out = set()
        for line in KNOWN_ISSUES.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                out.add(line)
        return out

    def fail(self, key: str, message: str) -> None:
        if key in self.known:
            self.suppressed.append(f"{key}: {message}")
        else:
            self.failures.append(f"{key}: {message}")

    def report(self, check: str) -> int:
        for line in self.suppressed:
            print(f"  known-issue  {line}")
        for line in self.failures:
            print(f"  FAIL  {line}")
        if self.failures:
            print(f"{check}: {len(self.failures)} failure(s), "
                  f"{len(self.suppressed)} known issue(s)")
            return 1
        print(f"{check}: ok ({len(self.suppressed)} known issue(s))")
        return 0


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def rel(path: Path) -> str:
    return str(path.relative_to(REPO))


def iter_json_files() -> list[Path]:
    seen: list[Path] = []
    for pattern in PARSE_GLOBS:
        seen.extend(sorted(REPO.glob(pattern)))
    return seen


def walk(node, pointer: str = ""):
    """Yield (json_pointer, value) for every node in a JSON document."""
    yield pointer, node
    if isinstance(node, dict):
        for key, value in node.items():
            token = key.replace("~", "~0").replace("/", "~1")
            yield from walk(value, f"{pointer}/{token}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from walk(value, f"{pointer}/{index}")


def resolve_pointer(doc, pointer: str):
    """Resolve an RFC 6901 JSON Pointer. Raises KeyError when absent."""
    if pointer in ("", "#"):
        return doc
    node = doc
    for token in pointer.lstrip("#").lstrip("/").split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(node, list):
            node = node[int(token)]
        elif isinstance(node, dict):
            node = node[token]
        else:
            raise KeyError(pointer)
    return node


def usp_uri_to_paths(uri: str) -> list[Path]:
    """Map a canonical USP schema URI onto candidate on-disk files.

    The published $id values carry directory segments (services/, platform/)
    that the flat schemas/ directory does not have, so both forms are tried.
    """
    tail = uri[len(USP_SCHEMA_BASE):]
    candidates = [SCHEMA_DIR / tail]
    if "/" in tail:
        candidates.append(SCHEMA_DIR / tail.rsplit("/", 1)[1])
    return candidates


# --------------------------------------------------------------------------
# check: schemas
# --------------------------------------------------------------------------

def read_version_literals() -> dict[str, str]:
    """The five places that assert this repository's version identity."""
    out: dict[str, str] = {}

    for label, path in (("specification.md", SPEC), ("README.md", README)):
        match = re.search(r"^\*\*Version:\*\*\s*`([^`]+)`", path.read_text(), re.M)
        out[label] = match.group(1) if match else "<missing>"

    for label, path in (("openapi", OPENAPI), ("openrpc", OPENRPC)):
        out[label] = json.loads(path.read_text()).get("info", {}).get("version", "<missing>")

    # First data row of the roadmap's Version History table is the current one.
    roadmap = "<missing>"
    rows = re.findall(r"^\|\s*`([0-9]{4}-[0-9]{2}-[0-9]{2})`\s*\|", ROADMAP.read_text(), re.M)
    if rows:
        roadmap = rows[0]
    out["site-docs/roadmap.md"] = roadmap
    return out


def check_schemas(findings: Findings) -> None:
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        print("  jsonschema not installed; run: pip install -r requirements-dev.txt",
              file=sys.stderr)
        findings.fail("SCHEMAS:dependency", "jsonschema is not installed")
        return

    for path in iter_json_files():
        try:
            doc = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            findings.fail(f"PARSE:{rel(path)}", f"invalid JSON: {exc}")
            continue
        if path.parent == SCHEMA_DIR:
            try:
                Draft202012Validator.check_schema(doc)
            except Exception as exc:  # noqa: BLE001 - surface any validator complaint
                findings.fail(f"SCHEMA:{rel(path)}", f"not a valid JSON Schema: {exc}")

    # Internal anchors: a link to a section that does not exist reads as a
    # working cross-reference and silently goes nowhere.
    spec = SPEC.read_text()
    headings = set()
    for line in spec.splitlines():
        match = re.match(r"^#{2,6}\s+(.*)$", line)
        if match:
            slug = re.sub(r"[^\w\s-]", "", match.group(1).strip().lower())
            headings.add("#" + re.sub(r"\s+", "-", slug))
    for anchor in sorted(set(re.findall(r"\]\((#[a-z0-9-]+)\)", spec)) - headings):
        findings.fail(f"ANCHOR:{anchor}",
                      f"specification.md links to {anchor}, which matches no heading")

    versions = read_version_literals()
    distinct = set(versions.values())
    if len(distinct) != 1:
        detail = ", ".join(f"{k}={v}" for k, v in versions.items())
        findings.fail("VERSION:mismatch",
                      f"version identity disagrees across artefacts: {detail}")

    check_namespace_key_patterns(findings)
    check_section_72_profile_examples(findings)
    check_availability_ranking(findings)


def check_namespace_key_patterns(findings: Findings) -> None:
    """Every reserved capability/service name satisfies the patterns that gate it.

    A propertyNames pattern on a capability or service map is a wire contract: a name it
    rejects cannot appear as a key in a conforming profile, whatever the prose says.
    """
    usp = json.loads((SCHEMA_DIR / "usp.json").read_text())
    names = sorted(RESERVED_NAMESPACE_NAMES | FOREIGN_NAMESPACE_NAMES)

    sites = 0
    for pointer, node in walk(usp):
        if not isinstance(node, dict):
            continue
        constraint = node.get("propertyNames")
        if not isinstance(constraint, dict) or "pattern" not in constraint:
            continue
        if not pointer.endswith(("/services", "/capabilities")):
            continue
        sites += 1
        pattern = re.compile(constraint["pattern"])
        for name in names:
            if not pattern.fullmatch(name):
                findings.fail(f"NAMEPATTERN:{pointer}",
                              f"propertyNames pattern {constraint['pattern']!r} rejects "
                              f"the reserved name {name!r}")

    if not sites:
        findings.fail("NAMEPATTERN:coverage",
                      "no capability or service propertyNames constraint found in usp.json; "
                      "this check silently stopped covering anything")


JSON_FENCE = re.compile(r"```json\n(.*?)```", re.S)
SITE_UCP_NATIVE = REPO / "site-docs" / "deployment-modes" / "ucp-native.md"
UCP_PIN = "2026-08-25"
DEPOSIT_VECTORS = (
    ("106-ucp-native-fixed-deposit", "fixed"),
    ("107-ucp-native-percentage-deposit", "percentage"),
)


def checkout_total(checkout: dict) -> int | None:
    for entry in checkout.get("totals") or []:
        if isinstance(entry, dict) and entry.get("type") == "total":
            amount = entry.get("amount")
            return amount if isinstance(amount, int) else None
    return None


def selected_term(checkout: dict) -> dict | None:
    payment = checkout.get("payment") or {}
    selected = payment.get("selected_term_id")
    terms = [t for t in (payment.get("terms") or []) if isinstance(t, dict)]
    matches = [t for t in terms if t.get("id") == selected]
    if len(matches) != 1:
        return None
    return matches[0]


def schedule_amount(schedule: dict) -> int | None:
    amount = schedule.get("amount")
    return amount if isinstance(amount, int) else None


def check_paid_ucp_pin(findings: Findings, key: str, ucp: dict) -> None:
    """Paid UCP-Native profiles must pin checkout and order at 2026-08-25."""
    if ucp.get("version") != UCP_PIN:
        findings.fail(key, f"ucp.version must be {UCP_PIN}, got {ucp.get('version')!r}")
    caps = ucp.get("capabilities") or {}
    for name in ("dev.ucp.shopping.checkout", "dev.ucp.shopping.order"):
        entries = caps.get(name)
        if not isinstance(entries, list) or not entries:
            findings.fail(key, f"paid profile omits {name}")
            continue
        versions = {entry.get("version") for entry in entries if isinstance(entry, dict)}
        if versions != {UCP_PIN}:
            findings.fail(key, f"{name} versions {sorted(versions)} must be exactly {UCP_PIN}")
    if "dev.ucp.common.payment.terms" in caps:
        terms = (caps.get("dev.ucp.common.payment.terms") or [{}])[0]
        parents = terms.get("extends") if isinstance(terms, dict) else None
        if isinstance(parents, str):
            parents = [parents]
        required = {"dev.ucp.shopping.checkout", "dev.ucp.shopping.order"}
        if not isinstance(parents, list) or not required.issubset(set(parents)):
            findings.fail(key, "payment.terms must extend both checkout and order")


def validate_deposit_pair(findings: Findings, key: str, checkout: dict, order: dict,
                          deposit_kind: str) -> None:
    if "split_payments" in checkout or "split_payments" in order:
        findings.fail(key, "deposit examples must not include split_payments")
    total = checkout_total(checkout)
    if total is None:
        findings.fail(key, "checkout totals must include a type=total integer amount")
        return
    term = selected_term(checkout)
    terms = (checkout.get("payment") or {}).get("terms") or []
    if len(terms) != 1 or term is None:
        findings.fail(key, "checkout must have exactly one selected term")
        return
    schedules = term.get("schedules") or []
    if len(schedules) != 2:
        findings.fail(key, "deposit term must have exactly two schedules")
        return
    amounts = [schedule_amount(s) for s in schedules]
    if any(a is None for a in amounts):
        findings.fail(key, "every schedule amount must be a business-computed integer")
        return
    if sum(amounts) != total:
        findings.fail(key, f"schedule amounts {amounts} must sum to checkout total {total}")
    immediate = [s for s in schedules if s.get("type") == "immediate"]
    balance = [s for s in schedules if s.get("type") != "immediate"]
    if len(immediate) != 1 or not isinstance(immediate[0].get("amount"), int) \
            or immediate[0]["amount"] <= 0:
        findings.fail(key, "term must have exactly one positive immediate schedule")
    if len(balance) != 1:
        findings.fail(key, "term must have exactly one at-service balance schedule")
    else:
        due = balance[0].get("due_at")
        slot_start = ((checkout.get("booking") or {}).get("slot") or {}).get("start")
        if not due or due != slot_start:
            findings.fail(key, "balance due_at must equal the booked slot start")
        if immediate and immediate[0]["amount"] >= total:
            findings.fail(key, "immediate amount must be less than checkout total")
    if deposit_kind == "percentage":
        catalog = checkout.get("catalog_deposit") or {}
        if catalog.get("type") != "percentage":
            findings.fail(key, "percentage example must record catalog_deposit.type=percentage")
        if "formula" in str(immediate[0].get("amount")):
            findings.fail(key, "percentage amount must be computed by the business, not a formula")
    accepted = ((order.get("payment") or {}).get("accepted_term") or {})
    if accepted != term:
        findings.fail(key, "order.payment.accepted_term must equal the selected checkout term")
    order_total = checkout_total(order)
    if order_total is not None and order_total != total:
        findings.fail(key, "order total must equal checkout total")


def labeled_json_fence(markdown: str, label: str) -> dict | None:
    pattern = re.compile(
        rf"^#+ {re.escape(label)}\s*$.*?```json\n(.*?)```",
        re.M | re.S,
    )
    match = pattern.search(markdown)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def check_deposit_examples(findings: Findings) -> None:
    spec = SPEC.read_text()
    site = SITE_UCP_NATIVE.read_text() if SITE_UCP_NATIVE.is_file() else ""
    for vid, kind in DEPOSIT_VECTORS:
        path = REPO / "tests" / "vectors" / "flow" / f"{vid}.json"
        if not path.is_file():
            findings.fail(f"DEPOSIT:{vid}", f"missing {rel(path)}")
            continue
        vector = json.loads(path.read_text())
        checkout = vector.get("checkout")
        order = vector.get("order")
        if not isinstance(checkout, dict) or not isinstance(order, dict):
            findings.fail(f"DEPOSIT:{vid}", "vector must carry checkout and order objects")
            continue
        validate_deposit_pair(findings, f"DEPOSIT:{vid}", checkout, order, kind)
        label = "Fixed deposit" if kind == "fixed" else "Percentage deposit"
        for source_name, markdown in (("specification.md", spec), ("ucp-native.md", site)):
            published = labeled_json_fence(markdown, label)
            if published is None:
                findings.fail(f"DEPOSIT:{vid}:{source_name}",
                              f"missing labeled {label} json example")
                continue
            if published.get("checkout") != checkout or published.get("order") != order:
                findings.fail(f"DEPOSIT:{vid}:{source_name}",
                              "labeled example must match the vector checkout and order bytes")



def markdown_slice(text: str, start_pattern: str, end_pattern: str) -> str | None:
    """Return the body after a heading match, up to the next heading match."""
    start = re.search(start_pattern, text, re.M)
    if not start:
        return None
    rest = text[start.end():]
    end = re.search(end_pattern, rest, re.M)
    return rest[:end.start()] if end else rest


def parsed_json_fences(markdown: str) -> list[tuple[int, object | None, str | None]]:
    """Each ```json fence as (1-based index, parsed value or None, error)."""
    out = []
    for index, body in enumerate(JSON_FENCE.findall(markdown), start=1):
        try:
            out.append((index, json.loads(body), None))
        except json.JSONDecodeError as exc:
            out.append((index, None, str(exc)))
    return out


def ucp_profile_instances(fences: list[tuple[int, object | None, str | None]]) -> list[tuple[int, dict]]:
    docs = []
    for index, parsed, _error in fences:
        if isinstance(parsed, dict) and isinstance(parsed.get("ucp"), dict):
            docs.append((index, parsed))
    return docs


def business_schema_validator():
    """Draft 2020-12 validator for usp.json business_schema, with $id registry."""
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    profile = json.loads((SCHEMA_DIR / "profile.json").read_text())
    usp = json.loads((SCHEMA_DIR / "usp.json").read_text())
    registry = Registry().with_resources(
        (uri, Resource.from_contents(doc))
        for uri, doc in (
            (f"{USP_SCHEMA_BASE}profile.json", profile),
            (f"{USP_SCHEMA_BASE}usp.json", usp),
        )
    )
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$ref": f"{USP_SCHEMA_BASE}usp.json#/$defs/business_schema",
    }
    return Draft202012Validator(schema, registry=registry)


def check_section_72_profile_examples(findings: Findings) -> None:
    """The published §7.2 UCP profiles must instance-validate as business_schema."""
    spec = SPEC.read_text()
    section = markdown_slice(spec, r"^### 7\.2\b", r"^### ")
    if section is None:
        findings.fail("EXAMPLE72:section",
                      "specification.md has no ### 7.2 heading; cannot validate profile examples")
        return

    fences = parsed_json_fences(section)
    for index, _parsed, error in fences:
        if error is not None:
            findings.fail(f"EXAMPLE72:parse:{index}",
                          f"§7.2 json fence {index} is not valid JSON: {error}")
            return

    profiles = ucp_profile_instances(fences)
    if len(profiles) < 2:
        findings.fail("EXAMPLE72:count",
                      f"§7.2 must contain at least two json documents with a top-level ucp object "
                      f"(paid and free-service profiles); found {len(profiles)}")
        return

    try:
        validator = business_schema_validator()
    except ImportError as exc:
        findings.fail("EXAMPLE72:dependency",
                      f"jsonschema/referencing is required to validate §7.2 profiles: {exc}")
        return

    paid_checked = False
    for index, doc in profiles:
        errors = sorted(validator.iter_errors(doc["ucp"]), key=lambda e: list(e.path))
        if errors:
            err = errors[0]
            path = "/".join(str(p) for p in err.absolute_path) or "<root>"
            findings.fail(f"EXAMPLE72:schema:{index}",
                          f"§7.2 json fence {index} ucp object fails business_schema at {path}: "
                          f"{err.message}")
        caps = doc["ucp"].get("capabilities") or {}
        if "dev.usp-protocol.services.paid_bookings" in caps:
            paid_checked = True
            check_paid_ucp_pin(findings, f"EXAMPLE72:paid:{index}", doc["ucp"])
    if not paid_checked:
        findings.fail("EXAMPLE72:paid",
                      "§7.2 has no paid profile declaring dev.usp-protocol.services.paid_bookings")

    if not SITE_UCP_NATIVE.is_file():
        findings.fail("EXAMPLE72:site-docs",
                      f"{rel(SITE_UCP_NATIVE)} is missing; the published site would drift from §7.2")
        return

    site_section = markdown_slice(
        SITE_UCP_NATIVE.read_text(),
        r"^## Profile Registration",
        r"^## Inherited Infrastructure",
    )
    if site_section is None:
        findings.fail("EXAMPLE72:site-docs",
                      "ucp-native.md is missing the Profile Registration section that mirrors §7.2")
        return

    site_fences = parsed_json_fences(site_section)
    for index, _parsed, error in site_fences:
        if error is not None:
            findings.fail(f"EXAMPLE72:site-parse:{index}",
                          f"ucp-native.md profile json fence {index} is not valid JSON: {error}")
            return

    site_profiles = ucp_profile_instances(site_fences)
    spec_ucp = [doc["ucp"] for _index, doc in profiles]
    site_ucp = [doc["ucp"] for _index, doc in site_profiles]
    if spec_ucp != site_ucp:
        findings.fail("EXAMPLE72:site-docs",
                      "site-docs/deployment-modes/ucp-native.md profile examples do not match "
                      "the §7.2 ucp objects in specification.md")


# --------------------------------------------------------------------------
# check: refs
# --------------------------------------------------------------------------

def collect_refs() -> list[tuple[Path, str, str]]:
    """Every ($ref-bearing file, json pointer of the $ref, ref value)."""
    out = []
    for path in sorted(SCHEMA_DIR.glob("*.json")) + [OPENAPI, OPENRPC]:
        doc = json.loads(path.read_text())
        for pointer, node in walk(doc):
            if isinstance(node, dict) and isinstance(node.get("$ref"), str):
                out.append((path, pointer, node["$ref"]))
    return out


def check_refs(findings: Findings) -> None:
    docs = {}
    for path in sorted(SCHEMA_DIR.glob("*.json")) + [OPENAPI, OPENRPC]:
        docs[path] = json.loads(path.read_text())

    # Which $defs are referenced from anywhere, keyed by (resolved file, name).
    referenced: set[tuple[Path, str]] = set()

    for path, pointer, ref in collect_refs():
        if ref.startswith(EXTERNAL_REF_PREFIXES):
            continue

        file_part, _, fragment = ref.partition("#")
        fragment = fragment or ""

        if not file_part:  # internal ref
            target_path = path
        else:
            base_id = docs[path].get("$id")
            fs_candidate = (path.parent / file_part).resolve()

            if file_part.startswith(USP_SCHEMA_BASE):
                id_candidates = usp_uri_to_paths(file_part)
            elif base_id:
                id_candidates = usp_uri_to_paths(urljoin(base_id, file_part))
            else:
                # Binding files carry no $id; filesystem resolution is the only
                # applicable strategy, so the agreement check does not apply.
                id_candidates = [fs_candidate]

            id_hit = next((c for c in id_candidates if c.exists()), None)
            fs_hit = fs_candidate if fs_candidate.exists() else None

            if id_hit is None and fs_hit is None:
                findings.fail(f"REF:{rel(path)}:{ref}",
                              f"$ref at {pointer} resolves to no file "
                              f"(tried {[str(c) for c in id_candidates]})")
                continue
            if id_hit is not None and fs_hit is not None and id_hit != fs_hit:
                findings.fail(f"REF:{rel(path)}:{ref}",
                              f"$ref at {pointer} resolves differently by $id "
                              f"({rel(id_hit)}) and by path ({rel(fs_hit)})")
                continue
            if id_hit is None:
                findings.fail(f"REF:{rel(path)}:{ref}",
                              f"$ref at {pointer} resolves on the filesystem but not "
                              f"under $id base-URI rules "
                              f"(would be {[str(c) for c in id_candidates]})")
                continue
            target_path = id_hit

        # A *relative* $ref between two schema files whose $id values sit in
        # different directory segments is broken under $id base-URI rules even
        # though it resolves on the filesystem, because the published $id
        # segments (services/, platform/) do not exist on disk. The flat
        # fallback above deliberately tolerates same-level refs, so this is the
        # check that actually catches the cross-level case.
        if (file_part
                and not file_part.startswith(USP_SCHEMA_BASE)
                and path.parent == SCHEMA_DIR
                and target_path.parent == SCHEMA_DIR):
            def id_dir(p: Path) -> str:
                doc_id = docs.get(p, {}).get("$id", "") if p in docs else \
                    json.loads(p.read_text()).get("$id", "")
                tail = doc_id[len(USP_SCHEMA_BASE):] if doc_id.startswith(USP_SCHEMA_BASE) else ""
                return tail.rsplit("/", 1)[0] if "/" in tail else ""

            if id_dir(path) != id_dir(target_path):
                findings.fail(
                    f"REFLEVEL:{rel(path)}:{ref}",
                    f"relative $ref at {pointer} crosses an $id directory level "
                    f"({id_dir(path) or '<root>'} -> {id_dir(target_path) or '<root>'}); "
                    f"it resolves on the filesystem but under $id rules names "
                    f"a document that does not exist. Write it as the absolute "
                    f"canonical URI, or move the definition to a same-level file")

        if target_path not in docs:
            try:
                docs[target_path] = json.loads(target_path.read_text())
            except (OSError, json.JSONDecodeError) as exc:
                findings.fail(f"REF:{rel(path)}:{ref}", f"target unreadable: {exc}")
                continue

        if fragment:
            try:
                resolve_pointer(docs[target_path], fragment)
            except (KeyError, IndexError, ValueError):
                findings.fail(f"REF:{rel(path)}:{ref}",
                              f"$ref at {pointer} names a fragment that does not "
                              f"exist in {rel(target_path)}")
                continue
            if fragment.startswith("/$defs/"):
                referenced.add((target_path, fragment.split("/")[2]))

    # Unreferenced $defs: a definition nothing points at is usually an
    # extension that was declared but never wired up.
    for path in sorted(SCHEMA_DIR.glob("*.json")):
        doc = docs[path]
        root_ref = doc.get("$ref", "")
        allof_refs = {
            item.get("$ref", "")
            for item in doc.get("allOf", []) if isinstance(item, dict)
        }
        for name in doc.get("$defs", {}):
            if (path, name) in referenced:
                continue
            if (path.name, name) in INFORMATIVE_DEFS:
                continue
            pointer = f"#/$defs/{name}"
            if root_ref == pointer or pointer in allof_refs:
                continue
            findings.fail(f"UNREFERENCED:{rel(path)}:{name}",
                          f"$defs/{name} is not referenced by anything")

    # CLAUDE.md: binding components.schemas entries are single $refs.
    for path in (OPENAPI, OPENRPC):
        for name, entry in docs[path].get("components", {}).get("schemas", {}).items():
            if name in BINDING_LOCAL_SCHEMAS:
                continue
            if not (isinstance(entry, dict) and list(entry.keys()) == ["$ref"]):
                findings.fail(f"THINREF:{rel(path)}:{name}",
                              "components.schemas entry is not a single $ref "
                              "(see CLAUDE.md: definitions live once in schemas/)")


# --------------------------------------------------------------------------
# check: vectors
# --------------------------------------------------------------------------

def jcs(value) -> bytes:
    """RFC 8785 JSON Canonicalization Scheme.

    Non-integer numbers raise: USP RECOMMENDS that canonicalized params avoid
    them precisely so JCS's ES6 number-serialization edge never bites, and
    refusing them here is what turns that RECOMMENDATION into something a
    vector author cannot accidentally violate.
    """
    if value is None:
        return b"null"
    if value is True:
        return b"true"
    if value is False:
        return b"false"
    if isinstance(value, int):
        return str(value).encode()
    if isinstance(value, float):
        if value != int(value):
            raise ValueError(
                f"non-integer JSON number {value!r} in canonicalized input; "
                "USP RECOMMENDS avoiding these (see specification.md 9.2.2)")
        return str(int(value)).encode()
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False).encode("utf-8")
    if isinstance(value, list):
        return b"[" + b",".join(jcs(v) for v in value) + b"]"
    if isinstance(value, dict):
        items = sorted(value.items(), key=lambda kv: kv[0].encode("utf-16-be"))
        body = b",".join(jcs(k) + b":" + jcs(v) for k, v in items)
        return b"{" + body + b"}"
    raise TypeError(f"not JSON: {value!r}")


def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def unb64u(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def spec_verification_errors() -> dict[str, str]:
    """The 10.1.1 verification error-code table: code -> HTTP status cell."""
    text = SPEC.read_text()
    start = text.find("Verification Error Codes")
    if start == -1:
        return {}
    window = text[start:start + 4000]
    return {m.group(1): m.group(2) for m in
            re.finditer(r"^\|\s*`([a-z_]+)`\s*\|\s*([^|]*?)\s*\|", window, re.M)}


PROBLEM_TYPE_BASE = USP_ORIGIN + "/errors/"


@functools.cache
def spec_protocol_errors() -> dict[str, dict]:
    """The 9.4.3 protocol-error table: code -> REST statuses, Problem type URI,
    and JSON-RPC code, parsed once for every check that needs it.

    9.4.3 is the authoritative transport mapping for every USPProtocolError
    code; 10.1.1 details only the signature and proof rows. A row may permit
    more than one REST status (``profile_unreachable``: 424, or 401 on a
    privileged request), so statuses is a list. A row that does not carry all
    six columns in their documented form is kept with a ``malformed`` reason,
    so it fails as a broken table rather than vanishing from it.
    """
    text = SPEC.read_text()
    start = text.find("#### 9.4.3")
    if start == -1:
        return {}
    end = text.find("### 9.5", start)
    window = text[start:end if end != -1 else start + 12000]
    out: dict[str, dict] = {}
    for m in re.finditer(r"^\|\s*`([a-z_]+)`\s*\|(.*)$", window, re.M):
        code = m.group(1)
        cells = [c.strip().strip("`") for c in m.group(2).rstrip().rstrip("|").split("|")]
        if len(cells) != 5:
            out[code] = {"malformed": f"{len(cells) + 1} columns, not 6"}
            continue
        _, status_cell, slug, jsonrpc, data_code = cells
        statuses = [int(s) for s in re.findall(r"\b([45]\d\d)\b", status_cell)]
        problem = None
        if not statuses:
            problem = "no 4xx or 5xx REST status"
        elif slug != code.replace("_", "-"):
            problem = f"Problem type slug {slug!r} is not {code.replace('_', '-')!r}"
        elif not re.fullmatch(r"-?\d+", jsonrpc):
            problem = f"JSON-RPC {jsonrpc!r} is not an integer"
        elif data_code != code:
            problem = f"data.code {data_code!r} is not {code!r}"
        out[code] = {"malformed": problem} if problem else {
            "statuses": statuses,
            "problem_type": PROBLEM_TYPE_BASE + slug,
            "jsonrpc_code": int(jsonrpc),
        }
    return out


def protocol_error_problems(code, asserted: dict, table: dict[str, dict],
                            enum: set[str], outcome_codes: set[str]) -> list[tuple[str, str]]:
    """``(key, message)`` problems for one asserted protocol error.

    ``asserted`` holds what the vector claims goes on the wire: ``http_status``
    (REST), ``jsonrpc_code`` (MCP), and optionally ``problem_type``. Each one
    present must equal the code's 9.4.3 row, and at least one transport value
    is required, so a vector cannot name a code without pinning how it is sent.
    """
    if not isinstance(code, str):
        return [("error-shape", f"error code {code!r} is not a string")]
    problems: list[tuple[str, str]] = []
    row = table.get(code)
    if row is None:
        hint = (" (it is a 9.4.2 business outcome: use outcome_code, carried at HTTP 200)"
                if code in outcome_codes else "")
        problems.append(("code-undocumented",
                         f"error code {code!r} is not in the 9.4.3 protocol-error table{hint}"))
    elif "malformed" in row:
        problems.append(("code-row-malformed",
                         f"the 9.4.3 row for error code {code!r} is malformed: {row['malformed']}"))
    if code not in enum:
        problems.append(("code-unenumerated",
                         f"error code {code!r} is not in the OpenRPC USPProtocolError code enum"))
    if row is None or "malformed" in row:
        return problems
    status = asserted.get("http_status")
    jsonrpc = asserted.get("jsonrpc_code")
    if status is None and jsonrpc is None:
        problems.append(("reject-transport",
                         f"{code!r} needs http_status (REST) or jsonrpc_code (MCP)"))
    if status is not None and status not in row["statuses"]:
        problems.append(("reject-status",
                         f"{code!r} asserts HTTP {status}; 9.4.3 says "
                         f"{' or '.join(map(str, row['statuses']))}"))
    if jsonrpc is not None and jsonrpc != row["jsonrpc_code"]:
        problems.append(("reject-jsonrpc",
                         f"{code!r} asserts JSON-RPC {jsonrpc}; 9.4.3 says {row['jsonrpc_code']}"))
    ptype = asserted.get("problem_type")
    if ptype is not None and ptype != row["problem_type"]:
        problems.append(("reject-problem-type",
                         f"{code!r} asserts Problem type {ptype!r}; 9.4.3 says "
                         f"{row['problem_type']!r}"))
    return problems


def transport_fields(*sources) -> dict:
    """Merge the transport members a vector asserts, later sources winning."""
    keys = ("http_status", "jsonrpc_code", "problem_type")
    out: dict = {}
    for source in sources:
        if isinstance(source, dict):
            out.update({k: source[k] for k in keys if k in source})
    return out


def spec_business_outcome_codes() -> set[str]:
    """Codes documented in the 9.4.2 business-outcome table and in extension
    business-outcome tables that 9.4.2 points to (11.4.9).

    Flow vectors assert outcomes carried in ``messages[]`` with HTTP 200, so
    they cannot be checked against the protocol-error mirrors: a business
    outcome deliberately has no Problem type and no JSON-RPC error code.
    """
    text = SPEC.read_text()
    codes: set[str] = set()
    for start_marker, end_marker in (("#### 9.4.2", "#### 9.4.3"),
                                     ("#### 11.4.9", "#### 11.4.10")):
        start = text.find(start_marker)
        if start == -1:
            continue
        end = text.find(end_marker, start)
        window = text[start:end if end != -1 else start + 6000]
        codes |= set(re.findall(r"^\|\s*`([a-z_]+)`\s*\|", window, re.M))
    return codes


def defined_member_names() -> set[str]:
    """Every property name declared anywhere under schemas/."""
    names: set[str] = set()
    for path in sorted(SCHEMA_DIR.glob("*.json")):
        for _pointer, node in walk(json.loads(path.read_text())):
            if isinstance(node, dict) and isinstance(node.get("properties"), dict):
                names.update(node["properties"])
    return names


def restyled_member_names(instance, defined: set[str], pointer: str = "") -> list[str]:
    """JSON Pointers of members that restyle a defined snake_case name (§1.1).

    A key counts when it is not itself defined but its snake_case form is, so
    ``serviceId`` is flagged while extension keys and data-valued map keys are not.
    """
    found: list[str] = []
    if isinstance(instance, dict):
        for key, value in instance.items():
            here = f"{pointer}/{key}"
            if key not in defined:
                snake = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", key).lower()
                if snake != key and snake in defined:
                    found.append(here)
            found.extend(restyled_member_names(value, defined, here))
    elif isinstance(instance, list):
        for i, item in enumerate(instance):
            found.extend(restyled_member_names(item, defined, f"{pointer}/{i}"))
    return sorted(found)


def check_wire_vector(findings: Findings, vid: str, vector: dict) -> None:
    """Wire vectors pin down on-the-wire shape rules that schemas cannot express.

    Each case asserts whether its instance validates against the cited $def and
    which members restyle a defined name; both are recomputed here so a vector
    cannot claim "schema-valid but non-conforming" without it being true.
    """
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError as exc:
        findings.fail(f"VECTOR:{vid}:dependency", f"jsonschema/referencing required: {exc}")
        return

    docs = [json.loads(p.read_text()) for p in sorted(SCHEMA_DIR.glob("*.json"))]
    reg = Registry().with_resources(
        (doc["$id"], Resource.from_contents(doc)) for doc in docs if "$id" in doc)
    target = vector.get("schema", "")
    file_name, _, fragment = target.partition("#")
    base = next((d["$id"] for d in docs
                 if d.get("$id", "").endswith(f"/{file_name}")), None)
    if not base or not fragment:
        findings.fail(f"VECTOR:{vid}:schema",
                      f"wire vector schema {target!r} does not name a schemas/ $def")
        return
    validator = Draft202012Validator(
        {"$schema": "https://json-schema.org/draft/2020-12/schema",
         "$ref": f"{base}#{fragment}"},
        registry=reg)
    defined = defined_member_names()

    cases = [("primary", vector)] + [
        (variant.get("case", f"variant {i}"), variant)
        for i, variant in enumerate(vector.get("variants", []))]
    for label, case in cases:
        then = case.get("then", {})
        instance = case.get("instance")
        if instance is None:
            findings.fail(f"VECTOR:{vid}:instance", f"{label}: wire case has no instance")
            continue
        valid = not list(validator.iter_errors(instance))
        if "schema_valid" in then and valid != then["schema_valid"]:
            findings.fail(f"VECTOR:{vid}:schema-valid",
                          f"{label}: vector asserts schema_valid={then['schema_valid']}, "
                          f"computed {valid}")
        violations = restyled_member_names(instance, defined)
        if sorted(then.get("member_name_violations", [])) != violations:
            findings.fail(f"VECTOR:{vid}:member-names",
                          f"{label}: vector asserts {then.get('member_name_violations')}, "
                          f"computed {violations}")
        semantic = bq.semantic_errors_for(target, instance)
        if sorted(then.get("semantic_errors", [])) != sorted(semantic):
            findings.fail(f"VECTOR:{vid}:semantic",
                          f"{label}: vector asserts semantic_errors "
                          f"{then.get('semantic_errors', [])}, computed {semantic}")
        for i, answer_case in enumerate(case.get("answer_cases", [])):
            check_answer_case(findings, vid, f"{label} answer {i}", instance,
                              answer_case, valid and not semantic)
        for lcase in case.get("localization_cases", []):
            check_localization_case(findings, vid, label, instance, lcase,
                                    valid and not semantic)
        conforming = valid and not violations and not semantic
        if then.get("conforming") is not None and then["conforming"] != conforming:
            findings.fail(f"VECTOR:{vid}:conforming",
                          f"{label}: vector asserts conforming={then['conforming']}, "
                          f"computed {conforming}")
        if (case.get("expect") == "accept") != conforming:
            findings.fail(f"VECTOR:{vid}:expect",
                          f"{label}: expect={case.get('expect')!r} disagrees with the "
                          "computed conformance")


def check_answer_case(findings: Findings, vid: str, label: str, instance,
                      answer_case: dict, definition_ok: bool) -> None:
    """Recompute one answer against the question it targets (Section 11.4.3)."""
    if not definition_ok:
        findings.fail(f"VECTOR:{vid}:answer-case",
                      f"{label}: answer cases need a valid definition to answer")
        return
    question = instance
    qid = answer_case.get("question")
    if qid is not None:
        items = instance.get("items", []) if isinstance(instance, dict) else []
        question = next((i for i in items if i.get("id") == qid), None)
        if question is None:
            findings.fail(f"VECTOR:{vid}:answer-case", f"{label}: no question {qid!r}")
            return
    request_date = answer_case.get("request_date")
    day = date.fromisoformat(request_date) if request_date else None
    if answer_case.get("absent"):
        errors = ["required"] if question.get("required") is True else []
    else:
        errors = bq.answer_errors(question, answer_case.get("value"), day)
    if (not errors) != answer_case.get("valid"):
        findings.fail(f"VECTOR:{vid}:answer-valid",
                      f"{label}: vector asserts valid={answer_case.get('valid')}, "
                      f"computed errors {errors}")
    if "errors" in answer_case and sorted(answer_case["errors"]) != sorted(errors):
        findings.fail(f"VECTOR:{vid}:answer-errors",
                      f"{label}: vector asserts {answer_case['errors']}, computed {errors}")


def check_localization_case(findings: Findings, vid: str, label: str, instance,
                            lcase: dict, definition_ok: bool) -> None:
    """Recompute the text a renderer resolves for one language (Section 3.5).

    The resolved map is derived from the set, so a vector cannot claim a
    fallback the rules do not produce.
    """
    if not definition_ok:
        findings.fail(f"VECTOR:{vid}:localization",
                      f"{label}: localization cases need a valid definition")
        return
    language = lcase.get("language")
    if not language:
        findings.fail(f"VECTOR:{vid}:localization", f"{label}: case has no language")
        return
    computed = bq.resolve_localized(instance, language)
    expected = lcase.get("resolved", {})
    for key, want in expected.items():
        if computed.get(key) != want:
            findings.fail(f"VECTOR:{vid}:localization",
                          f"{label} [{language}]: vector asserts {key}={want!r}, "
                          f"computed {computed.get(key)!r}")
    unknown = sorted(set(expected) - set(computed))
    if unknown:
        findings.fail(f"VECTOR:{vid}:localization",
                      f"{label} [{language}]: vector names unresolvable text {unknown}")


def check_eval_vector(findings: Findings, vid: str, vector: dict) -> None:
    """Recompute definition validity and applicability for every eval case."""
    target = "booking_questions.json#/$defs/BookingQuestionSet"
    for i, case in enumerate(vector.get("cases", [])):
        label = case.get("case", f"case {i}")
        qset = case.get("set", vector.get("given", {}).get("set"))
        then = case.get("then", {})
        semantic = bq.semantic_set_errors(qset) if isinstance(qset, dict) else ["not_a_set"]
        valid = not bq.schema_problems(target, qset) and not semantic
        if then.get("definition_valid") != valid:
            findings.fail(f"VECTOR:{vid}:definition-valid",
                          f"{label}: vector asserts definition_valid="
                          f"{then.get('definition_valid')}, computed {valid} "
                          f"(schema: {bq.schema_problems(target, qset)[:1]}, semantic: {semantic})")
        if sorted(then.get("semantic_errors", [])) != sorted(semantic):
            findings.fail(f"VECTOR:{vid}:semantic",
                          f"{label}: vector asserts semantic_errors "
                          f"{then.get('semantic_errors', [])}, computed {semantic}")
        if not valid or "answers" not in case:
            continue
        result = bq.evaluate_set(qset, case["answers"])
        for member in ("applicable", "required_unanswered", "pruned", "unknown"):
            if member in then and then[member] != result[member]:
                findings.fail(f"VECTOR:{vid}:{member}",
                              f"{label}: vector asserts {member}={then[member]}, "
                              f"computed {result[member]}")


def check_bq_flow_case(findings: Findings, vid: str, case: dict, outcome_codes: set[str]) -> None:
    for key, message in bq.flow_case_problems(case, outcome_codes):
        findings.fail(f"VECTOR:{vid}:{key}", message)


def check_compose_vector(findings: Findings, vid: str, vector: dict, fixtures: dict,
                         vectors: dict, outcome_codes: set[str]) -> list[dict]:
    cases, problems = bq.expand_compose(vector, fixtures, vectors)
    for problem in problems:
        findings.fail(f"VECTOR:{vid}:compose", problem)
    for case in cases:
        check_bq_flow_case(findings, case["id"], case, outcome_codes)
    return cases


def check_vectors(findings: Findings, expand: str | None = None) -> None:
    vector_dir = REPO / "tests" / "vectors"
    fixture_dir = vector_dir / "fixtures"
    files = sorted(vector_dir.rglob("*.json")) if vector_dir.exists() else []
    if not files:
        print("  no vectors present yet")
        return

    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        findings.fail("VECTORS:dependency", "jsonschema is not installed")
        return

    profile = json.loads((SCHEMA_DIR / "profile.json").read_text())
    usp = json.loads((SCHEMA_DIR / "usp.json").read_text())
    registry = {
        f"{USP_SCHEMA_BASE}profile.json": profile,
        f"{USP_SCHEMA_BASE}usp.json": usp,
    }
    credential_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$ref": f"{USP_SCHEMA_BASE}profile.json#/$defs/BookingScopedCredential",
    }

    def validator_for(schema):
        try:
            from referencing import Registry, Resource
            res = Registry().with_resources(
                (uri, Resource.from_contents(doc)) for uri, doc in registry.items())
            return Draft202012Validator(schema, registry=res)
        except ImportError:
            return None

    outcome_codes = spec_business_outcome_codes()
    protocol_table = spec_protocol_errors()
    enum = set(resolve_pointer(
        json.loads(OPENRPC.read_text()),
        "/components/errors/USPProtocolError/data/properties/code/enum"))
    spec_text = SPEC.read_text()
    message_codes = outcome_codes | bq.INFO_CODES

    # Fixtures are building blocks for composed vectors, not requirements, so
    # they are validated on their own and never need a specification citation.
    fixtures = bq.load_fixtures()
    vectors_by_id = bq.load_vectors_by_id()
    for fid, fixture in sorted(fixtures.items()):
        for problem in bq.fixture_problems(fixture, fixtures, vectors_by_id):
            findings.fail(f"FIXTURE:{fid}", problem)
    for key, message in bq.evidence_problems():
        findings.fail(f"EVIDENCE:{key}", message)

    if expand is not None:
        vector = vectors_by_id.get(expand)
        if vector is None or vector.get("kind") != "compose":
            findings.fail(f"EXPAND:{expand}", "no compose vector with this id")
            return
        cases = check_compose_vector(findings, expand, vector, fixtures,
                                     vectors_by_id, message_codes)
        print(json.dumps(cases, indent=2, ensure_ascii=False))
        return

    for path in files:
        if fixture_dir in path.parents:
            continue
        vector = json.loads(path.read_text())
        vid = vector.get("id", rel(path))

        if vid not in spec_text:
            findings.fail(f"VECTOR:{vid}:uncited",
                          "vector id is not cited anywhere in specification.md, "
                          "so prose and vectors can drift apart unnoticed")

        # Protocol errors, on any vector kind, are checked against the 9.4.3
        # row for their code: the vector-level reject_code (transport values
        # top-level or in then), each variant's reject_code, and the error on
        # any when step, the vector's own or a variant's.
        code = vector.get("reject_code")
        then = vector.get("then") if isinstance(vector.get("then"), dict) else {}
        asserted = [("", code, transport_fields(vector, then))] if code is not None else []
        step_lists = [("", vector.get("when"))]
        for i, variant in enumerate(vector.get("variants", []) or []):
            if not isinstance(variant, dict):
                continue
            where = f"[{variant.get('case', i)}]"
            if variant.get("reject_code") is not None:
                asserted.append((where, variant["reject_code"],
                                 transport_fields(variant, variant.get("then"))))
            if "when" in variant:
                step_lists.append((where, variant["when"]))
        for where, steps in step_lists:
            if not isinstance(steps, list):
                continue
            converted: dict = {}  # hold_id -> booking_id, from applied create_booking steps
            for i, step in enumerate(steps):
                if not isinstance(step, dict):
                    continue
                error = step.get("error")
                params = step.get("with") if isinstance(step.get("with"), dict) else {}
                hold = params.get("hold_id") if step.get("step") == "create_booking" else None
                if error is None:
                    result = step.get("result")
                    if (hold and isinstance(result, dict) and result.get("accepted") is not False
                            and result.get("booking_id")):
                        converted.setdefault(hold, result["booking_id"])
                    continue
                if not isinstance(error, dict):
                    findings.fail(f"VECTOR:{vid}{where}:error-shape",
                                  f"when[{i}].error is not an object")
                    continue
                asserted.append((f"{where}[when[{i}]]", error.get("code"),
                                 transport_fields(error)))
                # 5.3.1: an idempotency_conflict on a converted hold_id carries
                # the existing booking's booking_id; no other error carries one.
                expected = (converted.get(hold)
                            if error.get("code") == "idempotency_conflict" else None)
                if error.get("booking_id") != expected:
                    findings.fail(f"VECTOR:{vid}{where}:error-booking-id",
                                  f"when[{i}].error.booking_id is {error.get('booking_id')!r}; "
                                  f"5.3.1 calls for {expected!r}")
        for where, err_code, transport in asserted:
            for key, message in protocol_error_problems(err_code, transport, protocol_table,
                                                        enum, outcome_codes):
                findings.fail(f"VECTOR:{vid}{where}:{key}", message)

        # Flow vectors assert business outcomes rather than protocol errors,
        # so they are checked against the 9.4.2 table instead of the protocol
        # mirrors. Mixing the two fields would let a vector claim an HTTP 200
        # outcome while naming a code that only exists as a 4xx.
        outcome = vector.get("outcome_code")
        if outcome:
            if code:
                findings.fail(f"VECTOR:{vid}:code-family-mixed",
                              "vector sets both reject_code and outcome_code; a "
                              "case is either a protocol error or a business "
                              "outcome, never both")
            if outcome not in outcome_codes:
                findings.fail(f"VECTOR:{vid}:outcome-undocumented",
                              f"outcome_code {outcome!r} is not in the 9.4.2 "
                              "business-outcome table")
            if outcome in enum:
                findings.fail(f"VECTOR:{vid}:outcome-misfiled",
                              f"outcome_code {outcome!r} also appears in the "
                              "OpenRPC USPProtocolError enum, so the two error "
                              "families overlap")
            status = then.get("http_status")
            if status is not None and status != 200:
                findings.fail(f"VECTOR:{vid}:outcome-status",
                              f"business outcome asserts HTTP {status}; 9.4.2 "
                              "requires 200")

        kind = vector.get("kind")
        if kind == "wire":
            check_wire_vector(findings, vid, vector)
        elif kind == "eval":
            check_eval_vector(findings, vid, vector)
        elif kind == "compose":
            check_compose_vector(findings, vid, vector, fixtures, vectors_by_id, message_codes)
        elif kind == "flow" and vid.startswith("bq-"):
            check_bq_flow_case(findings, vid, vector, message_codes)
            for i, variant in enumerate(vector.get("variants", [])):
                if "given" in variant or "when" in variant:
                    merged = {**vector, **variant}
                    check_bq_flow_case(findings, f"{vid}[{variant.get('case', i)}]",
                                       merged, message_codes)

        credential = vector.get("credential")
        if credential is not None and vector.get("credential_wellformed", True):
            validator = validator_for(credential_schema)
            if validator is not None:
                errors = sorted(validator.iter_errors(credential), key=lambda e: e.path)
                if errors:
                    findings.fail(f"VECTOR:{vid}:credential",
                                  f"credential fails BookingScopedCredential: "
                                  f"{errors[0].message}")

        # Verify the signature for real where possible. A vector whose proof does
        # not actually verify is worse than no vector: it teaches the wrong bytes.
        proof, keyinfo = vector.get("proof"), vector.get("key")
        if proof and keyinfo and vector.get("expected_claims") is not None:
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            except ImportError:
                print("  cryptography not installed; skipping signature verification")
            else:
                try:
                    h_b64, p_b64, s_b64 = proof.split(".")
                    header = json.loads(unb64u(h_b64))
                    claims = json.loads(unb64u(p_b64))
                except Exception as exc:  # noqa: BLE001
                    findings.fail(f"VECTOR:{vid}:proof", f"proof is not a parseable JWS: {exc}")
                    continue

                if claims != vector["expected_claims"]:
                    findings.fail(f"VECTOR:{vid}:claims",
                                  "published expected_claims do not match the signed payload")

                jwk = header.get("jwk", {})
                jkt = b64u(hashlib.sha256(jcs(jwk)).digest())
                if keyinfo.get("jkt") and jkt != keyinfo["jkt"]:
                    findings.fail(f"VECTOR:{vid}:jkt",
                                  f"RFC 7638 thumbprint of the header jwk is {jkt}, "
                                  f"but the vector publishes {keyinfo['jkt']}")

                if header.get("alg") == "none":
                    if s_b64:
                        findings.fail(f"VECTOR:{vid}:alg-none",
                                      "an alg:none vector must carry an empty signature segment")
                else:
                    pub = Ed25519PublicKey.from_public_bytes(unb64u(jwk["x"]))
                    try:
                        pub.verify(unb64u(s_b64), f"{h_b64}.{p_b64}".encode())
                    except Exception:  # noqa: BLE001
                        findings.fail(f"VECTOR:{vid}:signature",
                                      "the published proof signature does not verify against "
                                      "its own header jwk")

                # The cross-key case must verify against its own key yet still be
                # rejected, which is exactly what distinguishes it from a forgery.
                cnf = (vector.get("credential") or {}).get("cnf", {})
                if cnf and vector.get("expect") == "reject" and \
                        vector.get("reject_code") == "pop_key_mismatch" and jkt == cnf.get("jkt"):
                    findings.fail(f"VECTOR:{vid}:cross-key",
                                  "a pop_key_mismatch vector must use a proof key that differs "
                                  "from the credential's cnf.jkt, or it tests nothing")

        canon = vector.get("canonicalization")
        if canon:
            try:
                produced = jcs(canon["params"])
            except (ValueError, TypeError) as exc:
                findings.fail(f"VECTOR:{vid}:jcs", str(exc))
                continue
            if "jcs" in canon and produced.decode("utf-8") != canon["jcs"]:
                findings.fail(f"VECTOR:{vid}:jcs",
                              f"published JCS bytes do not match: "
                              f"expected {canon['jcs']!r}, computed {produced.decode()!r}")
            digest = b64u(hashlib.sha256(produced).digest())
            if "usp_p" in canon and digest != canon["usp_p"]:
                findings.fail(f"VECTOR:{vid}:usp_p",
                              f"published usp_p does not match: "
                              f"expected {canon['usp_p']}, computed {digest}")

    check_deposit_examples(findings)
    paid = json.loads((SCHEMA_DIR / "paid_bookings.json").read_text()).get("requires") or {}
    for cap in ("dev.ucp.shopping.checkout", "dev.ucp.shopping.order"):
        if paid.get(cap) != f">={UCP_PIN}":
            findings.fail("DEPOSIT:paid_bookings",
                          f"schemas/paid_bookings.json requires.{cap} must be >={UCP_PIN}")


# --------------------------------------------------------------------------
# check: availability bitmap ranking
# --------------------------------------------------------------------------

def availability_schema_validators():
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    catalog = json.loads((SCHEMA_DIR / "catalog.json").read_text())
    registry = json.loads((SCHEMA_DIR / "registry.json").read_text())
    reg = Registry().with_resources(
        (uri, Resource.from_contents(doc))
        for uri, doc in (
            (f"{USP_SCHEMA_BASE}catalog.json", catalog),
            (f"{USP_SCHEMA_BASE}registry.json", registry),
        )
    )
    hint_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$ref": f"{USP_SCHEMA_BASE}catalog.json#/$defs/AvailabilityHint",
    }
    rank_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$ref": f"{USP_SCHEMA_BASE}registry.json#/$defs/RankSignals",
    }
    pref_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$ref": f"{USP_SCHEMA_BASE}registry.json#/$defs/DesiredServiceTimePreference",
    }
    return (
        Draft202012Validator(hint_schema, registry=reg),
        Draft202012Validator(rank_schema, registry=reg),
        Draft202012Validator(pref_schema, registry=reg),
    )


def schema_errors(validator, instance) -> list[str]:
    return sorted(
        f"{'/'.join(str(p) for p in err.absolute_path) or '<root>'}: {err.message}"
        for err in validator.iter_errors(instance)
    )


def check_availability_ranking(findings: Findings) -> None:
    """Public wire and response-state checks for §3.6 / §6.3."""
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from availability_ranking_checks import (
        RESPONSE_STATE_CASES,
        STRUCTURED_HINT,
        SUMMARY_ONLY_HINT,
        UNKNOWN,
        classify_rank_signals,
        decode_roaring32_bitmap,
        decoded_indices_in_range,
        hint_is_usable,
        parse_instant,
        start_instant,
    )

    try:
        hint_validator, rank_validator, pref_validator = availability_schema_validators()
    except ImportError as exc:
        findings.fail("AVAIL:dependency",
                      f"jsonschema/referencing required for availability checks: {exc}")
        return

    for label, hint in (("structured", STRUCTURED_HINT), ("summary-only", SUMMARY_ONLY_HINT)):
        if schema_errors(hint_validator, hint):
            findings.fail(f"AVAIL:fixture:{label}",
                          f"{label} hint fixture fails AvailabilityHint schema")
            return

    pt60, pt90 = STRUCTURED_HINT["slot_bitmaps"]

    # Wire contract: consumers compare decoded sets, and every index is in range.
    for label, entry in (("pt60", pt60), ("pt90", pt90)):
        try:
            if not decoded_indices_in_range(entry):
                findings.fail(f"AVAIL:range:{label}",
                              "decoded bitmap index is outside [0, slot_count)")
        except Exception as exc:  # noqa: BLE001
            findings.fail(f"AVAIL:decode:{label}", f"bitmap failed to decode: {exc}")
    if decode_roaring32_bitmap(pt60["bitmap"]) == decode_roaring32_bitmap(pt90["bitmap"]):
        findings.fail("AVAIL:per-duration",
                      "duration rulers must be read independently, not derived from each other")

    # Index-to-time mapping: start(i) = starts_at + i * start_interval, on instants.
    if start_instant(pt60, 0) != parse_instant(pt60["starts_at"]):
        findings.fail("AVAIL:mapping:bit0", "bit 0 must map to starts_at")
    if start_instant(pt60, 2) != parse_instant("2026-03-14T10:00:00-04:00"):
        findings.fail("AVAIL:mapping:step", "index mapping must advance by start_interval")
    if start_instant(pt60, 2) != parse_instant("2026-03-14T14:00:00Z"):
        findings.fail("AVAIL:mapping:offset",
                      "equal instants with different offsets must compare equal")
    if start_instant(pt60, 0) <= parse_instant(STRUCTURED_HINT["generated_at"]):
        findings.fail("AVAIL:mapping:generated-at",
                      "generated_at must not be treated as bit 0 of a ruler")

    # Usability is a cutout, not an age decay, and a summary-only hint is not usable
    # for structured ranking.
    before = parse_instant("2026-03-14T08:00:00-04:00")
    if not hint_is_usable(STRUCTURED_HINT, before):
        findings.fail("AVAIL:validity", "structured hint should be usable before valid_until")
    if hint_is_usable(STRUCTURED_HINT, parse_instant("2026-03-14T19:30:00-04:00")):
        findings.fail("AVAIL:validity-cutout", "hint must be unusable at valid_until")
    if hint_is_usable(STRUCTURED_HINT, parse_instant("2026-03-14T20:00:00-04:00")):
        findings.fail("AVAIL:validity-expired", "hint must be unusable after valid_until")
    if hint_is_usable(SUMMARY_ONLY_HINT, before):
        findings.fail("AVAIL:validity-summary-only",
                      "summary-only hint carries no usable structured ranking data")
    older = {**STRUCTURED_HINT, "generated_at": "2026-03-13T07:30:00-04:00"}
    if hint_is_usable(older, before) != hint_is_usable(STRUCTURED_HINT, before):
        findings.fail("AVAIL:validity-no-age-decay",
                      "generated_at age changed usability before the shared cutout")

    # Response-state semantics: unknown, coverage-not-computed, known-empty, overlap.
    for case in RESPONSE_STATE_CASES:
        signals = case["rank_signals"]
        if signals is not None and schema_errors(rank_validator, signals):
            findings.fail(f"AVAIL:rank:{case['name']}",
                          "rank_signals fixture fails RankSignals schema")
        state = classify_rank_signals(signals)
        if state != case["expected"]:
            findings.fail(f"AVAIL:state:{case['name']}",
                          f"expected response state {case['expected']}, got {state}")
        if state == UNKNOWN and signals is not None:
            if any(signals[field] is not None for field in ("coverage", "density", "soonness")):
                findings.fail(f"AVAIL:state:{case['name']}:null",
                              "unknown availability must report null coverage, density, soonness")

    usable_rank = {
        "relevance": 0.82,
        "coverage": 1.0,
        "density": 0.25,
        "soonness": 1.0,
        "hint_usable": True,
    }
    bad_rank = {**usable_rank, "freshness_decay": 0.5}
    if not schema_errors(rank_validator, bad_rank):
        findings.fail("AVAIL:rank:reject-decay",
                      "rank_signals must reject freshness_decay additional property")
    for missing in ("relevance", "coverage", "density", "soonness", "hint_usable"):
        partial = {k: v for k, v in usable_rank.items() if k != missing}
        if not schema_errors(rank_validator, partial):
            findings.fail(f"AVAIL:rank:require-{missing}",
                          "rank_signals must require all five members when emitted")

    for label, pref in (
        ("moment", {"at": "2026-03-14T10:00:00-04:00"}),
        ("bounded", {
            "start": "2026-03-14T10:00:00-04:00",
            "end": "2026-03-14T11:30:00-04:00",
        }),
        ("open", {"start": "2026-03-14T16:00:00-04:00"}),
    ):
        if schema_errors(pref_validator, pref):
            findings.fail(f"AVAIL:pref:{label}", "intent preference fixture fails schema")

    reject_cases = {
        "empty-bitmaps": {
            "summary": "empty",
            "generated_at": "2026-03-14T07:30:00-04:00",
            "slot_bitmaps": [],
        },
        "missing-encoding": {
            "summary": "bad",
            "generated_at": "2026-03-14T07:30:00-04:00",
            "slot_bitmaps": [{
                "duration": "PT60M",
                "starts_at": "2026-03-14T09:00:00-04:00",
                "start_interval": "PT30M",
                "slot_count": 4,
                "bitmap": pt60["bitmap"],
            }],
        },
        "bad-discriminator": {"at": "2026-03-14T10:00:00-04:00", "end": "2026-03-14T11:00:00-04:00"},
    }
    for label, doc in reject_cases.items():
        validator = pref_validator if label == "bad-discriminator" else hint_validator
        if not schema_errors(validator, doc):
            findings.fail(f"AVAIL:reject:{label}", "invalid fixture unexpectedly passed schema")

    try:
        decode_roaring32_bitmap(base64.b64encode(b"BAD!").decode())
        findings.fail("AVAIL:reject:bad-b64", "invalid base64 should raise")
    except Exception:
        pass

    bad_cookie = base64.b64encode((99999).to_bytes(4, "little") + b"rest").decode()
    try:
        decode_roaring32_bitmap(bad_cookie)
        findings.fail("AVAIL:reject:bad-cookie", "invalid Roaring cookie should raise")
    except ValueError:
        pass

    playground = (REPO / "site-docs" / "playground" / "scenarios"
                  / "services.json")
    if not playground.is_file():
        findings.fail("AVAIL:playground", f"{rel(playground)} is missing")
    else:
        services = json.loads(playground.read_text())["happy_path"]["response"]["body"]["services"]
        hints = 0
        for svc in services:
            hint = svc.get("availability_hint")
            if hint is None:
                continue
            hints += 1
            if schema_errors(hint_validator, hint):
                findings.fail(f"AVAIL:playground:{svc['id']}",
                              "playground availability_hint fails AvailabilityHint schema")
        if not hints:
            findings.fail("AVAIL:playground", "playground fixture lost its availability_hint example")

    contract_sources = {
        "specification": SPEC,
        "service-catalog": REPO / "site-docs" / "specification" / "service-catalog.md",
        "discovery-registry": REPO / "site-docs" / "specification" / "discovery-registry.md",
    }
    required_by_source = {
        "specification": (
            "Structured slot bitmaps",
            "Response-state semantics",
            "Observable guarantees",
            "`null` means unknown",
            "be treated as a restatement of",
            "across verticals",
            "within one vertical and within one entry's grid",
        ),
        "service-catalog": (
            "Structured slot bitmaps",
            "summary-only hint is valid",
            "be treated as a restatement of",
        ),
        "discovery-registry": (
            "Observable guarantees",
            "Response-state semantics",
            "Rank signals on each result",
            "across verticals",
            "within one vertical and within one entry's grid",
        ),
    }
    # Private ranking-algorithm material must not reappear in public sources.
    forbidden = (
        "match_score",
        "coverage * soonness",
        "availability_weight",
        "dominance check",
        "Recommended intent mapping",
        "It restates, on the bitmap",
    )
    for source, required_fragments in required_by_source.items():
        text = contract_sources[source].read_text()
        for fragment in required_fragments:
            if fragment not in text:
                findings.fail(
                    f"AVAIL:contract:{source}:{fragment.lower().replace(' ', '-')}",
                    f"{source} is missing required public contract fragment {fragment!r}",
                )
        for fragment in forbidden:
            if fragment in text:
                findings.fail(
                    f"AVAIL:leak:{source}:{fragment.lower().replace(' ', '-')}",
                    f"{source} contains registry-specific ranking material {fragment!r}",
                )



# --------------------------------------------------------------------------
# check: authority publication
# --------------------------------------------------------------------------

def iter_text_sources() -> list[Path]:
    """Tracked-style text sources relevant to identifier migration."""
    suffixes = {".html", ".js", ".json", ".md", ".py", ".sh", ".txt", ".yml", ".yaml"}
    excluded_names = {"CHANGE_LOG.md", "PLAN.md"}
    out = []
    for path in REPO.rglob("*"):
        if not path.is_file() or path.name in excluded_names:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if any(part in {".git", "site", "node_modules"} for part in path.parts):
            continue
        if path.suffix in suffixes or path.name in {"CNAME"}:
            out.append(path)
    return sorted(out)


def published_path(uri: str) -> Path:
    """Return the built-site path for a canonical authority URI."""
    path = uri.removeprefix(USP_ORIGIN).split("#", 1)[0].split("?", 1)[0]
    return SITE / path.lstrip("/")


# Steps whose <option> values are scenario keys in their own file. The
# negotiation step is excluded on purpose: its option values ("full-match",
# "partial-match", "incompatible") are mapped to platform-profile keys by
# `negotiationKeys` in playground-controller.js, so they never match directly.
PLAYGROUND_STEP_FILES = {
    "discovery": ("business-profile",),
    "browse": ("services",),
    "availability": ("availability",),
    "hold": ("holds",),
    "book": ("bookings",),
    "payment": ("payment",),
    # The manage select draws from both files: playground-controller.js routes
    # any `booking_*` key to webhooks.json through manageOps.
    "manage": ("manage", "webhooks"),
    "waitlist": ("waitlist",),
}

# Steps whose <option> values are not fixture keys but routing keys that
# playground-controller.js maps to one. The map is read out of the controller
# so a drifting mapping fails here rather than at 404 time in the browser.
PLAYGROUND_INDIRECT_STEPS = {
    "negotiation": ("platform-profile", "negotiationPlatformKeys"),
}

# Authored scenarios that no dropdown offers. Each entry would be debt, not a
# design: the fixture exists and is served but cannot be run from the page.
# This set is deliberately EMPTY, and every scenario file is now bound to a
# step, so nothing is exempt. Add the matching <option> instead of adding an
# entry here, because eight booking-questions scenarios shipped unreachable
# for exactly this reason.
PLAYGROUND_UNREACHABLE_SCENARIOS: set[tuple[str, str]] = set()


def check_playground_reachability(findings: Findings) -> None:
    """Every scenario fixture must be selectable on the published page.

    The published playground is `overrides/playground.html`, whose <option>
    elements are static markup; `playground-controller.js` fetches
    scenarios/<file>.json and looks up the selected key. A fixture with no
    option deploys and is fetchable over HTTP while nothing in the UI can
    reach it, which is invisible to every other check in this suite.
    """
    template = REPO / "overrides" / "playground.html"
    if not template.is_file():
        findings.fail("PLAYGROUND:template", "overrides/playground.html is missing")
        return
    markup = template.read_text()
    selects = dict(re.findall(
        r'id="pg-([a-z]+)-scenario"(.*?)</select>', markup, re.S))
    for step, file_names in sorted(PLAYGROUND_STEP_FILES.items()):
        block = selects.get(step)
        if block is None:
            findings.fail(f"PLAYGROUND:{step}",
                          f"no pg-{step}-scenario select in the template")
            continue
        offered = set(re.findall(r'<option value="([^"]+)"', block))
        defined: set[str] = set()
        for file_name in file_names:
            fixture = (REPO / "site-docs" / "playground" / "scenarios"
                       / f"{file_name}.json")
            try:
                keys = set(json.loads(fixture.read_text()))
            except (OSError, json.JSONDecodeError) as exc:
                findings.fail(f"PLAYGROUND:{step}",
                              f"cannot read {rel(fixture)}: {exc}")
                continue
            defined |= keys
            for key in sorted(keys - offered):
                if (file_name, key) in PLAYGROUND_UNREACHABLE_SCENARIOS:
                    continue
                findings.fail(
                    f"PLAYGROUND:{file_name}:{key}",
                    f"scenario is not selectable: add <option value=\"{key}\"> "
                    f"to the pg-{step}-scenario select in "
                    "overrides/playground.html")
        for key in sorted(offered - defined):
            findings.fail(
                f"PLAYGROUND:{step}:{key}",
                f"template offers {key!r}, which no fixture for this step defines")

    _check_playground_indirect_steps(findings, selects)
    _check_playground_files_bound(findings)


def _js_key_table(source: str, name: str) -> dict[str, dict[str, str]]:
    """Read `var <name> = { 'opt': { biz: 'key', ... }, ... };` out of the JS."""
    match = re.search(rf"var {name} = \{{(.*?)\n\}};", source, re.S)
    if match is None:
        return {}
    return {
        option: dict(re.findall(r"(\w+):\s*'([^']+)'", body))
        for option, body in re.findall(r"'([^']+)':\s*\{([^}]*)\}", match.group(1))
    }


def _check_playground_indirect_steps(findings: Findings,
                                     selects: dict[str, str]) -> None:
    controller = (REPO / "site-docs" / "playground" / "src"
                  / "playground-controller.js")
    try:
        source = controller.read_text()
    except OSError as exc:
        findings.fail("PLAYGROUND:controller",
                      f"cannot read {rel(controller)}: {exc}")
        return
    for step, (file_name, table_name) in sorted(PLAYGROUND_INDIRECT_STEPS.items()):
        block = selects.get(step)
        if block is None:
            findings.fail(f"PLAYGROUND:{step}",
                          f"no pg-{step}-scenario select in the template")
            continue
        offered = set(re.findall(r'<option value="([^"]+)"', block))
        table = _js_key_table(source, table_name)
        if not table:
            findings.fail(f"PLAYGROUND:{step}",
                          f"cannot read {table_name} from {rel(controller)}")
            continue
        fixture = (REPO / "site-docs" / "playground" / "scenarios"
                   / f"{file_name}.json")
        try:
            defined = set(json.loads(fixture.read_text()))
        except (OSError, json.JSONDecodeError) as exc:
            findings.fail(f"PLAYGROUND:{step}",
                          f"cannot read {rel(fixture)}: {exc}")
            continue
        for key in sorted(offered - set(table)):
            findings.fail(
                f"PLAYGROUND:{step}:{key}",
                f"template offers {key!r}, which {table_name} does not map")
        for key in sorted(set(table) - offered):
            findings.fail(
                f"PLAYGROUND:{step}:{key}",
                f"{table_name} maps {key!r}, which no <option> offers")
        targets = {target for row in table.values() for target in row.values()}
        for target in sorted(targets - defined):
            findings.fail(
                f"PLAYGROUND:{step}:{target}",
                f"{table_name} resolves to {target!r}, which "
                f"{file_name}.json does not define")
        for key in sorted(defined - targets):
            findings.fail(
                f"PLAYGROUND:{file_name}:{key}",
                f"scenario is not reachable: no {table_name} entry resolves "
                f"to it")


def _check_playground_files_bound(findings: Findings) -> None:
    """No scenario file may sit outside the reachability check's scope.

    An unbound file is checked in neither direction, which is how a negotiation
    option that resolved to a nonexistent platform profile reached the
    published page.
    """
    bound = {name for names in PLAYGROUND_STEP_FILES.values() for name in names}
    bound |= {file_name for file_name, _ in PLAYGROUND_INDIRECT_STEPS.values()}
    folder = REPO / "site-docs" / "playground" / "scenarios"
    for fixture in sorted(folder.glob("*.json")):
        if fixture.stem not in bound:
            findings.fail(
                f"PLAYGROUND:{fixture.stem}",
                f"{rel(fixture)} is bound to no step: add it to "
                "PLAYGROUND_STEP_FILES or PLAYGROUND_INDIRECT_STEPS")


def check_authority(findings: Findings) -> None:
    canonical_fragments = {
        "3-service-catalog",
        "4-availability",
        "5-booking-lifecycle",
        "7-ucp-native-mode",
        "waitlist-extension",
        "pay-at-service-settlement-extension",
        "booking-questions-extension",
        "856-acp-booking-extension",
    }
    historical: set[Path] = set()
    legacy_path_docs = historical | {
        SPEC,
        REPO / "scripts" / "build-site.sh",
    }
    external_host_docs = historical
    for path in iter_text_sources():
        text = path.read_text(errors="replace")
        stale_text = text
        if path == SPEC:
            stale_text = text.split(
                "## Appendix B. Namespace Authority Migration (Informative)", 1)[0]
        if path not in historical:
            if "https://usp.dev" in stale_text:
                findings.fail(f"STALE:{rel(path)}:origin",
                              "contains the retired https://usp.dev origin")
            if re.search(r"\bdev\.usp\.", stale_text):
                findings.fail(f"STALE:{rel(path)}:namespace",
                              "contains the retired dev.usp.* namespace")
        if path not in external_host_docs and re.search(r"\busp\.live\b", text):
            findings.fail(f"STALE:{rel(path)}:docs-host",
                          "contains the former docs host outside residual notes")
        if path not in legacy_path_docs and re.search(
                r"/services/(?:rest\.openapi|mcp\.openrpc)\.json", text):
            findings.fail(f"STALE:{rel(path)}:binding-path",
                          "contains a former binding path outside migration notes")
        for short in re.findall(
                r"https://usp-protocol\.dev/schemas/"
                r"(?:catalog|availability|booking|waitlist)\.json", text):
            findings.fail(f"LAYOUT:{rel(path)}:{short}",
                          "uses a deleted short schema path")

        for uri in re.findall(r"https://usp-protocol\.dev/(?:problems|spec/\d{4}-\d{2}-\d{2})"
                              r"[^\s\"'`)<]*", text):
            findings.fail(f"LAYOUT:{rel(path)}:{uri}",
                          "uses a non-canonical problem or versioned-spec path")
        for fragment in re.findall(
                r"https://usp-protocol\.dev/specification#([a-z0-9-]+)", text):
            if fragment not in canonical_fragments:
                findings.fail(f"SPECFRAGMENT:{rel(path)}:{fragment}",
                              "profile spec URI uses a non-canonical fragment")
        for slug in re.findall(r"https://usp-protocol\.dev/errors/([a-z0-9_-]+)", text):
            if "_" in slug or slug == "validation":
                findings.fail(f"ERRORSLUG:{rel(path)}:{slug}",
                              "problem type must use its canonical kebab-case slug")

    schema_ids = {}
    for path in sorted(SCHEMA_DIR.glob("*.json")):
        schema_id = json.loads(path.read_text()).get("$id")
        if not isinstance(schema_id, str) or not schema_id.startswith(USP_SCHEMA_BASE):
            findings.fail(f"ORIGIN:{rel(path)}",
                          f"$id must start with {USP_SCHEMA_BASE}")
            continue
        if schema_id in schema_ids:
            findings.fail(f"SCHEMAID:{rel(path)}",
                          f"duplicates $id from {rel(schema_ids[schema_id])}")
        schema_ids[schema_id] = path
        target = published_path(schema_id)
        if not target.is_file():
            findings.fail(f"PUBLISH:{schema_id}",
                          f"built site is missing {rel(target)}")
        else:
            try:
                if json.loads(target.read_text()).get("$id") != schema_id:
                    findings.fail(f"PUBLISH:{schema_id}",
                                  "published schema $id differs from source")
            except json.JSONDecodeError as exc:
                findings.fail(f"PUBLISH:{schema_id}", f"published JSON is invalid: {exc}")

    for path in iter_json_files():
        doc = json.loads(path.read_text())
        for pointer, node in walk(doc):
            if not isinstance(node, dict):
                continue
            for name, entries in node.items():
                if not name.startswith("dev.usp-protocol.") or not isinstance(entries, list):
                    continue
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    for field in ("spec", "schema"):
                        uri = entry.get(field)
                        if uri is not None and (
                                not isinstance(uri, str) or
                                not uri.startswith(USP_ORIGIN + "/")):
                            findings.fail(
                                f"ORIGIN:{rel(path)}:{pointer}/{name}/{field}",
                                f"{field} must use {USP_ORIGIN}")

    binding_targets = {
        OPENAPI: SITE / "schemas" / "openapi" / "usp-rest.json",
        OPENRPC: SITE / "schemas" / "openrpc" / "usp-mcp.json",
    }
    for source, target in binding_targets.items():
        if not target.is_file():
            findings.fail(f"PUBLISH:{rel(source)}", f"missing {rel(target)}")
            continue
        if json.loads(source.read_text()) != json.loads(target.read_text()):
            findings.fail(f"PUBLISH:{rel(source)}", "published binding differs from source")
        for pointer, node in walk(json.loads(source.read_text())):
            if not isinstance(node, dict) or not isinstance(node.get("$ref"), str):
                continue
            ref = node["$ref"]
            if ref.startswith(("https://ucp.dev/", "#")):
                continue
            if not ref.startswith(USP_SCHEMA_BASE):
                findings.fail(f"BINDINGREF:{rel(source)}:{pointer}",
                              "external binding $ref is not a canonical schema URI")

    required_files = [
        SITE / "specification" / "index.html",
        SITE / "services" / "rest.openapi.json",
        SITE / "services" / "mcp.openrpc.json",
        SITE / "spec" / "index.html",
        SITE / "CNAME",
    ]
    for path in required_files:
        if not path.is_file():
            findings.fail(f"PUBLISH:{rel(path)}", "required published path is missing")
    cname = SITE / "CNAME"
    if cname.is_file() and cname.read_text().strip() != "usp-protocol.dev":
        findings.fail("PUBLISH:CNAME", "published CNAME does not bind usp-protocol.dev")

    specification_html = SITE / "specification" / "index.html"
    if specification_html.is_file():
        html = specification_html.read_text()
        for fragment in sorted(canonical_fragments):
            escaped = re.escape(fragment)
            if not re.search(rf'\bid=(?:"{escaped}"|{escaped})(?:\s|>)', html):
                findings.fail(f"SPECFRAGMENT:{fragment}",
                              "built specification page is missing canonical anchor")

    type_uris = set()
    for path in iter_text_sources():
        type_uris.update(re.findall(
            r"https://usp-protocol\.dev/errors/[a-z0-9-]+", path.read_text(errors="replace")))
    for uri in sorted(type_uris):
        slug = uri.rsplit("/", 1)[1]
        if not (SITE / "errors" / slug / "index.html").is_file():
            findings.fail(f"PROBLEM:{uri}", "built site has no canonical problem page")

    check_playground_reachability(findings)

    registry = (REPO / "site-docs" / "namespace.md").read_text()
    for name in sorted(RESERVED_NAMESPACE_NAMES):
        if f"`{name}`" not in registry:
            findings.fail(f"NAMESPACE:{name}", "missing from namespace registry")


# ---------------------------------------------------------------------------
# check: coherence
#
# The three failure modes below all look like healthy prose. A field table can
# name a field the schema never had, a binding can grow an operation the other
# binding and the operation reference never hear about, and a binding can
# return an error code the normative matrix does not define. Each is invisible
# to review precisely because the text reads correctly on its own.
# ---------------------------------------------------------------------------

# Only bare pointers, where the section defines the object itself. A qualified
# pointer ("Response - [/$defs/Booking]") sits above an operation's *request*
# table, whose fields are deliberately not properties of the response object.
SCHEMA_POINTER_RE = re.compile(
    r"^> \*\*JSON Schema:\*\* \[/\$defs/(\w+)\]\(schemas/([\w.]+)\)\s*$", re.M)
FIELD_ROW_RE = re.compile(r"^\|\s*`([A-Za-z_][\w.\[\]]*)`\s*\|", re.M)

# Prose tables that legitimately name something other than a property of the
# cited $def. Each entry is (heading substring, reason).
NON_FIELD_TABLES = {
    "Slot state values",
    "Booking Status Lifecycle",
    "Permitted Transitions by Operation",
}


def _defs_properties(defs_doc: dict, name: str) -> set[str] | None:
    """Property names of a $def, following allOf/oneOf/anyOf one level."""
    node = defs_doc.get("$defs", {}).get(name)
    if node is None:
        return None
    props: set[str] = set()

    def walk(n, depth=0):
        if not isinstance(n, dict) or depth > 4:
            return
        props.update(n.get("properties", {}).keys())
        for kw in ("allOf", "oneOf", "anyOf"):
            for sub in n.get(kw, []) or []:
                walk(sub, depth + 1)
        for kw in ("then", "else", "if"):
            if kw in n:
                walk(n[kw], depth + 1)

    walk(node)
    return props


def check_prose_fields(findings: Findings) -> None:
    """Every field named in a prose table exists in the cited $def."""
    text = SPEC.read_text()
    cache: dict[str, dict] = {}
    checked = 0

    for match in SCHEMA_POINTER_RE.finditer(text):
        def_name, schema_file = match.group(1), match.group(2)
        path = SCHEMA_DIR / schema_file
        if not path.exists():
            findings.fail(f"PROSE:{schema_file}#{def_name}:missing-file",
                          f"specification cites schemas/{schema_file}, which does not exist")
            continue
        doc = cache.setdefault(schema_file, json.loads(path.read_text()))
        props = _defs_properties(doc, def_name)
        if props is None:
            findings.fail(f"PROSE:{schema_file}#{def_name}:missing-def",
                          f"specification cites $defs/{def_name} in {schema_file}, "
                          "which is not defined there")
            continue
        if not props:
            continue

        # The first field table after the pointer, up to the next heading or
        # the next pointer, is the one the pointer is describing.
        window = text[match.end():]
        stop = len(window)
        for pat in (r"\n#{2,6} ", r"\n> \*\*JSON Schema:\*\*"):
            m = re.search(pat, window)
            if m:
                stop = min(stop, m.start())
        window = window[:stop]
        if any(label in window for label in NON_FIELD_TABLES):
            continue

        table = re.search(r"^\| Field.*?(?:\n\|.*)+", window, re.M)
        if not table:
            continue
        checked += 1
        for row in FIELD_ROW_RE.finditer(table.group(0)):
            field = row.group(1).split(".")[0].split("[")[0]
            if field not in props:
                findings.fail(
                    f"PROSE:{schema_file}#{def_name}:{field}",
                    f"prose table documents {field!r}, which is not a property "
                    f"of $defs/{def_name} in {schema_file}")
    print(f"  checked {checked} prose field table(s)")


def check_transport_parity(findings: Findings) -> None:
    """REST and MCP expose the same operations, and §12 lists all of them."""
    openapi = json.loads(OPENAPI.read_text())
    openrpc = json.loads(OPENRPC.read_text())
    text = SPEC.read_text()

    rest_ops = {
        f"{method.upper()} {path}"
        for path, item in openapi.get("paths", {}).items()
        for method in item
        if method in {"get", "post", "put", "patch", "delete"}
        # Discovery, not an operation: no MCP method and no §12 row.
        and path != "/.well-known/usp"
    }
    mcp_methods = {m["name"] for m in openrpc.get("methods", [])}

    section = text[text.find("## 12. Operation Reference"):]
    section = section[:section.find("\n## 13.")]
    rows = re.findall(
        r"^\|\s*[^|]+\|\s*`(GET|POST|PUT|PATCH|DELETE)`\s*\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|",
        section, re.M)
    table_rest = {f"{verb} {path}" for verb, path, _ in rows}
    table_mcp = {mcp for _, _, mcp in rows}

    if len(rest_ops) != len(mcp_methods):
        findings.fail("PARITY:count",
                      f"REST exposes {len(rest_ops)} operations but MCP exposes "
                      f"{len(mcp_methods)}; §9.2.1 claims a total one-to-one mapping")

    for missing in sorted(rest_ops - table_rest):
        findings.fail(f"PARITY:section12-missing-rest:{missing}",
                      "OpenAPI defines this operation but §12 has no row for it")
    for extra in sorted(table_rest - rest_ops):
        findings.fail(f"PARITY:section12-phantom-rest:{extra}",
                      "§12 lists this operation but OpenAPI does not define it")
    for missing in sorted(mcp_methods - table_mcp):
        findings.fail(f"PARITY:section12-missing-mcp:{missing}",
                      "OpenRPC defines this method but §12 has no row for it")
    for extra in sorted(table_mcp - mcp_methods):
        findings.fail(f"PARITY:section12-phantom-mcp:{extra}",
                      "§12 lists this MCP method but OpenRPC does not define it")
    print(f"  {len(rest_ops)} REST / {len(mcp_methods)} MCP / {len(rows)} §12 rows")


PLATFORM_SECURITY_SCHEMES = {
    "HttpMessageSignature",
    "PlatformKeyPop",
    "BookingScopedCredential",
    "OAuth2Bearer",
    "ApiKey",
    "MutualTLS",
}

CONFIRM_REST_PATH = "/bookings/{booking_id}/confirm"
CONFIRM_MCP_METHOD = "usp_bookings_confirm"


def check_business_only_access(findings: Findings) -> None:
    """Confirm is business-only: not a platform or booking-scoped continuation."""
    openapi = json.loads(OPENAPI.read_text())
    openrpc = json.loads(OPENRPC.read_text())

    rest_confirm = openapi.get("paths", {}).get(CONFIRM_REST_PATH, {}).get("post")
    if not isinstance(rest_confirm, dict):
        findings.fail("ACCESS:confirmBooking:missing",
                      "OpenAPI is missing POST /bookings/{booking_id}/confirm")
    elif rest_confirm.get("x-usp-access") != "business_only":
        findings.fail("ACCESS:confirmBooking",
                      "POST /bookings/{booking_id}/confirm must set "
                      "x-usp-access: business_only")

    mcp_confirm = next(
        (m for m in openrpc.get("methods", []) if m.get("name") == CONFIRM_MCP_METHOD),
        None)
    if mcp_confirm is None:
        findings.fail("ACCESS:usp_bookings_confirm:missing",
                      "OpenRPC is missing usp_bookings_confirm")
    elif mcp_confirm.get("x-usp-access") != "business_only":
        findings.fail("ACCESS:usp_bookings_confirm",
                      "usp_bookings_confirm must set x-usp-access: business_only")

    for path, item in openapi.get("paths", {}).items():
        for method, op in item.items():
            if method not in {"get", "post", "put", "patch", "delete"}:
                continue
            if not isinstance(op, dict) or op.get("x-usp-access") != "business_only":
                continue
            for param in op.get("parameters", []) or []:
                if not isinstance(param, dict):
                    continue
                ref = param.get("$ref", "")
                name = param.get("name", "")
                if ref.endswith("/USP-Agent") or name == "USP-Agent":
                    findings.fail(
                        f"ACCESS:business_only:{method.upper()} {path}:usp-agent",
                        "business_only operations must not require USP-Agent")
            for req in op.get("security") or []:
                if not isinstance(req, dict):
                    continue
                bad = set(req) & PLATFORM_SECURITY_SCHEMES
                if bad:
                    findings.fail(
                        f"ACCESS:business_only:{method.upper()} {path}:security",
                        "business_only operations must not accept platform or "
                        f"booking-scoped schemes {sorted(bad)}")

    for method in openrpc.get("methods", []):
        if method.get("x-usp-access") != "business_only":
            continue
        name = method.get("name", "<unnamed>")
        blob = json.dumps(method)
        if "McpUspMetaPrivileged" in blob:
            findings.fail(
                f"ACCESS:business_only:{name}:privileged-meta",
                "business_only methods must not require privileged MCP _meta")
        for scheme in PLATFORM_SECURITY_SCHEMES:
            if scheme in blob:
                findings.fail(
                    f"ACCESS:business_only:{name}:{scheme}",
                    "business_only methods must not accept platform or "
                    f"booking-scoped scheme {scheme}")


def check_binding_error_codes(findings: Findings) -> None:
    """Every error code a binding can emit is defined in the §9.4 matrix, the
    9.4.3 table is well formed and holds exactly the OpenRPC USPProtocolError
    codes, and every 10.1.1 status agrees with its 9.4.3 row."""
    text = SPEC.read_text()
    protocol = spec_protocol_errors()
    for code, row in protocol.items():
        if "malformed" in row:
            findings.fail(f"ERRCODE:9.4.3:{code}", f"malformed row: {row['malformed']}")
    for code, status in sorted(spec_verification_errors().items()):
        row = protocol.get(code)
        if row is None:
            findings.fail(f"ERRCODE:10.1.1:{code}", "not a 9.4.3 row")
        elif "malformed" not in row and status not in map(str, row["statuses"]):
            findings.fail(f"ERRCODE:10.1.1:{code}",
                          f"10.1.1 says HTTP {status}; 9.4.3 says "
                          f"{' or '.join(map(str, row['statuses']))}")
    matrix = set(protocol) | spec_business_outcome_codes()
    # Extension codes are registered in their own sections by design.
    for marker in ("#### 11.1.6", "#### 11.4.9"):
        s = text.find(marker)
        if s != -1:
            matrix |= set(re.findall(r"^\|\s*`([a-z_]+)`\s*\|",
                                     text[s:s + 4000], re.M))

    openrpc = json.loads(OPENRPC.read_text())
    enum = set(resolve_pointer(
        openrpc, "/components/errors/USPProtocolError/data/properties/code/enum"))
    for code in sorted(enum - set(protocol)):
        findings.fail(f"ERRCODE:openrpc:{code}",
                      "OpenRPC USPProtocolError can emit this code but the "
                      "§9.4.3 table does not define it")
    for code in sorted(set(protocol) - enum):
        findings.fail(f"ERRCODE:9.4.3:{code}",
                      "9.4.3 row is not in the OpenRPC USPProtocolError code enum")

    openapi = json.loads(OPENAPI.read_text())
    slugs = set(re.findall(r"usp-protocol\.dev/errors/([a-z0-9-]+)",
                           json.dumps(openapi)))
    for slug in sorted(slugs):
        if slug.replace("-", "_") not in matrix:
            findings.fail(f"ERRCODE:openapi:{slug}",
                          "OpenAPI returns this Problem type but the §9.4 "
                          "matrix does not define a matching code")
    print(f"  {len(enum)} OpenRPC code(s) / {len(slugs)} Problem type(s) "
          f"against {len(matrix)} matrix entries")


def check_coherence(findings: Findings) -> None:
    check_prose_fields(findings)
    check_transport_parity(findings)
    check_business_only_access(findings)
    check_binding_error_codes(findings)


CHECKS = {
    "schemas": check_schemas,
    "refs": check_refs,
    "vectors": check_vectors,
    "authority": check_authority,
    "coherence": check_coherence,
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("check", choices=[*CHECKS, "all"])
    parser.add_argument("--expand", metavar="ID",
                        help="with vectors: print the expanded cases of one compose vector")
    args = parser.parse_args()
    if args.expand and args.check != "vectors":
        parser.error("--expand requires the vectors check")

    names = list(CHECKS) if args.check == "all" else [args.check]
    status = 0
    for name in names:
        print(f"== {name}")
        findings = Findings()
        if name == "vectors":
            check_vectors(findings, args.expand)
        else:
            CHECKS[name](findings)
        status |= findings.report(name)
    return status


if __name__ == "__main__":
    sys.exit(main())
