#!/usr/bin/env python3
# launch-check.py - machine checks for the Pakem Launch DoD (section 5).
#
# Usage: launch-check.py <project-dir>
#
# Reads <project-dir>/pakem.yaml, the `launch:` mapping:
#
#   launch:
#     web_root: apps/web/public   # dir served at / (static files)
#     pages_dir: apps/web/app     # Next.js app dir, or a dir of .html pages
#     live_url: https://example.com  # optional; enables HTTP status checks
#     readiness_doc: docs/launch-readiness.md  # optional; enables the
#                           # readiness check: the file must exist and
#                           # name all five operational areas (capacity,
#                           # failover, monitoring, rollout, rollback) as
#                           # markdown headings, one per area (H10-H14).
#     programmatic_routes:  # optional; routes generated at scale or
#       - "resep/[slug]"    # published by users, each must carry noindex
#                           # until a human review approves it (rule C2).
#                           # A reviewed route leaves the check by being
#                           # removed from this list (the review record
#                           # stays in the launch PR or project docs);
#                           # curated job-board routes are never listed.
#
# Checks: robots, sitemap, favicon, not-found page, og:image,
# title/description presence plus uniqueness per page, JSON-LD validity
# (rule C1), and noindex on declared programmatic routes (rule C2).
# When a readiness_doc is declared, the check also verifies the
# document exists and names all five operational areas (H10-H14).
# The readiness check verifies the sections exist, not that their
# contents are true; the truth of each section is proven by its written
# evidence in the launch PR.
# per field like Next.js does: a page's own literal wins, otherwise the
# nearest layout up the chain that declares the field, and those
# effective values count toward uniqueness. og:image counts from a real
# <meta property="og:image"> tag, or from an openGraph.images entry in
# metadata, not from a name-only tag, a mention in a comment, or prose.
# A Next.js generator
# file (robots.ts, sitemap.ts) counts where a static file would, because
# that is what the framework serves, but only on file presence: a static
# sitemap.xml is parsed for <loc> entries, a generator is not run, so its
# output is verified by the live smoke test instead. A page with
# generateMetadata is listed as skipped, not failed: its title is dynamic
# and a static scan cannot compare it. A Google Search Console
# verification file (google<hex>.html) is not a page and is excluded
# from the meta check. JSON-LD (rule C1) is checked only
# where it is literal text: a block built by a JS expression
# (JSON.stringify, dangerouslySetInnerHTML) cannot be evaluated
# statically, so it is listed as skipped, not failed. A block that
# parses as JSON is validated even when a string inside it mentions
# those markers; an empty block fails. Whether the
# markup matches the visible page cannot be checked statically at all;
# that is manual item H6 in templates/LAUNCH_CHECKLIST.md. The noindex
# check (rule C2) runs only on routes the project declares in
# programmatic_routes: a dynamic route dir alone proves nothing, because
# a curated listing (GenCV job pages) is intentionally indexed, so an
# undeclared route is never failed for lacking noindex. A declared route
# whose page uses generateMetadata is listed as skipped, not failed.
# Noindex resolves page-over-layout: the page's own literal robots
# wins over a layout's, and a robots value that cannot be resolved
# statically is unverifiable, so the route fails instead of passing
# on the layout's word.
# The HTTP status of the 404 page
# (and the 200 of robots, sitemap, favicon) is only checked when live_url
# is set; without it the check verifies the files exist and the status is
# proven by the smoke test in templates/LAUNCH_CHECKLIST.md instead.
#
# Exit 0 all launch checks pass, 1 any fails, 2 no launch section,
# 3 invalid launch configuration. Requires python3 with PyYAML, the same
# as pakem-check.sh. Stdlib only, no new dependency.

import json
import os
import re
import sys
import xml.etree.ElementTree as ET

try:
    import yaml
except ImportError:
    print("launch-web: FAIL: python3 PyYAML is required to read pakem.yaml",
          file=sys.stderr)
    sys.exit(3)


def _is_js_file(path):
    return path.endswith((".tsx", ".ts", ".jsx", ".js"))


