import os
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import event
from sqlalchemy.schema import DDL
from app.routers import commands, search, favorites
from app.database import engine, Base
from app import models

from scripts.seed import main as seed_main

_trigger_function = DDL("""
CREATE OR REPLACE FUNCTION commands_search_vector_update() RETURNS trigger AS $$
begin
  new.search_vector :=
    setweight(to_tsvector('english', coalesce(new.command, '')), 'A') ||
    setweight(to_tsvector('english', coalesce(new.short_description, '')), 'B') ||
    setweight(to_tsvector('english', coalesce(new.explanation, '')), 'C') ||
    setweight(to_tsvector('english', coalesce(new.tags, '')), 'D');
  return new;
end
$$ LANGUAGE plpgsql;
""")

_trigger = DDL("""
DROP TRIGGER IF EXISTS trg_commands_search_vector ON commands;
CREATE TRIGGER trg_commands_search_vector
BEFORE INSERT OR UPDATE ON commands
FOR EACH ROW EXECUTE FUNCTION commands_search_vector_update();
""")

event.listen(models.Command.__table__, "after_create", _trigger_function)
event.listen(models.Command.__table__, "after_create", _trigger)

Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="DevOps Command Hub",
    description="Searchable reference for Linux, Docker, Git, AWS CLI, and PostgreSQL commands.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(commands.router)
app.include_router(search.router)
app.include_router(favorites.router)


@app.post("/admin/seed")
def run_seed(x_admin_key: str = Header(..., alias="X-Admin-Key")):
    expected_key = os.getenv("ADMIN_SEED_KEY")
    if not expected_key or x_admin_key != expected_key:
        raise HTTPException(status_code=403, detail="Forbidden")
    seed_main()
    return {"status": "seeded"}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
