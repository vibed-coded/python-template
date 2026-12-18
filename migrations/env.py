"""Run migrations explicitly, using the same DATABASE_URL as the app."""

from os import environ

from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from app.domains.notes.repository import notes

url = environ["DATABASE_URL"]

if context.is_offline_mode():
    context.configure(url=url, target_metadata=notes.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(url, poolclass=NullPool, hide_parameters=True)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=notes.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