def _strip_js_line_comments(text):
    """Text with // line comments removed, for JS/TS files only.

    Lexical: a // inside a string, a template literal, or a block
    comment is not a comment, and block comments are passed through
    untouched so strip_comments can remove them after. Never apply to
    .html: a // in unquoted markup text would be mangled."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in ("'", '"', "`"):
            quote = c
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == quote:
                    j += 1
                    break
                j += 1
            out.append(text[i:j])
            i = j
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j == -1 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            k = n if j == -1 else j + 2
            out.append(text[i:k])
            i = k
        else:
            out.append(c)
            i += 1
    return "".join(out)


GENERATE_METADATA_RE = re.compile(
    r"""export\s+(?:async\s+)?function\s+generateMetadata\b|"""
    r"""export\s+const\s+generateMetadata\s*=""")


def _has_generate_metadata(path, text):
    """True when the file really exports generateMetadata.

    A mention inside a comment (any kind) or in prose does not count,
    and a plain .html page never has it. Only an exported function or
    const declaration in a JS/TS file marks the page dynamic."""
    if not _is_js_file(path):
        return False
    text = strip_comments(_strip_js_line_comments(text))
    return bool(GENERATE_METADATA_RE.search(text))


def _skip_ws_comments(text, i, end):
    """Index of the next meaningful char at or after i."""
    while i < end:
        if text[i] in " \t\r\n":
            i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = end if j == -1 else j + 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = end if j == -1 else j + 2
        else:
            break
    return i


def _scan_value_end(text, i, end):
    """Index just past a value starting at i: the comma or closing
    brace at the caller's depth. Strings, template literals, comments,
    and nested (), [], {} are skipped as units."""
    depth = 0
    while i < end:
        c = text[i]
        if c in ("'", '"', "`"):
            quote = c
            i += 1
            while i < end:
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = end if j == -1 else j + 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = end if j == -1 else j + 2
        elif c in "([{":
            depth += 1
            i += 1
        elif c in ")]}":
            if depth == 0:
                return i
            depth -= 1
            i += 1
        elif c == "," and depth == 0:
            return i
        else:
            i += 1
    return i


def _classify_value(value):
    """(kind, text) for a top-level value. kind is "string" (text is
    the unquoted content), "object" (text is the literal including
    braces), "identifier" (text is the bare name), or "other" (call,
    template literal, expression)."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        inner = value[1:-1]
        if value[0] not in inner.replace("\\" + value[0], ""):
            return "string", inner.replace("\\" + value[0], value[0])
    if value.startswith("{") and value.endswith("}"):
        return "object", value
    if re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", value):
        return "identifier", value
    return "other", value


def _top_level_fields(span):
    """Direct (top-level) key/value pairs of a JS object literal.

    span is the object literal text including its outer braces, as
    returned by metadata_span, or the 1500-char fallback window when
    the literal cannot be delimited (then it is parsed to its end).
    Returns {key: (kind, value)}; see _classify_value for the kinds.
    Only direct properties are returned: a nested
    `openGraph: { title: ... }` never counts as the page title.
    Comments inside the literal are skipped, so a commented-out key
    does not count. Returns {} when the span holds no object."""
    span = span.strip()
    open_at = span.find("{")
    if open_at == -1:
        return {}
    if span.startswith("{") and span.endswith("}"):
        i = 1
        end = len(span) - 1
    else:
        i = open_at + 1
        end = len(span)
    fields = {}
    while i < end:
        i = _skip_ws_comments(span, i, end)
        if i >= end or span[i] == "}":
            break
        if span[i] in ("'", '"'):
            quote = span[i]
            j = i + 1
            chars = []
            while j < end and span[j] != quote:
                if span[j] == "\\":
                    j += 2
                    continue
                chars.append(span[j])
                j += 1
            key = "".join(chars)
            i = j + 1
        else:
            m = re.match(r"[A-Za-z_$][A-Za-z0-9_$]*", span[i:end])
            if not m:
                i += 1
                continue
            key = m.group(0)
            i += len(key)
        i = _skip_ws_comments(span, i, end)
        if i < end and span[i] == ":":
            i = _skip_ws_comments(span, i + 1, end)
            start = i
            i = _scan_value_end(span, i, end)
            fields[key] = _classify_value(span[start:i].strip())
        elif i < end and span[i] in (",", "}"):
            fields[key] = ("identifier", key)
        else:
            i = _scan_value_end(span, i, end)
        i = _skip_ws_comments(span, i, end)
        if i < end and span[i] == ",":
            i += 1
    return fields


def _resolve_field(fields, key, text):
    """(value, is_blank_literal) for one direct metadata property.

    A string counts as-is; a title object resolves its literal
    `absolute` first, then `default`; an identifier or shorthand
    resolves through a const of the same name declared before the
    metadata. Anything else (call, template, expression) has no
    literal value. A blank string is a literal, so it returns
    ("", True) instead of ("", False)."""
    if key not in fields:
        return "", False
    kind, value = fields[key]
    if kind == "string":
        return value.strip(), not value.strip()
    if kind == "object" and key == "title":
        inner = _top_level_fields(value)
        for sub in ("absolute", "default"):
            if sub in inner and inner[sub][0] == "string":
                resolved = inner[sub][1]
                return resolved.strip(), not resolved.strip()
        return "", False
    if kind == "identifier":
        const = const_value_before(text, value)
        if const != "":
            return const.strip(), not const.strip()
        return "", False
    return "", False
HTML_TITLE_RE = re.compile(r"<title[^>]*>([^<]+)</title>", re.IGNORECASE)
HTML_DESC_RE = re.compile(
    r"""<meta\s+[^>]*name\s*=\s*['"]description['"][^>]*content\s*=\s*(['"])(.*?)\1""",
    re.IGNORECASE)
HTML_DESC_RE2 = re.compile(
    r"""<meta\s+[^>]*content\s*=\s*(['"])(.*?)\1[^>]*name\s*=\s*['"]description['"]""",
    re.IGNORECASE)
# A real og:image declaration only: a <meta> tag whose property is
# exactly og:image. The Open Graph protocol requires property=, so a
# name-only tag does not count. A bare mention of the string in a
# comment or in prose does not count either. HTML comments and JS
# block comments are stripped first, so a commented-out tag does not
# count either.
OG_META_RE = re.compile(
    r"""<meta\s[^>]*\bproperty\s*=\s*['"]og:image['"]""",
    re.IGNORECASE)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
JSONLD_RE = re.compile(
    r"""<script[^>]*\btype\s*=\s*['"]application/ld\+json['"][^>]*>(.*?)</script>""",
    re.IGNORECASE | re.DOTALL)
