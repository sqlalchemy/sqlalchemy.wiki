-- SQLAlchemy 0.9.1
SELECT "Record".record_id AS "Record_record_id",
    "Record".party_id AS "Record_party_id",
    anon_1."User_1_party_id" AS "User_1_party_id",
    anon_1."Party_1_party_id" AS "Party_1_party_id",
    "UserProfile_1".party_id AS "UserProfile_1_party_id",
    anon_2."User_2_party_id" AS "User_2_party_id",
    anon_2."Party_2_party_id" AS "Party_2_party_id",
    "UserProfile_2".party_id AS "UserProfile_2_party_id",
    "RecordUser2_1".record_id AS "RecordUser2_1_record_id",
    "RecordUser2_1".party_id AS "RecordUser2_1_party_id"
FROM "Record"
LEFT OUTER JOIN (
    SELECT "Party_1".party_id AS "Party_1_party_id",
        "User_1".party_id AS "User_1_party_id"
    FROM "Party" AS "Party_1"
    JOIN "User" AS "User_1" ON "Party_1".party_id = "User_1".party_id
) AS anon_1 ON anon_1."User_1_party_id" = "Record".party_id
LEFT OUTER JOIN "UserProfile" AS "UserProfile_1" ON anon_1."User_1_party_id" = "UserProfile_1".party_id
LEFT OUTER JOIN "RecordUser2" AS "RecordUser2_1" ON "Record".record_id = "RecordUser2_1".record_id
LEFT OUTER JOIN (
    SELECT "Party_2".party_id AS "Party_2_party_id",
        "User_2".party_id AS "User_2_party_id"
    FROM "Party" AS "Party_2"
    JOIN "User" AS "User_2" ON "Party_2".party_id = "User_2".party_id
) AS anon_2 ON anon_2."User_2_party_id" = "RecordUser2_1".party_id
LEFT OUTER JOIN "UserProfile" AS "UserProfile_2" ON anon_1."User_1_party_id" = "UserProfile_2".party_id
