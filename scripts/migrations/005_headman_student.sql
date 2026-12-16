BEGIN;
ALTER TABLE "InstitutionUsers" ADD COLUMN IF NOT EXISTS "StudentId" uuid;
CREATE UNIQUE INDEX IF NOT EXISTS ux_headman_student ON "InstitutionUsers" ("StudentId");
CREATE UNIQUE INDEX IF NOT EXISTS "AK_StudentsApproved_StudentId_GroupId"
    ON "StudentsApproved" ("StudentId", "GroupId");
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_constraint WHERE conname = 'fk_headman_approval'
                   AND conrelid = '"InstitutionUsers"'::regclass) THEN
        ALTER TABLE "InstitutionUsers" ADD CONSTRAINT fk_headman_approval
            FOREIGN KEY ("StudentId", "GroupId") REFERENCES "StudentsApproved" ("StudentId", "GroupId")
            ON DELETE CASCADE;
    END IF;
END $$;
COMMIT;