HTML_NOINDEX_RE = re.compile(
    r"""<meta\s+[^>]*name\s*=\s*['"]robots['"][^>]*content\s*=\s*(['"])(.*?)\1""",
    re.IGNORECASE)
HTML_NOINDEX_RE2 = re.compile(
    r"""<meta\s+[^>]*content\s*=\s*(['"])(.*?)\1[^>]*name\s*=\s*['"]robots['"]""",
    re.IGNORECASE)


def strip_comments(text):
    """Text with HTML comments and JS block comments removed.

    Line comments are not stripped here: _strip_js_line_comments does
    that for JS/TS files only, because a // in unquoted HTML text
    would be mangled. Callers that need all three kinds strip line
    comments first, then this.
    """
    text = HTML_COMMENT_RE.sub("", text)
    text = JS_BLOCK_COMMENT_RE.sub("", text)
    return text

PAGE_NAMES = ("page.tsx", "page.ts", "page.jsx", "page.js")
LAYOUT_NAMES = ("layout.tsx", "layout.ts", "layout.jsx", "layout.js")
FAVICON_NAMES = ("favicon.ico", "favicon.png", "favicon.svg",
                 "icon.png", "icon.svg", "apple-icon.png")
NOT_FOUND_NAMES = ("not-found.tsx", "not-found.ts", "not-found.jsx",
                   "not-found.js", "404.html")
OG_NAMES = ("opengraph-image.tsx", "opengraph-image.ts",
            "opengraph-image.jsx", "opengraph-image.js",
            "opengraph-image.png", "opengraph-image.jpg",
            "opengraph-image.jpeg", "opengraph-image.webp")
# A Google Search Console verification file (google<hex>.html) is not
# a page: it is a one-line token file served from web_root. It is
# excluded from the meta check, not failed (skip-don't-fail).
GOOGLE_VERIFICATION_RE = re.compile(r"google[0-9a-fA-F]+\.html")


def _is_google_verification_file(name):
    """True for a Google Search Console verification filename."""
    return GOOGLE_VERIFICATION_RE.fullmatch(name) is not None
# Directories never scanned: hidden dirs, node_modules, the Next.js
# build dir, and caches. Framework dirs that hold no routable pages
# (api, components) are skipped only under pages_dir, never under
# web_root: web_root is served as-is, so a static site with
# public/build/about.html must have that page checked, not skipped.
SKIP_COMMON = {".git", "node_modules", ".next", "__pycache__"}
SKIP_APP_ONLY = {"api", "components"}


def _skip_dirs(parts, app_root):
    return any(p.startswith(".") or p in SKIP_COMMON or
               (app_root and p in SKIP_APP_ONLY) for p in parts)


class _DuplicateKeyError(ValueError):
    pass


def _construct_strict_mapping(loader, node):
    """Mapping constructor that rejects duplicate keys.

    yaml.safe_load silently lets a later key replace an earlier one,
    so a duplicated `web_root:` would pass with the wrong value. A
    duplicate key anywhere in pakem.yaml is a config error, not a
    value to guess at."""
    loader.flatten_mapping(node)
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in mapping:
            raise _DuplicateKeyError(
                f"duplicate key {key!r} in pakem.yaml "
                f"(line {key_node.start_mark.line + 1})")
        mapping[key] = loader.construct_object(value_node, deep=True)
    return mapping


class _StrictLoader(yaml.SafeLoader):
    pass


_StrictLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_strict_mapping)


def load_launch(project_dir):
    """Return (config, error, code). Code 2 means no launch section
    (the caller skips the check); code 3 means the section exists but
    is invalid (the caller fails, never silently skips). A duplicate
    key anywhere in pakem.yaml is invalid too. The file is read twice:
    once leniently, to tell absence from invalidity, and once
    strictly, and only when a launch section is present, so a project
    without one is never failed for a duplicate elsewhere."""
    path = os.path.join(project_dir, "pakem.yaml")
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
    except OSError:
        return None, f"cannot read {path}", 3
    try:
        data = yaml.safe_load(raw)
    except Exception as e:  # noqa: BLE001 - report the parse error
        return None, f"cannot parse {path}: {e}", 3
    if not isinstance(data, dict):
        return None, f"{path} must be a mapping", 3
    if "launch" not in data:
        return None, "no launch: section in pakem.yaml", 2
    if not isinstance(data["launch"], dict):
        return None, "launch: must be a mapping", 3
    try:
        yaml.load(raw, Loader=_StrictLoader)
    except _DuplicateKeyError as e:
        return None, f"cannot parse {path}: {e}", 3
    except Exception as e:  # noqa: BLE001 - report the parse error
        return None, f"cannot parse {path}: {e}", 3
    launch = data["launch"]
    web_root = launch.get("web_root")
    if not isinstance(web_root, str) or not web_root.strip():
        return None, "launch.web_root must be a non-empty path string", 3
    pages_dir = launch.get("pages_dir")
    if pages_dir is not None and (not isinstance(pages_dir, str) or
                                  not pages_dir.strip()):
        return None, "launch.pages_dir must be a non-empty path string", 3
    live_url = launch.get("live_url")
    if live_url is not None and (not isinstance(live_url, str) or
                                 not live_url.strip()):
        return None, "launch.live_url must be a non-empty URL string", 3
    readiness_doc = launch.get("readiness_doc")
    if readiness_doc is not None and (not isinstance(readiness_doc, str) or
                                      not readiness_doc.strip()):
        return None, "launch.readiness_doc must be a non-empty path string", 3
    routes = launch.get("programmatic_routes")
    if routes is None:
        routes = []
    elif (not isinstance(routes, list) or
          any(not isinstance(r, str) or not r.strip() or
              r.strip().startswith("/") or ".." in r.split("/")
              for r in routes)):
        return None, ("launch.programmatic_routes must be a list of "
                      "relative route paths"), 3
    return {"web_root": web_root.strip(),
            "pages_dir": pages_dir.strip() if pages_dir else None,
            "live_url": live_url.strip().rstrip("/") if live_url else None,
            "readiness_doc": readiness_doc.strip() if readiness_doc else None,
            "programmatic_routes": [r.strip().strip("/") for r in routes]}, "", 0


