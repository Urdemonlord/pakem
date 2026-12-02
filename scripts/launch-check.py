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
#     programmatic_routes:  # optional; routes generated at scale or
#       - "resep/[slug]"    # published by users, each must carry noindex
#                           # until a human review approves it (rule C2)
#
# Checks: robots, sitemap, favicon, not-found page, og:image,
# title/description presence plus uniqueness per page, JSON-LD validity
# (rule C1), and noindex on declared programmatic routes (rule C2).
# per field like Next.js does: a page's own literal wins, otherwise the
# nearest layout up the chain that declares the field, and those
# effective values count toward uniqueness. og:image counts from a real
# <meta property="og:image"> or <meta name="og:image"> tag, or from an
# openGraph.images entry in metadata, not from a mention in a comment
# or prose. A Next.js generator
# file (robots.ts, sitemap.ts) counts where a static file would, because
# that is what the framework serves, but only on file presence: a static
# sitemap.xml is parsed for <loc> entries, a generator is not run, so its
# output is verified by the live smoke test instead. A page with
# generateMetadata is listed as skipped, not failed: its title is dynamic
# and a static scan cannot compare it. JSON-LD (rule C1) is checked only
# where it is literal text: a block built by a JS expression
# (JSON.stringify, dangerouslySetInnerHTML) cannot be evaluated
# statically, so it is listed as skipped, not failed. Whether the
# markup matches the visible page cannot be checked statically at all;
# that is manual item H6 in templates/LAUNCH_CHECKLIST.md. The noindex
# check (rule C2) runs only on routes the project declares in
# programmatic_routes: a dynamic route dir alone proves nothing, because
# a curated listing (GenCV job pages) is intentionally indexed, so an
# undeclared route is never failed for lacking noindex. A declared route
# whose page uses generateMetadata is listed as skipped, not failed.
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


def quoted_value(text, key):
    """Value of `key: '...'` or `key: "..."` in text, or "".

    The closing quote must match the opening quote, so an apostrophe
    inside a double-quoted value (or the reverse) survives intact.
    """
    for quote in ("'", '"'):
        m = re.search(re.escape(key) + r"""\s*:\s*""" + quote +
                      r"""([^""" + quote + r"""]*)""" + quote, text)
        if m:
            return m.group(1)
    return ""


TITLE_KEY_RE = re.compile(r"""\btitle\s*:""")
DESC_KEY_RE = re.compile(r"""\bdescription\b""")
HTML_TITLE_RE = re.compile(r"<title[^>]*>([^<]+)</title>", re.IGNORECASE)
HTML_DESC_RE = re.compile(
    r"""<meta\s+[^>]*name\s*=\s*['"]description['"][^>]*content\s*=\s*(['"])(.*?)\1""",
    re.IGNORECASE)
HTML_DESC_RE2 = re.compile(
    r"""<meta\s+[^>]*content\s*=\s*(['"])(.*?)\1[^>]*name\s*=\s*['"]description['"]""",
    re.IGNORECASE)
