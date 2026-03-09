# 🧹 Link Cleaner

A lightweight macOS menu bar app that automatically removes tracking parameters from URLs you copy.

Copy a link → tracking gone → clean link in your clipboard. That's it.

## Why

Every link you share carries invisible baggage: `utm_source`, `fbclid`, `gclid`, `mc_eid`... These parameters track you across the web and clutter your URLs. Link Cleaner strips them silently, every time you copy a link.

## What it removes

| Source | Parameters |
|---|---|
| Google / Ads | `utm_*`, `gclid`, `gclsrc`, `dclid`, `gbraid`, `wbraid` |
| Meta / Facebook | `fbclid`, `fb_*`, `hrc`, `igshid` |
| Twitter / X | `twclid` |
| TikTok | `tt_*` |
| Microsoft | `msclkid` |
| Mailchimp | `mc_cid`, `mc_eid` |
| HubSpot | `hsa_*`, `_hsenc`, `_hsmi` |
| Adobe / Marketo | `mkt_tok`, `s_cid`, `ef_id` |
| Spotify | `si` |
| Amazon | `tag`, `linkCode`, `linkId` |
| Generic | `ref`, `source`, `clickid`, `_ga`, `_gl`, and many more |

## How it works

Link Cleaner monitors your clipboard. When it detects a URL with tracking parameters, it removes them and puts the clean URL back. You get a macOS notification and a ✨ sparkle animation in the menu bar.

- **🧹** → active
- **🧹💤** → paused
- Click the icon to see stats and toggle on/off

No Dock icon. No window. Just the broom.

## Install

### Requirements

- macOS
- Python 3.8+

### Setup

```bash
git clone https://github.com/YOUR_USERNAME/link-cleaner.git
cd link-cleaner
chmod +x setup.sh
./setup.sh
```

The setup script will:

1. Install dependencies (`rumps`, `py2app`)
2. Build a native macOS `.app` bundle
3. Copy it to your Applications folder
4. Optionally set it to launch at login

### Manual run (without building the .app)

```bash
pip3 install rumps
python3 link_cleaner.py
```

Note: running directly with `python3` will show a Python icon in the Dock. Use the `.app` bundle to avoid this.

## Privacy

Link Cleaner runs entirely on your machine.

- **No network access** — it never connects to the internet
- **No logging** — nothing is written to disk
- **No data collection** — clipboard content is only read to check for URLs, never stored
- **Open source** — the full code is right here, read it

The app monitors the clipboard in a loop. If this concerns you, you can review exactly what it reads and does in `link_cleaner.py` — it's a single file, ~270 lines.

## Uninstall

```bash
# Remove the app
rm -rf /Applications/Link\ Cleaner.app

# Remove from login items (if configured)
# Go to System Settings → General → Login Items → remove Link Cleaner
```

## License

MIT

## Credits

Built with [rumps](https://github.com/jaredks/rumps) and a conversation with [Claude](https://claude.ai).
