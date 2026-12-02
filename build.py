#!/usr/bin/env python3
"""Generates static Privacy Policy / Terms of Use pages for each app in apps.json.
Output: dist/<slug>/privacy/index.html, dist/<slug>/terms/index.html, dist/index.html

An app whose text differs from the generic template keeps its own documents in
content/<slug>/privacy.json and content/<slug>/terms.json:
  {"title": "...", "intro": "...", "sections": [{"heading": "...", "paragraphs": ["..."]}]}
Paragraphs are plain text; {contact}, {governing_law} and {apple_eula} are filled in here.
An app without such a file uses the generic template below.
"""
import html, json, pathlib, shutil

root = pathlib.Path(__file__).parent
cfg = json.loads((root / "apps.json").read_text())
dist = root / "dist"
shutil.rmtree(dist, ignore_errors=True)

APPLE_EULA = "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"

STYLE = """
:root{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--ln:#e5e5ea}
@media(prefers-color-scheme:dark){:root{--bg:#111;--fg:#f2f2f7;--mut:#98989f;--ln:#2c2c2e}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 -apple-system,system-ui,Segoe UI,sans-serif}
main{max-width:720px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:28px;margin:0 0 4px}h2{font-size:19px;margin:32px 0 8px}
.meta{color:var(--mut);font-size:14px;margin-bottom:24px}
a{color:inherit}nav{border-bottom:1px solid var(--ln);padding-bottom:12px;margin-bottom:24px;font-size:14px}
"""

def page(title, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{STYLE}</style></head>
<body><main>{body}</main></body></html>"""

def updated(app):
    return app.get("last_updated", cfg["last_updated"])

def link(url, text=None):
    return f'<a href="{html.escape(url)}">{html.escape(text or url)}</a>'

def custom(app, doc, other_href, other_label):
    """Renders content/<slug>/<doc>.json, or returns None if the app has no such file."""
    path = root / "content" / app["slug"] / f"{doc}.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    e = cfg["contact_email"]
    fills = {
        "{contact}": link(f"mailto:{e}", e),
        "{governing_law}": html.escape(cfg["governing_law"]),
        "{apple_eula}": link(APPLE_EULA),
    }

    def text(raw):
        out = html.escape(raw, quote=False)
        for key, value in fills.items():
            out = out.replace(key, value)
        return out

    body = "".join(
        f"<h2>{html.escape(s['heading'])}</h2>" + "".join(f"<p>{text(p)}</p>" for p in s["paragraphs"])
        for s in data["sections"]
    )
    return f"""<nav><a href="{other_href}">{other_label}</a></nav>
<h1>{html.escape(data['title'])}</h1><div class="meta">{html.escape(app['name'])} · Last updated {updated(app)}</div>
<p>{text(data['intro'])}</p>
{body}"""

def privacy(app):
    own = custom(app, "privacy", "../terms/", "Terms of Use")
    if own is not None:
        return own
    n, c, e = map(html.escape, (app["name"], cfg["company"], cfg["contact_email"]))
    tp = "".join(f"<li>{html.escape(t)}</li>" for t in app.get("third_parties", []))
    return f"""<nav><a href="../terms/">Terms of Use</a></nav>
<h1>Privacy Policy</h1><div class="meta">{n} · Last updated {updated(app)}</div>
<p>This Privacy Policy explains how {c} ("we", "us") handles information in connection with the {n} mobile app ("the App").</p>
<h2>Information we collect</h2>
<p>We do not require you to create an account and we do not knowingly collect your name, email address, or precise location. The App may process the following:</p>
<ul><li>Content you create inside the App, which is stored on your device unless the App states otherwise.</li>
<li>Anonymous usage and diagnostic information (for example crash reports and feature usage) used to improve the App.</li>
<li>Purchase status, so we can unlock paid features. Payment details are handled by Apple and never reach us.</li></ul>
<h2>Third-party services</h2>
<p>The App relies on the following services, which have their own privacy policies:</p><ul>{tp}</ul>
<h2>How we use information</h2>
<p>To operate and improve the App, provide purchased features, fix bugs, and prevent abuse. We do not sell your personal information and do not use it for cross-app tracking.</p>
<h2>Data retention and deletion</h2>
<p>Data stored on your device is removed when you delete the App. To request deletion of any data associated with you on our side, contact us at the address below.</p>
<h2>Children</h2>
<p>The App is not directed to children under 13 and we do not knowingly collect their personal information.</p>
<h2>Your rights</h2>
<p>Depending on where you live (including under GDPR and Turkish KVKK), you may have the right to access, correct, delete, or restrict use of your data. Contact us to exercise these rights.</p>
<h2>Changes</h2>
<p>We may update this policy; the date above shows the latest revision. Continued use of the App means you accept the updated policy.</p>
<h2>Contact</h2><p><a href="mailto:{e}">{e}</a></p>"""

def terms(app):
    own = custom(app, "terms", "../privacy/", "Privacy Policy")
    if own is not None:
        return own
    n, c, e = map(html.escape, (app["name"], cfg["company"], cfg["contact_email"]))
    law = html.escape(cfg["governing_law"])
    sub = ""
    if app.get("uses_subscriptions"):
        sub = """<h2>Subscriptions and purchases</h2>
<p>Some features require a paid subscription or in-app purchase. Payment is charged to your Apple ID account at confirmation of purchase. Subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period. Your account is charged for renewal within 24 hours before the period ends. You can manage or cancel subscriptions in your Apple ID account settings after purchase. Any unused portion of a free trial is forfeited when you purchase a subscription. Refunds are handled by Apple according to its policies.</p>"""
    return f"""<nav><a href="../privacy/">Privacy Policy</a></nav>
<h1>Terms of Use</h1><div class="meta">{n} · Last updated {updated(app)}</div>
<p>By downloading or using {n} ("the App"), provided by {c}, you agree to these Terms. If you do not agree, do not use the App.</p>
<h2>License</h2>
<p>We grant you a limited, non-exclusive, non-transferable, revocable license to use the App for personal, non-commercial purposes on devices you own or control, subject to the Apple Media Services Terms.</p>
<h2>Restrictions</h2>
<p>You may not copy, modify, reverse engineer, resell, or misuse the App, or use it for unlawful purposes.</p>
{sub}
<h2>Disclaimer</h2>
<p>The App is provided "as is" without warranties of any kind. We do not guarantee that it will be uninterrupted or error-free.</p>
<h2>Limitation of liability</h2>
<p>To the maximum extent permitted by law, {c} is not liable for indirect, incidental, or consequential damages arising from your use of the App.</p>
<h2>Termination</h2>
<p>We may suspend or end your access if you violate these Terms. You may stop using the App at any time by deleting it.</p>
<h2>Governing law</h2>
<p>These Terms are governed by the laws of the {law}, without prejudice to mandatory consumer protection rules in your country of residence.</p>
<h2>Contact</h2><p><a href="mailto:{e}">{e}</a></p>"""

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)

links = ""
for app in cfg["apps"]:
    s = app["slug"]
    write(dist / s / "privacy" / "index.html", page(f"{app['name']} – Privacy Policy", privacy(app)))
    write(dist / s / "terms" / "index.html", page(f"{app['name']} – Terms of Use", terms(app)))
    links += f'<li>{html.escape(app["name"])}: <a href="/{s}/privacy/">Privacy</a> · <a href="/{s}/terms/">Terms</a></li>'
write(dist / "index.html", page(cfg["company"], f"<h1>{html.escape(cfg['company'])}</h1><ul>{links}</ul>"))
print("built", len(cfg["apps"]), "app(s)")
