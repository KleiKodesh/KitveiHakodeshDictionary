CREATE TABLE link_kind (
        id   INTEGER PRIMARY KEY,
        name TEXT    NOT NULL UNIQUE
    , explanation TEXT);

CREATE TABLE "source_kind" (
        id   INTEGER PRIMARY KEY,
        name TEXT    NOT NULL UNIQUE
    );

CREATE TABLE word (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        headword TEXT    NOT NULL UNIQUE
    );

CREATE TABLE "sense" (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        word_id   INTEGER NOT NULL REFERENCES word(id),
        nikud     TEXT,
        text      TEXT    NOT NULL,
        source_id INTEGER REFERENCES source_kind(id),
        -- Display order among the word's senses (1 = first); NULL = unranked, after the
        -- ranked ones in id order. Filled from source/sense_rank.tsv.
        rank      INTEGER
    );

CREATE TABLE "link" (
        word_id   INTEGER NOT NULL REFERENCES word(id),
        target_id INTEGER NOT NULL REFERENCES word(id),
        kind_id   INTEGER NOT NULL REFERENCES link_kind(id),
        PRIMARY KEY (word_id, target_id, kind_id)
    );

CREATE INDEX index_word_headword  ON word(headword);

CREATE INDEX index_sense_word     ON sense(word_id);

CREATE INDEX index_link_word      ON link(word_id);

CREATE INDEX index_link_target    ON link(target_id);

