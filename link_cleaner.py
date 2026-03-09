#!/usr/bin/env python3
"""
Link Cleaner — Menu bar app for macOS
Monitors clipboard and removes tracking parameters from URLs automatically.
"""

import subprocess
import threading
import time
import re
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

import rumps

# --- Tracking parameters to remove ---
# This covers the vast majority of trackers in the wild

TRACKING_PARAMS = {
    # Google / Ads
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "utm_source_platform", "utm_creative_format", "utm_marketing_tactic",
    "gclid", "gclsrc", "dclid", "gbraid", "wbraid",
    # Facebook / Meta
    "fbclid", "fb_action_ids", "fb_action_types", "fb_ref", "fb_source",
    "fb_comment_id", "hrc", "refsrc",
    # Instagram
    "igshid", "igsh",
    # Twitter / X
    "twclid", "t", "s",
    # TikTok
    "tt_medium", "tt_content", "_r", "tt_from",
    # Microsoft / Bing
    "msclkid",
    # Mailchimp
    "mc_cid", "mc_eid",
    # HubSpot
    "hsa_cam", "hsa_grp", "hsa_mt", "hsa_src", "hsa_ad", "hsa_acc",
    "hsa_net", "hsa_ver", "hsa_la", "hsa_ol", "hsa_kw", "hsa_tgt",
    "_hsenc", "_hsmi", "__hssc", "__hstc", "__hsfp",
    # Adobe / Marketo
    "mkt_tok", "mc", "trk", "trkCampaign", "trkInfo",
    "s_cid", "cid", "ef_id",
    # Tracking / analytics generici
    "ref", "referrer", "ref_src", "ref_url",
    "source", "clickid", "click_id",
    "campaign_id", "ad_id", "adset_id",
    "si",  # Spotify
    "vero_id",
    "oly_anon_id", "oly_enc_id",
    "_openstat",
    "wickedid",
    "yclid",  # Yandex
    "rb_clickid",
    "soc_src", "soc_trk",
    "algo", "from_algo",
    "at_medium", "at_campaign",  # AddThis
    "CNDID", "mbid", "social_smid",
    # Amazon
    "tag", "linkCode", "linkId", "camp", "creative",
    # Generic noise
    "_ga", "_gl", "_ke",
    "ns_mchannel", "ns_source", "ns_campaign", "ns_linkname", "ns_fee",
}

# Regex patterns for params that match prefixes
TRACKING_PREFIXES = [
    "utm_",
    "fb_",
    "hsa_",
    "ns_",
    "at_",
    "soc_",
    "tt_",
    "__hs",
]


def is_tracking_param(key):
    """Check if a query parameter is a tracker."""
    key_lower = key.lower()
    if key_lower in TRACKING_PARAMS:
        return True
    for prefix in TRACKING_PREFIXES:
        if key_lower.startswith(prefix):
            return True
    return False


def clean_url(url):
    """Remove tracking parameters from a URL. Returns (cleaned_url, n_removed)."""
    try:
        parsed = urlparse(url)

        # Skip if no query string
        if not parsed.query:
            return url, 0

        params = parse_qs(parsed.query, keep_blank_values=True)
        clean_params = {}
        removed = 0

        for key, values in params.items():
            if is_tracking_param(key):
                removed += 1
            else:
                clean_params[key] = values

        if removed == 0:
            return url, 0

        # Rebuild query string (flatten single-value lists)
        flat_params = {}
        for key, values in clean_params.items():
            flat_params[key] = values[0] if len(values) == 1 else values

        new_query = urlencode(flat_params, doseq=True)
        cleaned = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            parsed.fragment,
        ))

        # Clean trailing ? if query is now empty
        if cleaned.endswith("?"):
            cleaned = cleaned[:-1]

        return cleaned, removed

    except Exception:
        return url, 0


def get_clipboard():
    """Read current clipboard content."""
    try:
        result = subprocess.run(
            ["pbpaste"], capture_output=True, text=True, timeout=2
        )
        return result.stdout.strip()
    except Exception:
        return ""


def set_clipboard(text):
    """Write text to clipboard."""
    try:
        subprocess.run(
            ["pbcopy"], input=text, text=True, timeout=2
        )
    except Exception:
        pass


# Simple URL pattern — matches most common URLs in clipboard
URL_PATTERN = re.compile(
    r"^https?://[^\s<>\"']+$", re.IGNORECASE
)


class LinkCleanerApp(rumps.App):
    def __init__(self):
        super().__init__(
            "🧹",
            title="🧹",
            quit_button=None,
        )
        self.is_active = True
        self.cleaned_count = 0
        self.last_clipboard = ""
        self.last_cleaned_url = ""

        # Menu items
        self.toggle_item = rumps.MenuItem("✅ Attivo", callback=self.toggle)
        self.count_item = rumps.MenuItem("Link puliti: 0")
        self.count_item.set_callback(None)
        self.last_item = rumps.MenuItem("Ultimo: nessuno")
        self.last_item.set_callback(None)
        self.quit_item = rumps.MenuItem("Esci", callback=self.quit_app)

        self.menu = [
            self.toggle_item,
            None,  # separator
            self.count_item,
            self.last_item,
            None,  # separator
            self.quit_item,
        ]

        # Start clipboard monitor in background thread
        self.monitor_thread = threading.Thread(target=self.monitor_clipboard, daemon=True)
        self.monitor_thread.start()

    def toggle(self, sender):
        self.is_active = not self.is_active
        if self.is_active:
            sender.title = "✅ Attivo"
            self.title = "🧹"
        else:
            sender.title = "⏸ In pausa"
            self.title = "🧹💤"

    def quit_app(self, _):
        rumps.quit_application()

    def animate_clean(self):
        """Sparkle animation in the menu bar when a link is cleaned."""
        frames = ["✨", "🧹✨", "🧹 ✨", "🧹  ✨", "🧹 ✨", "🧹✨", "✨", "🧹"]
        def run_animation():
            for frame in frames:
                self.title = frame
                time.sleep(0.12)
            # Restore normal state
            if self.is_active:
                self.title = "🧹"
            else:
                self.title = "🧹💤"
        threading.Thread(target=run_animation, daemon=True).start()

    def monitor_clipboard(self):
        """Background thread that checks clipboard every 0.5s."""
        while True:
            try:
                if self.is_active:
                    current = get_clipboard()

                    # Only process if clipboard changed and looks like a URL
                    if current and current != self.last_clipboard:
                        self.last_clipboard = current

                        if URL_PATTERN.match(current):
                            cleaned, n_removed = clean_url(current)

                            if n_removed > 0:
                                set_clipboard(cleaned)
                                self.last_clipboard = cleaned
                                self.cleaned_count += 1
                                self.last_cleaned_url = cleaned

                                # Update menu
                                self.count_item.title = f"Link puliti: {self.cleaned_count}"

                                # Truncate URL for display
                                display_url = cleaned
                                if len(display_url) > 50:
                                    display_url = display_url[:50] + "…"
                                self.last_item.title = f"Ultimo: {display_url}"

                                # Notification
                                rumps.notification(
                                    title="🧹 Link pulito!",
                                    subtitle=f"{n_removed} tracker rimossi",
                                    message=cleaned,
                                )

                                # Sparkle animation
                                self.animate_clean()

            except Exception:
                pass

            time.sleep(0.5)


if __name__ == "__main__":
    LinkCleanerApp().run()