# A real og:image declaration only: a <meta> tag whose property or name
# is exactly og:image. A bare mention of the string in a comment or in
# prose does not count. HTML comments and JS block comments are stripped
# first, so a commented-out tag does not count either.
OG_META_RE = re.compile(
    r"""<meta\s[^>]*\b(?:property|name)\s*=\s*['"]og:image['"]""",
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
# Next.js metadata robots: { index: false } or robots: "noindex".
# The span is the metadata object literal only (see metadata_span).
ROBOTS_INDEX_FALSE_RE = re.compile(r"""\bindex\s*:\s*false\b""")
ROBOTS_NOINDEX_RE = re.compile(
    r"""\brobots\s*:\s*['"][^'"]*noindex[^'"]*['"]""", re.IGNORECASE)


def strip_comments(text):
    """Text with HTML comments and JS block comments removed.

    The generateMetadata checks use this so a mention inside a comment
    does not mark a page dynamic. Same strip the og:image, JSON-LD,
    and noindex checks already apply.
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


def load_launch(project_dir):
    """Return (config, error, code). Code 2 means no launch section
    (the caller skips the check); code 3 means the section exists but
    is invalid (the caller fails, never silently skips)."""
    path = os.path.join(project_dir, "pakem.yaml")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except OSError:
        return None, f"cannot read {path}", 3
    except Exception as e:  # noqa: BLE001 - report the parse error
        return None, f"cannot parse {path}: {e}", 3
    if not isinstance(data, dict) or not isinstance(data.get("launch"), dict):
        return None, "no launch: section in pakem.yaml", 2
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
            "programmatic_routes": [r.strip().strip("/") for r in routes]}, "", 0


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
        text = HTML_COMMENT_RE.sub("", text)
        text = JS_BLOCK_COMMENT_RE.sub("", text)
        if OG_META_RE.search(text):
            return True, ""
        # Next.js metadata can declare the image without a meta tag:
        # openGraph: { images: [...] } generates the og:image tag.
        span = metadata_span(text)
        if span and "openGraph" in span and \
                re.search(r"""\bimages\s*:""", span):
            return True, ""
    return False, ('no opengraph-image file, no <meta property="og:image"> '
                   'tag, and no openGraph.images in any scanned page')


def metadata_span(text):
    """The metadata declaration only, not the 1500 chars after it.

    Finds the first metadata marker, then the object literal that
    follows it, matched with a brace counter that skips quoted strings.
    Returns "" when the declaration cannot be delimited; callers fall
    back to the window after the marker in that case.
    """
    for marker in ("export const metadata", "pageMetadata("):
        at = text.find(marker)
        if at == -1:
            continue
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
    return ""


def layout_values(path):
    """(has_title, has_desc, title_value, desc_value) for a layout file.

    Values are literal strings only. A title stored as an object with a
    literal `default`, or as a module-level `const title = '...'` declared
    before the metadata object, counts as a value. A const declared after
    the metadata cannot feed it (TDZ at runtime), so an unrelated const
    title elsewhere in the file does not count. An identifier such as
    SITE_DESCRIPTION has no literal value here, so it is reported as not
    comparable, not as a duplicate.
    """
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return False, False, "", ""
    span = metadata_span(text)
    if not span:
        return False, False, "", ""
    has_title = bool(TITLE_KEY_RE.search(span))
    has_desc = bool(DESC_KEY_RE.search(span))
    title = quoted_value(span, "title")
    if not title:
        default = re.search(r"""default\s*:\s*(['"])(.*?)\1""", span)
        if default:
            title = default.group(2)
    if not title:
        at = text.find("export const metadata")
        if at == -1:
            at = text.find("pageMetadata(")
        head = text[:at] if at != -1 else ""
        const = re.search(r"""const\s+title\s*=\s*(['"])(.*?)\1""", head)
        if const:
            title = const.group(2)
    desc = quoted_value(span, "description")
    return has_title, has_desc, title.strip(), desc.strip()


def const_value_before(text, key):
    """Value of `const <key> = '...'` declared before the metadata.

    A page that writes `const title = 'Home'` above
    `export const metadata = { title }` has the literal title 'Home',
    not the layout's title. Same rule as layout_values: a const
    declared after the metadata cannot feed it (TDZ at runtime), so
    only the head is searched. Returns "" when there is no such const.
    """
    at = text.find("export const metadata")
    if at == -1:
        at = text.find("pageMetadata(")
    head = text[:at] if at != -1 else ""
    m = re.search(r"""const\s+""" + re.escape(key) +
                  r"""\s*=\s*(['"])(.*?)\1""", head)
    return m.group(2).strip() if m else ""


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
                elif name.endswith(".html") and name != "404.html":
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
        if "generateMetadata" in strip_comments(text):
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
        title = quoted_value(span, "title").strip() if span else ""
        desc = quoted_value(span, "description").strip() if span else ""
        if span and not title:
            default = re.search(r"""default\s*:\s*(['"])(.*?)\1""", span)
            title = default.group(2).strip() if default else \
                const_value_before(text, "title")
        if span and not desc:
            desc = const_value_before(text, "description")
        if title and desc:
            titles.setdefault(title, []).append(rel)
            descriptions.setdefault(desc, []).append(rel)
            continue
        if span and (TITLE_KEY_RE.search(span) and not title or
                     DESC_KEY_RE.search(span) and not desc):
            blank = []
            if TITLE_KEY_RE.search(span) and not title:
                blank.append("title")
            if DESC_KEY_RE.search(span) and not desc:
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
        title_seen = False
        desc_seen = False
        here = os.path.dirname(path)
        while True:
            for layout in LAYOUT_NAMES:
                candidate = os.path.join(here, layout)
                if not os.path.isfile(candidate):
                    continue
                has_title, has_desc, value_title, value_desc = \
                    layout_values(candidate)
                if has_title and not title_seen:
                    title_seen = True
                    inherited_title = value_title
                if has_desc and not desc_seen:
                    desc_seen = True
                    inherited_desc = value_desc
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
        if title:
            titles.setdefault(title, []).append(rel)
        elif title_seen:
            skipped.append(f"{rel} (inherited title not a literal)")
        else:
            missing.append("title")
        if desc:
            descriptions.setdefault(desc, []).append(rel)
        elif desc_seen:
            skipped.append(f"{rel} (inherited description not a literal)")
        else:
            missing.append("description")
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
                skipped.append(f"{rel} (JSON-LD block {n} has no literal "
                               "content, likely built by a JS expression)")
                continue
            if ("JSON.stringify" in body or "__html" in body or
                    "${" in body or body.startswith("`")):
                skipped.append(f"{rel} (JSON-LD block {n} is a JS "
                               "expression, not literal JSON)")
                continue
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError as e:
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


def _file_has_noindex(path):
    """True when the file declares noindex in metadata or a robots meta.

    Next.js: robots: { index: false } or robots: "noindex" inside the
    metadata object literal. Plain HTML, or a JSX meta tag: <meta
    name="robots" content="...noindex..."> in either attribute order.
    Comments are stripped first, so a commented-out tag does not count."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return False
    text = HTML_COMMENT_RE.sub("", text)
    text = JS_BLOCK_COMMENT_RE.sub("", text)
    for rx in (HTML_NOINDEX_RE, HTML_NOINDEX_RE2):
        m = rx.search(text)
        if m and "noindex" in m.group(2).lower():
            return True
    span = metadata_span(text)
    if not span:
        return False
    return bool(ROBOTS_INDEX_FALSE_RE.search(span) or
                ROBOTS_NOINDEX_RE.search(span))


def check_noindex(project_dir, web_root, pages_dir, routes):
    """(ok, detail, skipped) for rule C2 on declared routes only.

    Each route in programmatic_routes must carry a noindex signal in
    its own page/layout files or in a layout further up the chain, the
    same nesting Next.js itself applies. A route whose page builds its
    metadata with generateMetadata cannot be verified statically and is
    listed as skipped. Routes are never inferred: an undeclared dynamic
    route is not failed, because a curated listing may be indexed on
    purpose (GenCV job pages, the C2 exception)."""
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
        for path in files:
            try:
                with open(path, "r", encoding="utf-8",
                          errors="ignore") as f:
                    text = f.read()
            except OSError:
                continue
            if "generateMetadata" in strip_comments(text):
                dynamic = True
            if _file_has_noindex(path):
                break
        else:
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
        req = urllib.request.Request(url, headers={"User-Agent": "pakem-check/2.1.0"})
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
