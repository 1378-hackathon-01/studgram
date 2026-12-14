-- Apply once to an existing StudGram database before deploying the assignments API.
BEGIN;
CREATE TABLE IF NOT EXISTS "Assignments" (
    "Id" uuid PRIMARY KEY,
    "GroupSubjectId" uuid NOT NULL REFERENCES "GroupSubjects" ("Id") ON DELETE CASCADE,
    "Description" text NOT NULL,
    "Deadline" timestamptz NOT NULL,
    "Attachments" text[] NOT NULL
);
CREATE INDEX IF NOT EXISTS "IX_Assignments_GroupSubjectId_Deadline"
    ON "Assignments" ("GroupSubjectId", "Deadline");
COMMIT;