READINESS_AREAS = (
    ("capacity", "capacity"),
    ("failover", "failover"),
    ("monitoring", "monitoring"),
    ("rollout", "rollout"),
    ("rollback", "rollback"),
)


def _normalize_heading(text):
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def _extract_headings(text):
    """Return the normalized text of the real Markdown headings in
    text: ATX headings (# ...) and Setext headings (a text line
    followed by === or ---), outside fenced code blocks. A heading-like
    line inside a fenced example is literal text, not a heading."""
    headings = []
    lines = text.splitlines()
    in_fence = False
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            i += 1
            continue
        if in_fence:
            i += 1
            continue
        if stripped.startswith("#"):
            headings.append(_normalize_heading(stripped.lstrip("#").strip()))
            i += 1
            continue
        if (stripped and i + 1 < len(lines)
                and re.fullmatch(r"[=-]+", lines[i + 1].strip())):
            headings.append(_normalize_heading(stripped))
            i += 2
            continue
        i += 1
    return headings


def check_readiness(project_dir, readiness_doc):
    """Return (ok, detail). The file must exist and name all five
    operational areas as markdown headings, one per area. Only the
    presence of the sections is checked, never the truth of their
    contents: the numbers and the plans are proven by the written
    evidence in the launch PR (checklist H10-H14)."""
    path = resolve(project_dir, readiness_doc)
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return False, f"readiness_doc {readiness_doc} not found"
    headings = _extract_headings(text)
    used = set()
    missing = []
    for name, keyword in READINESS_AREAS:
        match = next((i for i, heading in enumerate(headings)
                      if i not in used and keyword in heading), None)
        if match is None:
            missing.append(name)
        else:
            used.add(match)
    if missing:
        return False, ("readiness_doc " + readiness_doc +
                       " has no section for: " + ", ".join(missing))
    return True, ""


def resolve(project_dir, value):
    if os.path.isabs(value):
        return value
    return os.path.join(project_dir, value)


def find_in(dirs, names):
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        for name in names:
            if os.path.isfile(os.path.join(d, name)):
                return os.path.join(d, name)
    return ""


def check_robots(web_root, pages_dir):
    if find_in([web_root, pages_dir], ["robots.txt"]):
        return True, ""
    if find_in([pages_dir], ["robots.ts", "robots.js"]):
        return True, ""
    return False, "no robots.txt in web_root and no robots.ts in pages_dir"


def check_sitemap(web_root, pages_dir):
    static = find_in([web_root, pages_dir], ["sitemap.xml"])
    if static:
        try:
            root = ET.parse(static).getroot()
        except ET.ParseError as e:
            return False, f"sitemap.xml does not parse as XML: {e}"
        tag = root.tag.split("}")[-1]
        if tag not in ("urlset", "sitemapindex"):
            return False, f"sitemap.xml root is <{tag}>, want urlset or sitemapindex"
        locs = [el for el in root.iter() if el.tag.split("}")[-1] == "loc"]
        if not locs:
            return False, "sitemap.xml has no <loc> entries"
        return True, ""
    if find_in([pages_dir], ["sitemap.ts", "sitemap.js"]):
        return True, ""
    return False, "no sitemap.xml in web_root and no sitemap.ts in pages_dir"


def check_favicon(web_root, pages_dir):
    found = find_in([web_root, pages_dir], list(FAVICON_NAMES))
    if found:
        return True, "", os.path.basename(found)
    return False, "no favicon (favicon.ico/png/svg, icon.png) in web_root or pages_dir", ""


def check_not_found(project_dir, web_root, pages_dir):
    if find_in([web_root, pages_dir], list(NOT_FOUND_NAMES)):
        return True, ""
    nested = os.path.join(pages_dir or project_dir, "pages")
    if find_in([nested], ["404.tsx", "404.ts", "404.jsx", "404.js"]):
        return True, ""
    return False, "no not-found page (not-found.tsx or 404.html) in pages_dir or web_root"


def scan_text_files(dirs):
    for d, app_root in dirs:
        if not d or not os.path.isdir(d):
            continue
        for dirpath, dirnames, filenames in os.walk(d):
            rel_parts = os.path.relpath(dirpath, d).split(os.sep)
            rel_parts = [] if rel_parts == ["."] else rel_parts
            dirnames[:] = [x for x in dirnames
                           if not _skip_dirs(rel_parts + [x], app_root)]
            for name in filenames:
                if name.endswith((".tsx", ".ts", ".jsx", ".js", ".html")):
                    yield os.path.join(dirpath, name)


