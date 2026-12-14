BEGIN;
CREATE TABLE IF NOT EXISTS "AssignmentCompletions" (
    "StudentId" uuid NOT NULL REFERENCES "Students" ("Id") ON DELETE CASCADE,
    "AssignmentId" uuid NOT NULL REFERENCES "Assignments" ("Id") ON DELETE CASCADE,
    PRIMARY KEY ("StudentId", "AssignmentId")
);
CREATE INDEX IF NOT EXISTS "IX_AssignmentCompletions_AssignmentId" ON "AssignmentCompletions" ("AssignmentId");
COMMIT;
