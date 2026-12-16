BEGIN;
CREATE TABLE IF NOT EXISTS "AssignmentReminders" (
    "AssignmentId" uuid NOT NULL REFERENCES "Assignments" ("Id") ON DELETE CASCADE,
    "StudentId" uuid NOT NULL REFERENCES "Students" ("Id") ON DELETE CASCADE,
    "Webhook" text NOT NULL,
    "RetryAfter" timestamptz NOT NULL,
    "Delivered" boolean NOT NULL,
    PRIMARY KEY ("AssignmentId", "StudentId", "Webhook")
);
CREATE INDEX IF NOT EXISTS "IX_AssignmentReminders_StudentId" ON "AssignmentReminders" ("StudentId");
CREATE INDEX IF NOT EXISTS "IX_Assignments_Deadline" ON "Assignments" ("Deadline");
COMMIT;