def check_og_image(web_root, pages_dir):
    if find_in([pages_dir], list(OG_NAMES)):
        return True, ""
    for path in scan_text_files([(web_root, False), (pages_dir, True)]):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue
        if _is_js_file(path):
            text = strip_comments(_strip_js_line_comments(text))
        else:
            text = strip_comments(text)
        if OG_META_RE.search(text):
            return True, ""
        # Next.js metadata can declare the image without a meta tag:
        # openGraph: { images: [...] } generates the og:image tag.
        # Only an images key directly inside the openGraph object
        # counts; an images key elsewhere (twitter.images, a comment)
        # does not.
        span = metadata_span(text)
        if span:
            fields = _top_level_fields(span)
            if "openGraph" in fields and fields["openGraph"][0] == "object":
                inner = _top_level_fields(fields["openGraph"][1])
                if "images" in inner:
                    return True, ""
    return False, ('no opengraph-image file, no <meta property="og:image"> '
                   'tag, and no openGraph.images in any scanned page')


_IDENT_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                         "abcdefghijklmnopqrstuvwxyz0123456789_$")


def _find_metadata_export(text):
    """Index of a real `export const metadata` declaration, or -1.

    A longer name such as `export const metadata2` is not a match:
    the char after the marker must not be an identifier char. The
    search continues past such false matches, so a file that declares
    `metadata2` before the real `metadata` still finds the real one."""
    marker = "export const metadata"
    at = text.find(marker)
    while at != -1:
        after = at + len(marker)
        if after >= len(text) or text[after] not in _IDENT_CHARS:
            return at
        at = text.find(marker, at + 1)
    return -1


def metadata_span(text):
    """The metadata declaration only, not the 1500 chars after it.

    Finds the first metadata marker, then the object literal that
    follows it, matched with a brace counter that skips quoted strings.
    The marker must be the whole name `metadata`, not a longer one
    such as `metadata2`. Returns "" when the declaration cannot be
    delimited; callers fall back to the window after the marker in
    that case.
    """
    at = _find_metadata_export(text)
    if at == -1:
        at = text.find("pageMetadata(")
    if at == -1:
        return ""
    open_at = text.find("{", at)
    if open_at == -1:
        return ""
    depth = 0
    quote = None
    i = open_at
    while i < len(text):
        c = text[i]
        if quote is not None:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in ("'", '"', "`"):
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[open_at:i + 1]
        i += 1
    return text[at:at + 1500]


def layout_values(path):
    """(has_title, has_desc, title, desc, title_blank, desc_blank)
    for a layout file.

    Values are literal strings only, resolved from the metadata
    object's direct properties: a string, a title object with a
    literal `absolute` (then `default`), or a module-level
    `const title = '...'` declared before the metadata and referenced
    as `{ title }` or `title: title`. A const declared after the
    metadata cannot feed it (TDZ at runtime), and an unrelated const
    never counts. A blank literal (' ') is reported through
    title_blank/desc_blank, so the caller fails it instead of skipping
    the page as non-literal. An identifier with no literal value is
    reported as not comparable (has_* True, value "", blank False),
    not as a duplicate.
    """
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return False, False, "", "", False, False
    span = metadata_span(text)
    if not span:
        return False, False, "", "", False, False
    fields = _top_level_fields(span)
    title, title_blank = _resolve_field(fields, "title", text)
    desc, desc_blank = _resolve_field(fields, "description", text)
    return ("title" in fields, "description" in fields,
            title, desc, title_blank, desc_blank)


def const_value_before(text, key):
    """Raw value of `const <key> = '...'` declared before the metadata.

    A page that writes `const title = 'Home'` above
    `export const metadata = { title }` has the literal title 'Home',
    not the layout's title. Same rule as layout_values: a const
    declared after the metadata cannot feed it (TDZ at runtime), so
    only the head is searched. Returns "" when there is no such const.
    The value is returned unstripped, so a blank const (' ') stays
    distinguishable from a missing one; callers strip it.
    """
    at = _find_metadata_export(text)
    if at == -1:
        at = text.find("pageMetadata(")
    head = text[:at] if at != -1 else ""
    m = re.search(r"""const\s+""" + re.escape(key) +
                  r"""\s*=\s*(['"])(.*?)\1""", head)
    return m.group(2) if m else ""


