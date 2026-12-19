from app import app
from translations import sync_source_texts
from translation_sources import (
    get_home_translation_sources,
    get_navigation_translation_sources,
)


def main():
    with app.app_context():
        sources = {
            **get_home_translation_sources(),
            **get_navigation_translation_sources(),
        }

        print(f"Total source keys: {len(sources)}")

        result = sync_source_texts(sources)

        print("Synchronization results:")
        for key, value in result.items():
            print(f"{key.capitalize()}: {value}")


if __name__ == "__main__":
    main()
