"""Site-wide settings. The contact email is NOT stored in this repository's code: set it when you build.

    SITE_EMAIL="you@example.com" python3 build.py

Without SITE_EMAIL the site builds with no email button, and the CV has no email line.
"""
import os

SITE = dict(
    url="https://jasonong0109.github.io",
    name="Ong Jia Xi (Jason)", short="Jason Ong",
    email=os.environ.get("SITE_EMAIL", "").strip(),
    github="https://github.com/JasonOng0109",
    linkedin="https://www.linkedin.com/",          # placeholder: replace with the profile URL
    cv="files/Ong-Jia-Xi-CV.pdf",
)