def check_meta(project_dir, web_root, pages_dir):
    pages = []
    seen = set()
    skipped = []
    for d, app_root in [(pages_dir, True), (web_root, False)]:
        if not d or not os.path.isdir(d):
            continue
        for dirpath, dirnames, filenames in os.walk(d):
            rel_parts = os.path.relpath(dirpath, d).split(os.sep)
            rel_parts = [] if rel_parts == ["."] else rel_parts
            dirnames[:] = [x for x in dirnames
                           if not _skip_dirs(rel_parts + [x], app_root)]
            for name in filenames:
                path = os.path.join(dirpath, name)
                if path in seen:
                    continue
                if name in PAGE_NAMES:
                    pages.append(path)
                    seen.add(path)
                elif (name.endswith(".html") and name != "404.html" and
                        not _is_google_verification_file(name)):
                    pages.append(path)
                    seen.add(path)
    if not pages:
        return False, "no pages found to check (no page.* or .html under pages_dir or web_root)", skipped
    titles = {}
    descriptions = {}
    failures = []
    for path in sorted(pages):
        rel = os.path.relpath(path, project_dir)
        if rel.startswith(".."):
            rel = os.path.relpath(path, pages_dir or web_root)
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            failures.append(f"{rel}: unreadable")
            continue
        if _has_generate_metadata(path, text):
            skipped.append(rel)
            continue
        if path.endswith(".html"):
            title = HTML_TITLE_RE.search(text)
            desc = HTML_DESC_RE.search(text) or HTML_DESC_RE2.search(text)
            if not title or not title.group(1).strip():
                failures.append(f"{rel}: no <title>")
            else:
                titles.setdefault(title.group(1).strip(), []).append(rel)
            if not desc or not desc.group(2).strip():
                failures.append(f"{rel}: no meta description")
            else:
                descriptions.setdefault(desc.group(2).strip(), []).append(rel)
            continue
        span = metadata_span(text)
        fields = _top_level_fields(span) if span else {}
        title, title_blank = _resolve_field(fields, "title", text)
        desc, desc_blank = _resolve_field(fields, "description", text)
        if title and desc:
            titles.setdefault(title, []).append(rel)
            descriptions.setdefault(desc, []).append(rel)
            continue
        if span and (("title" in fields and not title) or
                     ("description" in fields and not desc)):
            blank = []
            if "title" in fields and not title:
                blank.append("title")
            if "description" in fields and not desc:
                blank.append("description")
            failures.append(f"{rel}: {' and '.join(blank)} is blank")
            continue
        # Merge per field, like Next.js does: the page's own literal
        # wins, otherwise the nearest layout up the chain that declares
        # the field. A field declared with no literal value (an
        # identifier) is not comparable, and blocks inheritance of
        # that field from layouts further up.
        inherited_title = ""
        inherited_desc = ""
        inherited_title_blank = False
        inherited_desc_blank = False
        title_seen = False
        desc_seen = False
        here = os.path.dirname(path)
        while True:
            for layout in LAYOUT_NAMES:
                candidate = os.path.join(here, layout)
                if not os.path.isfile(candidate):
                    continue
                has_title, has_desc, value_title, value_desc, \
                    blank_title, blank_desc = layout_values(candidate)
                if has_title and not title_seen:
                    title_seen = True
                    inherited_title = value_title
                    inherited_title_blank = blank_title
                if has_desc and not desc_seen:
                    desc_seen = True
                    inherited_desc = value_desc
                    inherited_desc_blank = blank_desc
                break
            if title_seen and desc_seen:
                break
            parent = os.path.dirname(here)
            if parent == here:
                break
            here = parent
            if pages_dir and not os.path.abspath(here).startswith(
                    os.path.abspath(pages_dir)):
                break
        title = title or inherited_title
        desc = desc or inherited_desc
        missing = []
        blank_inherited = []
        if title:
            titles.setdefault(title, []).append(rel)
        elif title_seen:
            if inherited_title_blank:
                blank_inherited.append("title")
            else:
                skipped.append(f"{rel} (inherited title not a literal)")
        else:
            missing.append("title")
        if desc:
            descriptions.setdefault(desc, []).append(rel)
        elif desc_seen:
            if inherited_desc_blank:
                blank_inherited.append("description")
            else:
                skipped.append(f"{rel} (inherited description not a literal)")
        else:
            missing.append("description")
        if blank_inherited:
            failures.append(
                f"{rel}: {' and '.join(blank_inherited)} is blank "
                "(inherited from a layout)")
        if missing:
            failures.append(
                f"{rel}: no literal {' and '.join(missing)} in metadata")
        continue
    for value, where in titles.items():
        if len(where) > 1:
            failures.append(f"duplicate title {value!r} in {', '.join(where)}")
    for value, where in descriptions.items():
        if len(where) > 1:
            failures.append(f"duplicate description {value[:60]!r} in {', '.join(where)}")
    if failures:
        return False, "; ".join(failures), skipped
    return True, "", skipped


def _jsonld_item_ok(item):
    """A JSON-LD node is usable when it names its vocabulary and type."""
    if not isinstance(item, dict):
        return False
    if "@context" not in item:
        return False
    if "@type" in item:
        return True
    graph = item.get("@graph")
    return (isinstance(graph, list) and bool(graph) and
            all(isinstance(e, dict) and "@type" in e for e in graph))


