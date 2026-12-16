import hashlib

from flask import g

from extensions import db
from models import Translation

SUPPORTED_LANGUAGES = {
    "en": "English",
    "fr": "Français",
    "hi": "हिन्दी",
    "id": "Bahasa Indonesia",
    "ja": "日本語",
    "ko": "한국어",
    "my": "မြန်မာ",
    "pt": "Português",
    "es": "Español",
    "th": "ไทย",
    "zh-CN": "简体中文",
}


def get_valid_language(language):
    """Return a supported language code or English as fallback."""
    if language in SUPPORTED_LANGUAGES:
        return language
    return "en"


def get_approved_translations(language):
    """Load approved translations once per request and language."""

    cache_key = f"_approved_translations_{language}"

    if not hasattr(g, cache_key):
        translations = Translation.query.filter_by(
            language=language,
            status="approved"
        ).all()

        setattr(
            g,
            cache_key,
            {
                item.content_key: item.translated_text
                for item in translations
                if item.translated_text
            }
        )

    return getattr(g, cache_key)


def translate_text(content_key, source_text, language="en"):
    """Return an approved translation or the original English text."""

    language = get_valid_language(language)

    if language == "en":
        return source_text

    translations = get_approved_translations(language)

    return translations.get(content_key, source_text)


def sync_source_texts(source_texts):
    """
    Synchronize English source strings with translation records.

    source_texts format:
    {
        "content.key": "English source text",
    }

    This function must be called deliberately, not during page rendering.
    """

    if not source_texts:
        return {"created": 0, "updated": 0, "unchanged": 0}

    languages = [
        language for language in SUPPORTED_LANGUAGES
        if language != "en"
    ]

    existing_records = Translation.query.filter(
        Translation.content_key.in_(source_texts.keys()),
        Translation.language.in_(languages)
    ).all()

    existing = {
        (record.content_key, record.language): record
        for record in existing_records
    }

    created = 0
    updated = 0
    unchanged = 0

    for content_key, source_text in source_texts.items():
        source_hash = hashlib.sha256(
            source_text.encode("utf-8")
        ).hexdigest()

        for language in languages:
            record = existing.get((content_key, language))

            if record is None:
                record = Translation(
                    content_key=content_key,
                    language=language,
                    source_text=source_text,
                    source_hash=source_hash,
                    status="draft"
                )
                db.session.add(record)
                created += 1

            elif record.source_hash != source_hash:
                record.source_text = source_text
                record.source_hash = source_hash

                record.status = (
                    "needs_update"
                    if record.translated_text
                    else "draft"
                )

                updated += 1

            else:
                unchanged += 1

    db.session.commit()

    return {
        "created": created,
        "updated": updated,
        "unchanged": unchanged
    }
