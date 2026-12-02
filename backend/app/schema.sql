PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS classes (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  board TEXT NOT NULL CHECK (board IN ('CBSE', 'GSEB')),
  standard INTEGER NOT NULL CHECK (standard BETWEEN 6 AND 10),
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (user_id, board, standard)
);

CREATE TABLE IF NOT EXISTS chapters (
  id INTEGER PRIMARY KEY,
  board TEXT NOT NULL CHECK (board IN ('CBSE', 'GSEB')),
  standard INTEGER NOT NULL CHECK (standard BETWEEN 6 AND 10),
  chapter_number INTEGER NOT NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  content_md TEXT NOT NULL,
  formulas_json TEXT NOT NULL DEFAULT '[]',
  topic TEXT NOT NULL DEFAULT 'general',
  pdf_path TEXT,
  UNIQUE (board, standard, chapter_number)
);

CREATE TABLE IF NOT EXISTS chapter_chunks (
  id INTEGER PRIMARY KEY,
  chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  chunk_index INTEGER NOT NULL,
  heading TEXT NOT NULL,
  text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bookmarks (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (user_id, class_id, chapter_id)
);

CREATE TABLE IF NOT EXISTS chapter_progress (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (user_id, class_id, chapter_id)
);

CREATE TABLE IF NOT EXISTS chat_messages (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL,
  rejected INTEGER NOT NULL DEFAULT 0 CHECK (rejected IN (0, 1)),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS question_templates (
  id INTEGER PRIMARY KEY,
  chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  qtype TEXT NOT NULL CHECK (qtype IN ('mcq', 'numeric')),
  prompt_template TEXT NOT NULL,
  params_json TEXT NOT NULL,
  answer_expr TEXT NOT NULL,
  options_template_json TEXT,
  solution_template TEXT NOT NULL,
  difficulty TEXT NOT NULL DEFAULT 'core'
);

CREATE TABLE IF NOT EXISTS tests (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  chapter_id INTEGER REFERENCES chapters(id) ON DELETE SET NULL,
  timed INTEGER NOT NULL DEFAULT 0 CHECK (timed IN (0, 1)),
  time_limit_sec INTEGER,
  started_at TEXT NOT NULL DEFAULT (datetime('now')),
  submitted_at TEXT,
  score REAL,
  total INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS test_items (
  id INTEGER PRIMARY KEY,
  test_id INTEGER NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
  template_id INTEGER REFERENCES question_templates(id) ON DELETE SET NULL,
  prompt TEXT NOT NULL,
  options_json TEXT,
  correct_answer TEXT NOT NULL,
  solution_text TEXT NOT NULL,
  student_answer TEXT,
  is_correct INTEGER
);

CREATE TABLE IF NOT EXISTS textbooks (
  id INTEGER PRIMARY KEY,
  board TEXT NOT NULL CHECK (board IN ('CBSE', 'GSEB')),
  standard INTEGER NOT NULL CHECK (standard BETWEEN 6 AND 10),
  stored_name TEXT NOT NULL,
  original_name TEXT NOT NULL,
  page_count INTEGER NOT NULL,
  uploaded_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
  uploaded_at TEXT NOT NULL,
  question_status TEXT NOT NULL DEFAULT 'empty',
  question_error TEXT,
  question_built_at TEXT,
  UNIQUE (board, standard)
);

CREATE TABLE IF NOT EXISTS textbook_chunks (
  id INTEGER PRIMARY KEY,
  textbook_id INTEGER NOT NULL REFERENCES textbooks(id) ON DELETE CASCADE,
  page_number INTEGER NOT NULL,
  chunk_index INTEGER NOT NULL,
  text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chapter_book_notes (
  chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  textbook_id INTEGER NOT NULL REFERENCES textbooks(id) ON DELETE CASCADE,
  content_md TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY (chapter_id, textbook_id)
);

CREATE TABLE IF NOT EXISTS textbook_questions (
  id INTEGER PRIMARY KEY,
  textbook_id INTEGER NOT NULL REFERENCES textbooks(id) ON DELETE CASCADE,
  chapter_id INTEGER REFERENCES chapters(id) ON DELETE SET NULL,
  chapter_number INTEGER,
  chapter_title TEXT NOT NULL,
  qtype TEXT NOT NULL CHECK (qtype IN ('mcq', 'numeric', 'short')),
  prompt TEXT NOT NULL,
  options_json TEXT,
  correct_answer TEXT NOT NULL,
  solution_text TEXT NOT NULL,
  source_page INTEGER,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_classes_user ON classes(user_id);
CREATE INDEX IF NOT EXISTS idx_chapters_scope ON chapters(board, standard);
CREATE INDEX IF NOT EXISTS idx_chunks_chapter ON chapter_chunks(chapter_id);
CREATE INDEX IF NOT EXISTS idx_textbook_chunks ON textbook_chunks(textbook_id);
CREATE INDEX IF NOT EXISTS idx_textbook_questions ON textbook_questions(textbook_id, chapter_id);
CREATE INDEX IF NOT EXISTS idx_bookmarks_scope ON bookmarks(user_id, class_id);
CREATE INDEX IF NOT EXISTS idx_progress_scope ON chapter_progress(user_id, class_id);
CREATE INDEX IF NOT EXISTS idx_chat_scope ON chat_messages(user_id, class_id, id);
CREATE INDEX IF NOT EXISTS idx_templates_chapter ON question_templates(chapter_id);
CREATE INDEX IF NOT EXISTS idx_tests_scope ON tests(user_id, class_id);
CREATE INDEX IF NOT EXISTS idx_items_test ON test_items(test_id);