def check_json_ld(web_root, pages_dir):
    """(ok, detail, skipped) for rule C1, the machine-checkable half.

    Every literal <script type="application/ld+json"> block must parse
    as JSON and carry @context plus @type (or a @graph of typed nodes).
    A block built by a JS expression is unverifiable statically and is
    listed as skipped; a page with no JSON-LD passes vacuously. Whether
    the markup matches the visible page is manual item H6, not this
    check."""
    failures = []
    skipped = []
    for path in scan_text_files([(web_root, False), (pages_dir, True)]):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue
        # A // comment containing a script block must not count:
        # an empty block in a comment is not an empty block on the
        # page. Line comments are stripped for JS/TS files only.
        if _is_js_file(path):
            text = strip_comments(_strip_js_line_comments(text))
        else:
            text = HTML_COMMENT_RE.sub("", text)
            text = JS_BLOCK_COMMENT_RE.sub("", text)
        if pages_dir and os.path.abspath(path).startswith(
                os.path.abspath(pages_dir)):
            rel = os.path.relpath(path, pages_dir)
        else:
            rel = os.path.relpath(path, web_root)
        for n, m in enumerate(JSONLD_RE.finditer(text), 1):
            body = m.group(1).strip()
            if not body:
                failures.append(f"{rel}: JSON-LD block {n} is empty")
                continue
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError as e:
                if _is_js_file(path) and ("JSON.stringify" in body or
                                          "__html" in body or
                                          "${" in body or
                                          body.startswith("`")):
                    skipped.append(f"{rel} (JSON-LD block {n} is a JS "
                                   "expression, not literal JSON)")
                    continue
                failures.append(f"{rel}: JSON-LD block {n} does not parse "
                                f"as JSON: {e}")
                continue
            nodes = parsed if isinstance(parsed, list) else [parsed]
            if not nodes or not all(_jsonld_item_ok(x) for x in nodes):
                failures.append(f"{rel}: JSON-LD block {n} has no @context "
                                "and @type (or @graph of typed nodes)")
    if failures:
        return False, "; ".join(failures), skipped
    return True, "", skipped


