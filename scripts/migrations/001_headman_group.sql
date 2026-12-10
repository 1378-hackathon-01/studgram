-- US-27: староста — пользователь вуза, привязанный к группе.
-- Схема создаётся EnsureCreated, миграций нет: на уже созданной БД применить вручную
--   docker exec -i postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < scripts/migrations/001_headman_group.sql
-- На новой БД не нужен (колонка создаётся сама). Скрипт идемпотентен.

ALTER TABLE "InstitutionUsers" ADD COLUMN IF NOT EXISTS "GroupId" uuid NULL;

CREATE INDEX IF NOT EXISTS "IX_InstitutionUsers_GroupId" ON "InstitutionUsers" ("GroupId");

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'FK_InstitutionUsers_Groups_GroupId') THEN
        ALTER TABLE "InstitutionUsers"
            ADD CONSTRAINT "FK_InstitutionUsers_Groups_GroupId"
            FOREIGN KEY ("GroupId") REFERENCES "Groups" ("Id") ON DELETE CASCADE;
    END IF;
END $$;
