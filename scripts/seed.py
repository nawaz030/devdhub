import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.database import SessionLocal , engine, Base
from app import models

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def get_or_create_service(db, slug, name, description, icon):
    """Idempotent: returns the existing Service if slug already exists, else creates it."""
    service = db.query(models.Service).filter(models.Service.slug == slug).first()
    if service:
        # Update metadata in case description/icon changed in the JSON since last run.
        service.name = name
        service.description = description
        service.icon = icon
        return service
    service = models.Service(slug=slug, name=name, description=description, icon=icon)
    db.add(service)
    db.flush()  # assigns service.id without committing, so we can use it immediately below
    return service


def get_or_create_category(db, service, category_name):
    """Idempotent: categories are unique per (service_id, slug)."""
    slug = category_name.lower().replace(" ", "-").replace("/", "-")
    category = (
        db.query(models.Category)
        .filter(models.Category.service_id == service.id, models.Category.slug == slug)
        .first()
    )
    if category:
        return category
    category = models.Category(service_id=service.id, slug=slug, name=category_name)
    db.add(category)
    db.flush()
    return category


def upsert_command(db, category, entry):
    """
    Duplicate handling: a command is considered a duplicate if the exact same
    `command` text already exists in the same category. If found, its fields
    are updated in place (so re-running seed.py after editing a JSON file
    updates existing rows). If not found, a new row is inserted.
    """
    existing = (
        db.query(models.Command)
        .filter(
            models.Command.category_id == category.id,
            models.Command.command == entry["command"],
        )
        .first()
    )
    if existing:
        existing.short_description = entry["short_description"]
        existing.explanation = entry["explanation"]
        existing.example = entry["example"]
        existing.tags = entry.get("tags", "")
        return "updated"
    new_command = models.Command(
        category_id=category.id,
        command=entry["command"],
        short_description=entry["short_description"],
        explanation=entry["explanation"],
        example=entry["example"],
        tags=entry.get("tags", ""),
    )
    db.add(new_command)
    return "inserted"


def load_file(db, path: Path):
    with open(path) as f:
        data = json.load(f)

    service = get_or_create_service(
        db, data["slug"], data["name"], data.get("description", ""), data.get("icon", "")
    )

    counts = {"inserted": 0, "updated": 0}
    for entry in data["commands"]:
        category = get_or_create_category(db, service, entry["category"])
        result = upsert_command(db, category, entry)
        counts[result] += 1

    return data["slug"], counts


def main():
    # Make sure tables exist even if this script is run before the API has started once.
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        json_files = sorted(DATA_DIR.glob("*.json"))
        if not json_files:
            print(f"No JSON files found in {DATA_DIR}")
            return

        total_inserted = 0
        total_updated = 0
        for path in json_files:
            slug, counts = load_file(db, path)
            print(f"  {path.name:<20} -> {counts['inserted']:3d} inserted, {counts['updated']:3d} updated")
            total_inserted += counts["inserted"]
            total_updated += counts["updated"]

        db.commit()
        print(f"\nDone. {total_inserted} commands inserted, {total_updated} commands updated across {len(json_files)} files.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()