def _robots_verdict(path):
    """'noindex' | 'index' | 'unverifiable' | 'none' for one file.

    The file's own declaration wins. A literal `robots` in the
    metadata object is read from its direct property only: a string
    containing noindex, or an object with a literal `index: false`,
    is noindex; a string without it, or an object with a literal
    `index: true`, is index. A robots value that is an identifier or
    an expression cannot be resolved statically, so it is
    unverifiable. An object without an `index` key says nothing. An
    HTML robots meta tag decides the same way when the metadata says
    nothing, and a noindex tag wins over an indexable metadata value:
    search engines take the most restrictive directive. A nested
    `openGraph: { index: false }` is not a robots directive and never
    counts. Comments are stripped first, so a commented-out tag or
    key does not count."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return "none"
    # A // comment mentioning a robots meta tag must not count, the
    # same class as the og:image and generateMetadata line-comment
    # fixes: strip line comments for JS/TS files first.
    if _is_js_file(path):
        text = strip_comments(_strip_js_line_comments(text))
    else:
        text = strip_comments(text)
    meta_verdict = "none"
    span = metadata_span(text)
    if span:
        fields = _top_level_fields(span)
        if "robots" in fields:
            kind, value = fields["robots"]
            if kind == "string":
                meta_verdict = ("noindex" if "noindex" in value.lower()
                                else "index")
            elif kind == "object":
                inner = _top_level_fields(value)
                if "index" in inner:
                    index_kind, index_value = inner["index"]
                    if index_kind == "identifier" and index_value == "false":
                        meta_verdict = "noindex"
                    elif index_kind == "identifier" and index_value == "true":
                        meta_verdict = "index"
                    else:
                        meta_verdict = "unverifiable"
            else:
                meta_verdict = "unverifiable"
    tag_verdict = "none"
    for rx in (HTML_NOINDEX_RE, HTML_NOINDEX_RE2):
        m = rx.search(text)
        if m:
            tag_verdict = ("noindex" if "noindex" in m.group(2).lower()
                           else "index")
            break
    if "noindex" in (meta_verdict, tag_verdict):
        return "noindex"
    if "index" in (meta_verdict, tag_verdict):
        return "index"
    if "unverifiable" in (meta_verdict, tag_verdict):
        return "unverifiable"
    return "none"


def check_noindex(project_dir, web_root, pages_dir, routes):
    """(ok, detail, skipped) for rule C2 on declared routes only.

    Each route in programmatic_routes must carry a noindex signal in
    its own page/layout files or in a layout further up the chain, the
    same nesting Next.js itself applies. Noindex resolves
    page-over-layout: the page's own literal robots wins over a
    layout's, so a page that declares `index: true` fails even when a
    layout says noindex, and a page whose robots cannot be resolved
    statically fails instead of passing on the layout's word. A layout
    noindex still applies when the page itself declares no robots. A
    route whose page builds its metadata with generateMetadata cannot
    be verified statically and is listed as skipped. Routes are never
    inferred: an undeclared dynamic route is not failed, because a
    curated listing may be indexed on purpose (GenCV job pages, the C2
    exception)."""
    failures = []
    skipped = []
    roots = [d for d in (pages_dir, web_root) if d]
    for route in routes:
        target = None
        for root in roots:
            candidate = os.path.join(root, route)
            if os.path.exists(candidate):
                target = candidate
                break
        if target is None:
            failures.append(f"programmatic route {route!r} not found under "
                            "pages_dir or web_root")
            continue
        rel = os.path.relpath(target, project_dir)
        files = []
        if os.path.isfile(target):
            files.append(target)
        else:
            for name in sorted(os.listdir(target)):
                p = os.path.join(target, name)
                if (os.path.isfile(p) and
                        (name in PAGE_NAMES or name in LAYOUT_NAMES or
                         name.endswith(".html"))):
                    files.append(p)
            root = pages_dir or web_root
            here = os.path.abspath(target)
            stop = os.path.abspath(root)
            while here != stop:
                here = os.path.dirname(here)
                for layout in LAYOUT_NAMES:
                    candidate = os.path.join(here, layout)
                    if os.path.isfile(candidate):
                        files.append(candidate)
                if here == stop or not here.startswith(stop):
                    break
        if not files:
            failures.append(f"programmatic route {route!r} has no page or "
                            "layout file to check")
            continue
        dynamic = False
        decided = False
        for path in files:
            try:
                with open(path, "r", encoding="utf-8",
                          errors="ignore") as f:
                    text = f.read()
            except OSError:
                continue
            if _has_generate_metadata(path, text):
                dynamic = True
            verdict = _robots_verdict(path)
            if verdict == "noindex":
                decided = True
                break
            if verdict == "index":
                failures.append(
                    f"programmatic route {route!r} is indexable: "
                    f"{os.path.relpath(path, project_dir)} declares robots "
                    "that allow indexing, overriding the noindex default")
                decided = True
                break
            if verdict == "unverifiable":
                failures.append(
                    f"programmatic route {route!r} has robots metadata "
                    "that cannot be resolved statically in "
                    f"{os.path.relpath(path, project_dir)}; noindex is "
                    "unverified until human review")
                decided = True
                break
            # "none": this file declares no robots, keep walking up.
        if decided:
            continue
        if dynamic:
            skipped.append(f"{rel} (generateMetadata, noindex verified "
                           "in the live smoke test)")
            continue
        failures.append(f"programmatic route {route!r} has no noindex "
                        "signal in its page or layout metadata")
    if failures:
        return False, "; ".join(failures), skipped
    return True, "", skipped


def check_live(live_url, favicon_name):
    import urllib.request
    import urllib.error
    failures = []
    for path, want in (("/__pakem_check_404_probe__", 404),
                       ("/robots.txt", 200),
                       ("/sitemap.xml", 200),
                       ("/" + (favicon_name or "favicon.ico"), 200)):
        url = live_url + path
        req = urllib.request.Request(url, headers={"User-Agent": "pakem-check/2.3.0"})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                got = resp.status
        except urllib.error.HTTPError as e:
            got = e.code
        except Exception as e:  # noqa: BLE001 - network failure is a failed check
            failures.append(f"{url}: unreachable ({e})")
            continue
        if got != want:
            failures.append(f"{url}: want HTTP {want}, got {got}")
    if failures:
        return False, "; ".join(failures)
    return True, ""


def main(argv):
    if len(argv) != 2:
        print("usage: launch-check.py <project-dir>", file=sys.stderr)
        return 3
    project_dir = argv[1]
    config, error, code = load_launch(project_dir)
    if config is None:
        print(f"launch-web: SKIP: {error}" if code == 2 else
              f"launch-web: FAIL: {error}")
        return code
    web_root = resolve(project_dir, config["web_root"])
    pages_dir = resolve(project_dir, config["pages_dir"]) if config["pages_dir"] else None
    favicon_ok, favicon_detail, favicon_name = check_favicon(web_root, pages_dir)
    checks = [
        ("robots", check_robots(web_root, pages_dir)),
        ("sitemap", check_sitemap(web_root, pages_dir)),
        ("favicon", (favicon_ok, favicon_detail)),
        ("not-found", check_not_found(project_dir, web_root, pages_dir)),
        ("og-image", check_og_image(web_root, pages_dir)),
    ]
    meta_ok, meta_detail, skipped = check_meta(project_dir, web_root, pages_dir)
    checks.append(("meta", (meta_ok, meta_detail)))
    jsonld_ok, jsonld_detail, jsonld_skipped = check_json_ld(web_root, pages_dir)
    checks.append(("json-ld", (jsonld_ok, jsonld_detail)))
    if config["programmatic_routes"]:
        noindex_ok, noindex_detail, noindex_skipped = check_noindex(
            project_dir, web_root, pages_dir, config["programmatic_routes"])
        checks.append(("noindex", (noindex_ok, noindex_detail)))
    else:
        noindex_skipped = []
        print("launch-web: noindex: skipped (no programmatic_routes in "
              "pakem.yaml; undeclared routes are never failed)")
    if config["readiness_doc"]:
        checks.append(("readiness", check_readiness(
            project_dir, config["readiness_doc"])))
    else:
        print("launch-web: readiness: skipped (no readiness_doc in "
              "pakem.yaml; the five operational areas are manual "
              "checklist items H10-H14)")
    if config["live_url"]:
        checks.append(("live", check_live(config["live_url"], favicon_name)))
    else:
        print("launch-web: live: skipped (no live_url in pakem.yaml; "
              "HTTP statuses are proven by the Launch DoD smoke test)")
    passed = 0
    failed = 0
    for name, (ok, detail) in checks:
        if ok:
            print(f"launch-web: {name} ok")
            passed += 1
        else:
            print(f"launch-web: {name} FAIL: {detail}")
            failed += 1
    if skipped:
        print("launch-web: meta: skipped (dynamic pages, or inherited "
              f"metadata with no literal value): {', '.join(skipped)}")
    if jsonld_skipped:
        print("launch-web: json-ld: skipped (not literal JSON, verify in "
              f"the live smoke test): {', '.join(jsonld_skipped)}")
    if noindex_skipped:
        print("launch-web: noindex: skipped (generateMetadata, verify in "
              f"the live smoke test): {', '.join(noindex_skipped)}")
    print(f"launch-web: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
