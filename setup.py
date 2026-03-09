from setuptools import setup

APP = ["link_cleaner.py"]

OPTIONS = {
    "argv_emulation": False,
    "plist": {
        "CFBundleName": "Link Cleaner",
        "CFBundleDisplayName": "Link Cleaner",
        "CFBundleIdentifier": "com.linkcleaner.app",
        "CFBundleVersion": "1.0.0",
        "CFBundleShortVersionString": "1.0.0",
        "LSUIElement": True,  # <-- Questo nasconde l'icona dal Dock
        "NSHumanReadableCopyright": "Link Cleaner",
    },
    "packages": ["rumps"],
}

setup(
    app=APP,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
