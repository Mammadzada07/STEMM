-- =====================================================================
-- Smart Timetable System - PostgreSQL (UTF-8) - muellim / fenn / qrup / ixtisas datasi
-- Saytin SQLAlchemy modellerine uygun cedvel adlari/sutunlari + elave sahələr:
--   "user": code, father_name, gender, birth_date, phone, major_id
--   "group": faculty_id, major_id
--   yeni cedvellər: faculty, major, teacher_faculty, teaching_assignment, exam
-- Menbe: Muellimler_fakulteler_uzre.xlsx + Muellim_fakulte_ders_birlesdirilmis.xlsx
-- ISLETMEK: psql -U USER -d DBNAME -f smart_timetable_postgres.sql
-- DIQQET: fayl evvelce cedvelleri SILIR (DROP) ve yeniden yaradir.
-- =====================================================================
SET client_encoding = 'UTF8';

DROP TABLE IF EXISTS teaching_assignment, teacher_faculty, exam, password_reset_token, announcement, extra_lesson_request, course_material,
  uploaded_timetable_file, generated_timetable, schedule_entry, enrollment, room, course,
  "user", "group", major, system_settings, faculty, university CASCADE;

CREATE TABLE university (
  id SERIAL PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  domain VARCHAR(100) NOT NULL UNIQUE,
  address VARCHAR(300),
  founded INTEGER
);

CREATE TABLE faculty (
  id SERIAL PRIMARY KEY,
  name VARCHAR(200) NOT NULL UNIQUE
);

-- code = qrup kodunun herf hissesi (KOM24A -> KOM). Qrupu olmayan ixtisasda NULL.
CREATE TABLE major (
  id SERIAL PRIMARY KEY,
  code VARCHAR(10) UNIQUE,
  name VARCHAR(150) NOT NULL UNIQUE,
  faculty_id INTEGER REFERENCES faculty(id)
);

CREATE TABLE "group" (
  id SERIAL PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  year INTEGER DEFAULT 1,
  size INTEGER DEFAULT 25,
  university_id INTEGER REFERENCES university(id),
  faculty_id INTEGER REFERENCES faculty(id),
  major_id INTEGER REFERENCES major(id)
);

CREATE TABLE "user" (
  id SERIAL PRIMARY KEY,
  full_name VARCHAR(200) NOT NULL,
  email VARCHAR(200) NOT NULL UNIQUE,
  password_hash VARCHAR(300) NOT NULL,
  role VARCHAR(20) NOT NULL,
  university_id INTEGER REFERENCES university(id),
  department VARCHAR(250),
  year INTEGER,
  avatar_initials VARCHAR(5),
  group_id INTEGER REFERENCES "group"(id),
  code VARCHAR(10) UNIQUE,
  father_name VARCHAR(100),
  gender VARCHAR(1),
  birth_date DATE,
  phone VARCHAR(30),
  major_id INTEGER REFERENCES major(id)
);

CREATE TABLE course (
  id SERIAL PRIMARY KEY,
  code VARCHAR(20) NOT NULL,
  name VARCHAR(200) NOT NULL,
  credits INTEGER DEFAULT 3,
  is_lab BOOLEAN DEFAULT FALSE,
  teacher_id INTEGER REFERENCES "user"(id),
  university_id INTEGER REFERENCES university(id),
  color VARCHAR(20) DEFAULT '#0f8f5f'
);

CREATE TABLE room (
  id SERIAL PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  capacity INTEGER DEFAULT 30,
  is_lab BOOLEAN DEFAULT FALSE,
  university_id INTEGER REFERENCES university(id)
);

CREATE TABLE enrollment (
  id SERIAL PRIMARY KEY,
  student_id INTEGER REFERENCES "user"(id),
  course_id INTEGER REFERENCES course(id),
  grade DOUBLE PRECISION,
  attendance DOUBLE PRECISION DEFAULT 100.0,
  status VARCHAR(20) DEFAULT 'active'
);

CREATE TABLE schedule_entry (
  id SERIAL PRIMARY KEY,
  course_id INTEGER REFERENCES course(id),
  teacher_id INTEGER REFERENCES "user"(id),
  room_id INTEGER REFERENCES room(id),
  group_id INTEGER REFERENCES "group"(id),
  day VARCHAR(20),
  time_start VARCHAR(10),
  time_end VARCHAR(10),
  semester VARCHAR(20),
  generated_at TIMESTAMP DEFAULT (now() at time zone 'utc')
);

CREATE TABLE generated_timetable (
  id SERIAL PRIMARY KEY,
  day VARCHAR(20),
  start_time VARCHAR(10),
  end_time VARCHAR(10),
  course_id VARCHAR(20),
  course_name VARCHAR(200),
  teacher_name VARCHAR(200),
  room_name VARCHAR(50),
  group_name VARCHAR(50),
  course_type VARCHAR(20),
  status VARCHAR(20) DEFAULT 'scheduled',
  created_at TIMESTAMP DEFAULT (now() at time zone 'utc')
);

CREATE TABLE uploaded_timetable_file (
  id SERIAL PRIMARY KEY,
  filename VARCHAR(300),
  uploaded_by INTEGER REFERENCES "user"(id),
  uploaded_at TIMESTAMP DEFAULT (now() at time zone 'utc'),
  analysis_status VARCHAR(20) DEFAULT 'pending'
);

CREATE TABLE system_settings (
  id SERIAL PRIMARY KEY,
  is_timetable_published BOOLEAN DEFAULT FALSE,
  is_exam_published BOOLEAN DEFAULT FALSE
);

CREATE TABLE course_material (
  id SERIAL PRIMARY KEY,
  course_id INTEGER NOT NULL REFERENCES course(id),
  teacher_id INTEGER NOT NULL REFERENCES "user"(id),
  title VARCHAR(200) NOT NULL,
  description VARCHAR(500),
  file_type VARCHAR(20) DEFAULT 'pdf',
  file_url VARCHAR(500),
  created_at TIMESTAMP DEFAULT (now() at time zone 'utc')
);

CREATE TABLE extra_lesson_request (
  id SERIAL PRIMARY KEY,
  teacher_id INTEGER NOT NULL REFERENCES "user"(id),
  course_id INTEGER NOT NULL REFERENCES course(id),
  room_id INTEGER NOT NULL REFERENCES room(id),
  lesson_date DATE NOT NULL,
  day VARCHAR(20) NOT NULL,
  start_time VARCHAR(10) NOT NULL,
  end_time VARCHAR(10) NOT NULL,
  message VARCHAR(500),
  status VARCHAR(20) DEFAULT 'notified',
  created_at TIMESTAMP DEFAULT (now() at time zone 'utc')
);

CREATE TABLE announcement (
  id SERIAL PRIMARY KEY,
  title VARCHAR(500) NOT NULL,
  announcement_type VARCHAR(20) DEFAULT 'info',
  audience VARCHAR(20) DEFAULT 'all',
  source_type VARCHAR(50),
  source_id INTEGER,
  created_at TIMESTAMP DEFAULT (now() at time zone 'utc')
);

CREATE TABLE password_reset_token (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES "user"(id),
  token_hash VARCHAR(255) NOT NULL UNIQUE,
  created_at TIMESTAMP DEFAULT (now() at time zone 'utc'),
  expires_at TIMESTAMP NOT NULL,
  used_at TIMESTAMP
);

CREATE TABLE exam (
  id SERIAL PRIMARY KEY,
  course_id INTEGER NOT NULL REFERENCES course(id),
  group_id INTEGER NOT NULL REFERENCES "group"(id),
  teacher_id INTEGER NOT NULL REFERENCES "user"(id),
  room_id INTEGER NOT NULL REFERENCES room(id),
  exam_date DATE NOT NULL,
  start_time VARCHAR(10) NOT NULL,
  end_time VARCHAR(10) NOT NULL,
  exam_type VARCHAR(30) DEFAULT 'Final',
  created_at TIMESTAMP DEFAULT (now() at time zone 'utc')
);

-- Muellimin hansi fakultede(lerde) ders dediyi
CREATE TABLE teacher_faculty (
  teacher_id INTEGER NOT NULL REFERENCES "user"(id),
  faculty_id INTEGER NOT NULL REFERENCES faculty(id),
  PRIMARY KEY (teacher_id, faculty_id)
);

-- Muellim - fenn - qrup baglantisi (Excel-deki her setir qruplara bolunub; group_id NULL = qrup yazilmayib)
CREATE TABLE teaching_assignment (
  id SERIAL PRIMARY KEY,
  teacher_id INTEGER NOT NULL REFERENCES "user"(id),
  course_id INTEGER NOT NULL REFERENCES course(id),
  group_id INTEGER REFERENCES "group"(id),
  faculty_id INTEGER NOT NULL REFERENCES faculty(id)
);

CREATE INDEX ix_ta_teacher ON teaching_assignment(teacher_id);
CREATE INDEX ix_ta_group ON teaching_assignment(group_id);
CREATE INDEX ix_user_group ON "user"(group_id);
CREATE INDEX ix_schedule_group ON schedule_entry(group_id);
CREATE INDEX ix_schedule_teacher ON schedule_entry(teacher_id);
CREATE INDEX ix_exam_group_date ON exam(group_id, exam_date);



BEGIN;

INSERT INTO university (id, name, domain, address, founded) VALUES (1, 'EMM', 'karabakh.edu.az', 'Baku, Azerbaijan', 2021);

INSERT INTO faculty (id, name) VALUES (1, 'Mühəndislik fakültəsi');
INSERT INTO faculty (id, name) VALUES (2, 'Təbiət elmləri fakültəsi');
INSERT INTO faculty (id, name) VALUES (3, 'Pedaqoji fakültə');
INSERT INTO faculty (id, name) VALUES (4, 'Humanitar və sosial elmlər məktəbi');

INSERT INTO major (id, code, name, faculty_id) VALUES (1, 'AZLT', 'Azərbaycan dili və ədəbiyyatı müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (2, 'İR', 'Beynəlxalq münasibətlər', 4);
INSERT INTO major (id, code, name, faculty_id) VALUES (3, 'BİOL', 'Biologiya', 2);
INSERT INTO major (id, code, name, faculty_id) VALUES (4, 'BİO', 'Biologiya müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (5, 'GEO', 'Coğrafiya müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (6, 'DAM', 'Data analitika', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (7, NULL, 'Dövlət və ictimai münasibətlər', 4);
INSERT INTO major (id, code, name, faculty_id) VALUES (8, 'EEM', 'Elektrik və elektronika mühəndisliyi', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (9, 'PHY', 'Fizika müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (10, 'LAW', 'Hüquqşünaslıq', 4);
INSERT INTO major (id, code, name, faculty_id) VALUES (11, 'CHİM', 'Kimya', 2);
INSERT INTO major (id, code, name, faculty_id) VALUES (12, 'CHE', 'Kimya müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (13, 'KOM', 'Kompüter mühəndisliyi', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (14, 'LTM', 'Loqistika və nəqliyyat texnologiyası', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (15, 'MRM', 'Mexatronika və robototexnika mühəndisliyi', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (16, 'PSY', 'Psixologiya', 4);
INSERT INTO major (id, code, name, faculty_id) VALUES (17, 'RİM', 'Riyaziyyat', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (18, 'MATH', 'Riyaziyyat müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (19, 'HİS', 'Tarix', 4);
INSERT INTO major (id, code, name, faculty_id) VALUES (20, 'HİST', 'Tarix müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (21, 'ENGL', 'Xarici dil müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (22, 'PRED', 'İbtidai sinif müəllimliyi', 3);
INSERT INTO major (id, code, name, faculty_id) VALUES (23, 'İTM', 'İnformasiya təhlükəsizliyi', 1);
INSERT INTO major (id, code, name, faculty_id) VALUES (24, 'İNM', 'İnşaat mühəndisliyi', 1);

INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (1, 'AZLT24A', 3, 1, 3, 1);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (2, 'AZLT24B', 3, 1, 3, 1);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (3, 'AZLT25A', 2, 1, 3, 1);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (4, 'AZLT25B', 2, 1, 3, 1);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (5, 'AZLT26A', 1, 1, 3, 1);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (6, 'AZLT26B', 1, 1, 3, 1);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (7, 'BİO25', 2, 1, 3, 4);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (8, 'BİO26', 1, 1, 3, 4);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (9, 'BİOL26', 1, 1, 2, 3);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (10, 'CHE25', 2, 1, 3, 12);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (11, 'CHE26', 1, 1, 3, 12);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (12, 'CHİM26', 1, 1, 2, 11);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (13, 'DAM25', 2, 1, 1, 6);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (14, 'DAM26', 1, 1, 1, 6);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (15, 'EEM24', 3, 1, 1, 8);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (16, 'EEM25', 2, 1, 1, 8);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (17, 'ENGL23S', 4, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (18, 'ENGL24A', 3, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (19, 'ENGL24B', 3, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (20, 'ENGL25A', 2, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (21, 'ENGL25B', 2, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (22, 'ENGL26A', 1, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (23, 'ENGL26B', 1, 1, 3, 21);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (24, 'GEO25', 2, 1, 3, 5);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (25, 'GEO26', 1, 1, 3, 5);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (26, 'HİS24-UG', 3, 1, 4, 19);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (27, 'HİS25-UG', 2, 1, 4, 19);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (28, 'HİS26-UG', 1, 1, 4, 19);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (29, 'HİST26', 1, 1, 3, 20);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (30, 'KOM24A', 3, 1, 1, 13);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (31, 'KOM24B', 3, 1, 1, 13);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (32, 'KOM24C', 3, 1, 1, 13);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (33, 'KOM24D', 3, 1, 1, 13);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (34, 'KOM25A', 2, 1, 1, 13);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (35, 'KOM26', 1, 1, 1, 13);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (36, 'LAW23S-UG', 4, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (37, 'LAW24A-UG', 3, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (38, 'LAW24B-UG', 3, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (39, 'LAW25A-UG', 2, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (40, 'LAW25B-UG', 2, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (41, 'LAW25C-UG', 2, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (42, 'LAW26A-UG', 1, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (43, 'LAW26B-UG', 1, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (44, 'LAW26C-UG', 1, 1, 4, 10);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (45, 'LTM24', 3, 1, 1, 14);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (46, 'LTM25', 2, 1, 1, 14);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (47, 'MATH24A', 3, 1, 3, 18);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (48, 'MATH24B', 3, 1, 3, 18);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (49, 'MATH25A', 2, 1, 3, 18);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (50, 'MATH25B', 2, 1, 3, 18);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (51, 'MATH26A', 1, 1, 3, 18);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (52, 'MATH26B', 1, 1, 3, 18);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (53, 'MRM24', 3, 1, 1, 15);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (54, 'MRM25', 2, 1, 1, 15);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (55, 'PHY26', 1, 1, 3, 9);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (56, 'PRED24A', 3, 1, 3, 22);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (57, 'PRED24B', 3, 1, 3, 22);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (58, 'PRED25A', 2, 1, 3, 22);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (59, 'PRED25B', 2, 1, 3, 22);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (60, 'PRED26A', 1, 1, 3, 22);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (61, 'PSY24-UG', 3, 1, 4, 16);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (62, 'PSY25-UG', 2, 1, 4, 16);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (63, 'PSY26-UG', 1, 1, 4, 16);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (64, 'RİM25', 2, 1, 1, 17);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (65, 'RİM26', 1, 1, 1, 17);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (66, 'İNM24', 3, 1, 1, 24);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (67, 'İNM25', 2, 1, 1, 24);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (68, 'İR24A-UG', 3, 1, 4, 2);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (69, 'İR24B-UG', 3, 1, 4, 2);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (70, 'İR25A-UG', 2, 1, 4, 2);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (71, 'İR25B-UG', 2, 1, 4, 2);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (72, 'İR26A-UG', 1, 1, 4, 2);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (73, 'İR26B-UG', 1, 1, 4, 2);
INSERT INTO "group" (id, name, year, university_id, faculty_id, major_id) VALUES (74, 'İTM26', 1, 1, 1, 23);

INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (1, 'University Admin', 'admin@karabakh.edu.az', 'scrypt:32768:8:1$lLl45AKLfPudgzRg$176abe3cfad3af8f5463774e62bf2c063eed15f09689bf03792cbe269129ae3979358124bc64395831a9521c8511f33243645059e80bdb4cb9e7cecb5c09e71f', 'admin', 1, 'Administration', 'UA', 'a000001', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (2, 'Abbasova Nigar', 'm224906@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Pedaqoji fakültə', 'AN', 'm224906', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (3, 'Abdullayeva Məryəm', 'm435003@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'AM', 'm435003', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (4, 'Abdullayeva Sona', 'm626925@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'AS', 'm626925', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (5, 'Abdullayeva Zülfiyyə', 'm636685@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'AZ', 'm636685', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (6, 'Abutalıbov Anar', 'm778636@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'AA', 'm778636', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (7, 'Adilov Qabil', 'm207622@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'AQ', 'm207622', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (8, 'Allahverdiyev Ramin', 'm334130@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi, Pedaqoji fakültə', 'AR', 'm334130', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (9, 'Allahverdiyeva Zülfiyyə', 'm730226@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'AZ', 'm730226', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (10, 'Allahverdiyeva Ülkər', 'm751673@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'AÜ', 'm751673', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (11, 'Alışzadə Nigar', 'm683594@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'AN', 'm683594', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (12, 'Amanova Gülay', 'm541046@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'AG', 'm541046', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (13, 'Ağasiyev Kənan', 'm921426@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'AK', 'm921426', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (14, 'Babayeva Səbinə', 'm700381@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'BS', 'm700381', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (15, 'Babazadə Leyla', 'm674421@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'BL', 'm674421', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (16, 'Baxşəliyeva Zeynəb', 'm983322@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'BZ', 'm983322', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (17, 'Bayramov Elman', 'm866025@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'BE', 'm866025', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (18, 'Bayramov Elmar', 'm914295@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'BE', 'm914295', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (19, 'Bayramova Günay', 'm905427@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'BG', 'm905427', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (20, 'Cümşüdov Nurlan', 'm614750@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'CN', 'm614750', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (21, 'Cəfərzadə Səbinə', 'm887507@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'CS', 'm887507', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (22, 'Dadaşov Səxavət', 'm910625@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Pedaqoji fakültə', 'DS', 'm910625', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (23, 'Dadaşova Aygün', 'm715011@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'DA', 'm715011', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (24, 'Dadaşova Venera', 'm562521@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'DV', 'm562521', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (25, 'Dədəyev Bilal', 'm351589@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'DB', 'm351589', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (26, 'Eldarov Turan', 'm102657@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'ET', 'm102657', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (27, 'Eminova Gülşən', 'm744039@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'EG', 'm744039', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (28, 'Eyyubova Fəridə', 'm184644@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'EF', 'm184644', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (29, 'Florence Somer', 'm216115@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'FS', 'm216115', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (30, 'Fətullayev Ramin', 'm401193@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'FR', 'm401193', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (31, 'Fətullayeva Sevda', 'm956436@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'FS', 'm956436', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (32, 'Güləhmədov Orxan', 'm202814@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Mühəndislik fakültəsi', 'GO', 'm202814', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (33, 'Hacızadə Aydan', 'm571497@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'HA', 'm571497', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (34, 'Hümbətov Şamil', 'm112046@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'HŞ', 'm112046', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (35, 'Hümmətzadə Gülyaz', 'm954340@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'HG', 'm954340', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (36, 'Hümmətzadə Şamil', 'm818461@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'HŞ', 'm818461', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (37, 'Hüseynli Aysu', 'm614102@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'HA', 'm614102', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (38, 'Hüseynov Amin', 'm812390@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'HA', 'm812390', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (39, 'Hüseynova Aysu', 'm429497@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'HA', 'm429497', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (40, 'Hüseynova Şəfa', 'm320436@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Humanitar və sosial elmlər məktəbi', 'HŞ', 'm320436', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (41, 'Hüsrev Kostacı', 'm516512@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'HK', 'm516512', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (42, 'Həsənli Orxan', 'm363730@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'HO', 'm363730', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (43, 'Həsənov Fuad', 'm464545@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Pedaqoji fakültə', 'HF', 'm464545', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (44, 'Həsənov Murad', 'm473960@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'HM', 'm473960', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (45, 'Həsənova Aysel', 'm944246@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'HA', 'm944246', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (46, 'Həsənova Nahidə', 'm494625@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'HN', 'm494625', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (47, 'Həsənova Rəna', 'm882206@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'HR', 'm882206', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (48, 'Həsənzadə Ləman', 'm638535@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'HL', 'm638535', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (49, 'Həşimli Ceyran', 'm768695@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'HC', 'm768695', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (50, 'Kəngərli Zöhrə', 'm180027@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'KZ', 'm180027', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (51, 'Kərimli Ülviyyə', 'm858237@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'KÜ', 'm858237', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (52, 'Kərimova Mələk', 'm456929@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'KM', 'm456929', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (53, 'Mahmudova Həcər', 'm194020@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Təbiət elmləri fakültəsi, Humanitar və sosial elmlər məktəbi', 'MH', 'm194020', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (54, 'Malahova Lamiyə', 'm684529@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'ML', 'm684529', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (55, 'Maqsudova Kubra', 'm664201@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MK', 'm664201', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (56, 'Mehtiyeva Nərgiz', 'm406311@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'MN', 'm406311', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (57, 'Mikayılova Zərifə', 'm401572@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Təbiət elmləri fakültəsi, Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'MZ', 'm401572', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (58, 'Mirzəyev Hüseyn', 'm579668@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'MH', 'm579668', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (59, 'Mollazadə Afət', 'm247732@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MA', 'm247732', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (60, 'Mustafayev Mustafa', 'm776116@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'MM', 'm776116', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (61, 'Muxtarova Simuzər', 'm838171@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'MS', 'm838171', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (62, 'Məhərov İbrahim', 'm851215@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Pedaqoji fakültə', 'Mİ', 'm851215', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (63, 'Məhərrəmova Eltac', 'm705472@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'ME', 'm705472', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (64, 'Məlikova Aytəkin', 'm424008@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MA', 'm424008', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (65, 'Məmmədli Abdulxaliq', 'm125941@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MA', 'm125941', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (66, 'Məmmədli Leyla', 'm988976@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'ML', 'm988976', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (67, 'Məmmədov Məhəmməd', 'm845393@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'MM', 'm845393', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (68, 'Məmmədov Qulamhüseyn', 'm486761@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Təbiət elmləri fakültəsi', 'MQ', 'm486761', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (69, 'Məmmədova Fizzə', 'm481201@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MF', 'm481201', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (70, 'Məmmədova Günay', 'm583469@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'MG', 'm583469', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (71, 'Məmmədova Kamilla', 'm542727@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MK', 'm542727', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (72, 'Məmmədova Lalə', 'm195089@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'ML', 'm195089', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (73, 'Məmmədova Nuranə', 'm518144@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'MN', 'm518144', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (74, 'Məmmədova Nərgiz', 'm714169@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'MN', 'm714169', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (75, 'Məmmədova Ruhiyyə', 'm681381@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MR', 'm681381', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (76, 'Məmmədova Sahilə', 'm622668@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'MS', 'm622668', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (77, 'Məmmədova Turanə', 'm222104@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'MT', 'm222104', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (78, 'Məmmədova Ülkər', 'm546109@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'MÜ', 'm546109', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (79, 'Məmmədova Şərqiyyə', 'm630955@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'MŞ', 'm630955', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (80, 'Nağıyeva Lalə', 'm941533@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'NL', 'm941533', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (81, 'Nağıyeva Mətanət', 'm886585@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'NM', 'm886585', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (82, 'Nuriyev Ürfət', 'm729318@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'NÜ', 'm729318', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (83, 'Nəcəfov Əzizağa', 'm614883@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'NƏ', 'm614883', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (84, 'Nəcəfova Aynur', 'm517488@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'NA', 'm517488', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (85, 'Nərmanova Ayşə', 'm650138@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Təbiət elmləri fakültəsi, Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'NA', 'm650138', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (86, 'Orucov Polad', 'm371207@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'OP', 'm371207', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (87, 'Paşayeva Gülnarə', 'm985499@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'PG', 'm985499', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (88, 'Qafarlı Günəş', 'm540366@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'QG', 'm540366', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (89, 'Qarayev Tərlan', 'm691396@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Mühəndislik fakültəsi', 'QT', 'm691396', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (90, 'Quliyev Arslan', 'm602467@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'QA', 'm602467', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (91, 'Quliyev Bayram', 'm637866@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'QB', 'm637866', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (92, 'Quliyev Elçin', 'm643148@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Pedaqoji fakültə', 'QE', 'm643148', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (93, 'Quliyeva Ülviyyə', 'm944285@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Humanitar və sosial elmlər məktəbi', 'QÜ', 'm944285', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (94, 'Qulizadə Firəngiz', 'm126608@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'QF', 'm126608', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (95, 'Quluzadə Nərmin', 'm703472@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'QN', 'm703472', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (96, 'Qədimova Mətanət', 'm335431@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'QM', 'm335431', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (97, 'Qədirov Asif', 'm903027@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'QA', 'm903027', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (98, 'Qəhrəmanova Gülnar', 'm235265@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Humanitar və sosial elmlər məktəbi', 'QG', 'm235265', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (99, 'Ramazanova Nigar', 'm957873@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'RN', 'm957873', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (100, 'Rəhimli Cavad', 'm151262@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'RC', 'm151262', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (101, 'Rəsulov Elnur', 'm838892@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'RE', 'm838892', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (102, 'Salmanova Gülnar', 'm648632@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'SG', 'm648632', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (103, 'Seyfiyeva Leyla', 'm803052@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'SL', 'm803052', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (104, 'Soltanov Mirzəcan', 'm207559@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'SM', 'm207559', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (105, 'Sultanlı Fidan', 'm852151@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'SF', 'm852151', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (106, 'Səlimova Aytac', 'm752539@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'SA', 'm752539', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (107, 'Sərxanova Gülşən', 'm550268@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'SG', 'm550268', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (108, 'Tağıyeva Nişanə', 'm592873@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'TN', 'm592873', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (109, 'Turə Müzəffər Həqiqi', 'm249330@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Humanitar və sosial elmlər məktəbi', 'TM', 'm249330', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (110, 'Təhməzova Günay', 'm605532@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'TG', 'm605532', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (111, 'Xəlili Rəhimə', 'm340047@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'XR', 'm340047', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (112, 'Xəlilova Nərgiz', 'm990900@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'XN', 'm990900', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (113, 'Yolçuyeva Aytac', 'm227940@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'YA', 'm227940', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (114, 'Yunuszadə Aygün', 'm757111@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'YA', 'm757111', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (115, 'Yəhyazadə Nigar', 'm834744@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi, Təbiət elmləri fakültəsi', 'YN', 'm834744', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (116, 'Ziyayeva Zəminə', 'm578985@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'ZZ', 'm578985', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (117, 'İbadlı Vəsilə', 'm807058@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'İV', 'm807058', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (118, 'İbadova Nailə', 'm592207@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'İN', 'm592207', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (119, 'İbrahimov Elçin', 'm849231@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'İE', 'm849231', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (120, 'İbrahimova Nailə', 'm672136@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'İN', 'm672136', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (121, 'İsayev Məhəmməd', 'm363199@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'İM', 'm363199', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (122, 'İsmayılov Namiq', 'm686988@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'İN', 'm686988', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (123, 'İsmayılova Elvira', 'm521611@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'İE', 'm521611', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (124, 'Şərifova Səidə', 'm802287@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Təbiət elmləri fakültəsi', 'ŞS', 'm802287', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (125, 'Əbilov Şamxal', 'm422570@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'ƏŞ', 'm422570', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (126, 'Əhmədli Dilqəm', 'm674775@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Təbiət elmləri fakültəsi', 'ƏD', 'm674775', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (127, 'Əhmədov Əlirza', 'm938653@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Təbiət elmləri fakültəsi', 'ƏƏ', 'm938653', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (128, 'Əhmədova Könül', 'm778285@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'ƏK', 'm778285', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (129, 'Əkbərova Aygün', 'm626279@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Humanitar və sosial elmlər məktəbi', 'ƏA', 'm626279', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (130, 'Əliyev Urfan', 'm832245@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə, Mühəndislik fakültəsi, Humanitar və sosial elmlər məktəbi', 'ƏU', 'm832245', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (131, 'Əliyeva Leyla', 'm602155@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'ƏL', 'm602155', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (132, 'Əlizadə Elvin', 'm943992@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi', 'ƏE', 'm943992', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (133, 'Əlizadə Fatimə', 'm521473@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Pedaqoji fakültə', 'ƏF', 'm521473', NULL);
INSERT INTO "user" (id, full_name, email, password_hash, role, university_id, department, avatar_initials, code, major_id) VALUES (134, 'Əlizadə Ödər', 'm554103@karabakh.edu.az', 'scrypt:32768:8:1$rwyVIzDmxs1nLMZ1$713234ea11cbc871c0109f1c894034f6d983c924391a7baf3f65c6c77151a32bb6e0f3d6e358bba48108dbf42fa1a741170b2bd95b5df6d3adc59b6f84241bf7', 'teacher', 1, 'Mühəndislik fakültəsi, Pedaqoji fakültə', 'ƏÖ', 'm554103', NULL);

INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (1, 'D001', 'Akademik yazı və oxu', FALSE, 59, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (2, 'D001', 'Akademik yazı və oxu', FALSE, 107, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (3, 'D002', 'Alqoritmlər analizi', FALSE, 82, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (4, 'D002', 'Alqoritmlər analizi', FALSE, 93, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (5, 'D003', 'Analitik həndəsə', FALSE, 127, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (6, 'D004', 'Anbar və inventar idarəetmə', FALSE, 42, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (7, 'D005', 'Arxeologiya və etnoqrafiyanın əsasları', FALSE, 26, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (8, 'D006', 'Asiya və Afrika ölkələri tarixi-1', FALSE, 29, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (9, 'D007', 'Avropa ittifaqı hüququ', FALSE, 101, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (10, 'D008', 'Avropa və Amerika ölkələrinin tarixi-1', FALSE, 117, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (11, 'D009', 'Azərbaycan Respublikasının təhsil siyasəti', FALSE, 131, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (12, 'D010', 'Azərbaycan dilində işgüzar və akademik kommunikasiya', FALSE, 35, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (13, 'D010', 'Azərbaycan dilində işgüzar və akademik kommunikasiya', FALSE, 46, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (14, 'D010', 'Azərbaycan dilində işgüzar və akademik kommunikasiya', FALSE, 59, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (15, 'D010', 'Azərbaycan dilində işgüzar və akademik kommunikasiya', FALSE, 105, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (16, 'D010', 'Azərbaycan dilində işgüzar və akademik kommunikasiya', FALSE, 119, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (17, 'D011', 'Azərbaycan tarixi', FALSE, 15, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (18, 'D011', 'Azərbaycan tarixi', FALSE, 25, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (19, 'D011', 'Azərbaycan tarixi', FALSE, 68, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (20, 'D011', 'Azərbaycan tarixi', FALSE, 85, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (21, 'D011', 'Azərbaycan tarixi', FALSE, 91, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (22, 'D011', 'Azərbaycan tarixi', FALSE, 134, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (23, 'D012', 'Azərbaycan tarixi və mədəniyyəti', FALSE, 68, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (24, 'D012', 'Azərbaycan tarixi və mədəniyyəti', FALSE, 134, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (25, 'D013', 'Azərbaycan tarixi-1', FALSE, 15, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (26, 'D014', 'Azərbaycan tarixi-2', FALSE, 91, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (27, 'D015', 'Azərbaycan tarixi-3', FALSE, 25, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (28, 'D016', 'Azərbaycan uşaq ədəbiyyatı', FALSE, 84, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (29, 'D017', 'Beynəlxalq hüquq', FALSE, 100, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (30, 'D018', 'Beynəlxalq münasibətlər tarixi-2', FALSE, 125, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (31, 'D019', 'Beynəlxalq ümumi hüquq', FALSE, 48, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (32, 'D020', 'Biologiyada riyaziyyat', FALSE, 130, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (33, 'D021', 'Botanika-1', FALSE, 51, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (34, 'D022', 'Britaniya ədəbiyyatı', FALSE, 13, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (35, 'D023', 'Calculus-1', FALSE, 127, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (36, 'D024', 'Cinayət hüququ-1', FALSE, 72, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (37, 'D025', 'Cinayət prosesual hüquq-1', FALSE, 72, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (38, 'D026', 'Coğrafi analiz üçün riyaziyyat', FALSE, 127, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (39, 'D027', 'Cəbr və ədədlər nəzəriyyəsi-1', FALSE, 62, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (40, 'D028', 'Cənubi qafqaz və onun yaxın çevrəsi', FALSE, 67, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (41, 'D029', 'Data analitikanın əsasları', FALSE, 11, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (42, 'D030', 'Digər dillərdə danışanlar üçün ingilis dili', FALSE, 107, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (43, 'D031', 'Dilçiliyə giriş', FALSE, 111, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (44, 'D031', 'Dilçiliyə giriş', FALSE, 116, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (45, 'D032', 'Diplomatik yazışmalar', FALSE, 94, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (46, 'D033', 'Diqqət və hafizə psixologiyası', FALSE, 8, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (47, 'D034', 'Dizayn təfəkkürü', FALSE, 65, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (48, 'D035', 'Dövrələr nəzəriyyəsi-1', FALSE, 112, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (49, 'D036', 'Dünya regional coğrafiyası', FALSE, 86, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (50, 'D037', 'Ehtimal nəzəriyyəsi və riyazi statistika', FALSE, 7, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (51, 'D038', 'Ekologiya və davamlı inkişaf', FALSE, 22, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (52, 'D039', 'Eksperimental psixologiya', FALSE, 52, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (53, 'D040', 'Elektrik maşınları', FALSE, 121, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (54, 'D041', 'Elektrik və elektron dövrələr', FALSE, 56, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (55, 'D041', 'Elektrik və elektron dövrələr', FALSE, 112, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (56, 'D041', 'Elektrik və elektron dövrələr', FALSE, 132, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (57, 'D042', 'Elektron dövrələr-2', FALSE, 112, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (58, 'D043', 'Elektronika', FALSE, 132, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (59, 'D044', 'Elementar riyaziyyat', FALSE, 62, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (60, 'D045', 'Elm və texnologiya tarixi', FALSE, 29, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (61, 'D046', 'Fizika', FALSE, 32, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (62, 'D047', 'Fonetika', FALSE, 116, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (63, 'D048', 'Hidravika', FALSE, 102, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (64, 'D049', 'Hüquq tarixi', FALSE, 50, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (65, 'D050', 'Hüquq və hüquq sisteminin əsasları', FALSE, 4, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (66, 'D051', 'Kartoqrafiya', FALSE, 47, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (67, 'D052', 'Karyera planlaması və yumşaq bacarıqlar', FALSE, 80, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (68, 'D052', 'Karyera planlaması və yumşaq bacarıqlar', FALSE, 117, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (69, 'D053', 'Kimya', FALSE, 22, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (70, 'D054', 'Kimyanın əsasları-1', FALSE, 126, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (71, 'D055', 'Komersiya hüququ', FALSE, 50, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (72, 'D056', 'Kompüter arxitekturası', FALSE, 20, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (73, 'D057', 'Kompüter mühəndisliyinə giriş', FALSE, 93, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (74, 'D058', 'Kompüter proqramlaşdırılması', FALSE, 122, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (75, 'D059', 'Kompüter şəbəkələri', FALSE, 20, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (76, 'D059', 'Kompüter şəbəkələri', FALSE, 41, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (77, 'D060', 'Kurikulum və qiymətləndirmə', FALSE, 133, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (78, 'D061', 'Leksikologiya', FALSE, 46, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (79, 'D062', 'Liderlik', FALSE, 71, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (80, 'D063', 'Loqistikanın əsasları', FALSE, 42, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (81, 'D064', 'Material müqaviməti-2', FALSE, 102, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (82, 'D065', 'Materialşünaslıq', FALSE, 112, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (83, 'D066', 'Maşın mexanizmlər nəzəriyyəsi', FALSE, 58, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (84, 'D067', 'Mexanika', FALSE, 32, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (85, 'D068', 'Mikroiqtisadiyyatın əsasları', FALSE, 12, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (86, 'D069', 'Müasir diplomatiya', FALSE, 125, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (87, 'D070', 'Müasir proqramlaşdırma dilləri-1', FALSE, 11, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (88, 'D070', 'Müasir proqramlaşdırma dilləri-1', FALSE, 92, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (89, 'D071', 'Müasir tədris strategiyaları və metodları', FALSE, 38, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (90, 'D072', 'Mühəndis proqramlaşdırılması', FALSE, 104, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (91, 'D073', 'Mülkü hüquq-1', FALSE, 97, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (92, 'D074', 'Mülkü prosesual hüquq', FALSE, 60, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (93, 'D075', 'Mənbəşünaslıq', FALSE, 91, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (94, 'D076', 'Məntiq', FALSE, 69, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (95, 'D077', 'Nəqliyyat növlərinin konstruksiya xüsusiyyətləri', FALSE, 43, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (96, 'D078', 'Nəqliyyat-ekspedisiya fəaliyyəti', FALSE, 42, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (97, 'D079', 'Nəqliyyatda təhlükəsizlik', FALSE, 43, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (98, 'D080', 'Nəqliyyatda yükləmə-boşaltma işləri', FALSE, 58, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (99, 'D081', 'Nəqliyyatın idarəedilməsi', FALSE, 43, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (100, 'D082', 'Onurğasızlıqlar zoologiyası', FALSE, 128, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (101, 'D083', 'Oyun və sensor pedaqogika', FALSE, 49, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (102, 'D084', 'Pedaqogika', FALSE, 23, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (103, 'D084', 'Pedaqogika', FALSE, 111, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (104, 'D084', 'Pedaqogika', FALSE, 133, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (105, 'D085', 'Praktik ingilis dili', FALSE, 3, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (106, 'D085', 'Praktik ingilis dili', FALSE, 9, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (107, 'D085', 'Praktik ingilis dili', FALSE, 10, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (108, 'D085', 'Praktik ingilis dili', FALSE, 14, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (109, 'D085', 'Praktik ingilis dili', FALSE, 16, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (110, 'D085', 'Praktik ingilis dili', FALSE, 17, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (111, 'D085', 'Praktik ingilis dili', FALSE, 18, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (112, 'D085', 'Praktik ingilis dili', FALSE, 37, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (113, 'D085', 'Praktik ingilis dili', FALSE, 39, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (114, 'D085', 'Praktik ingilis dili', FALSE, 40, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (115, 'D085', 'Praktik ingilis dili', FALSE, 45, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (116, 'D085', 'Praktik ingilis dili', FALSE, 53, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (117, 'D085', 'Praktik ingilis dili', FALSE, 55, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (118, 'D085', 'Praktik ingilis dili', FALSE, 57, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (119, 'D085', 'Praktik ingilis dili', FALSE, 61, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (120, 'D085', 'Praktik ingilis dili', FALSE, 63, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (121, 'D085', 'Praktik ingilis dili', FALSE, 64, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (122, 'D085', 'Praktik ingilis dili', FALSE, 74, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (123, 'D085', 'Praktik ingilis dili', FALSE, 77, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (124, 'D085', 'Praktik ingilis dili', FALSE, 87, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (125, 'D085', 'Praktik ingilis dili', FALSE, 88, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (126, 'D085', 'Praktik ingilis dili', FALSE, 90, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (127, 'D085', 'Praktik ingilis dili', FALSE, 96, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (128, 'D085', 'Praktik ingilis dili', FALSE, 98, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (129, 'D085', 'Praktik ingilis dili', FALSE, 99, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (130, 'D085', 'Praktik ingilis dili', FALSE, 108, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (131, 'D085', 'Praktik ingilis dili', FALSE, 109, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (132, 'D085', 'Praktik ingilis dili', FALSE, 110, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (133, 'D085', 'Praktik ingilis dili', FALSE, 113, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (134, 'D085', 'Praktik ingilis dili', FALSE, 114, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (135, 'D085', 'Praktik ingilis dili', FALSE, 115, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (136, 'D085', 'Praktik ingilis dili', FALSE, 118, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (137, 'D085', 'Praktik ingilis dili', FALSE, 129, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (138, 'D086', 'Proqramlaşdırmanın əsasları', FALSE, 92, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (139, 'D087', 'Proqramlaşdırmanın əsasları-1', FALSE, 2, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (140, 'D087', 'Proqramlaşdırmanın əsasları-1', FALSE, 36, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (141, 'D088', 'Psixologiyada tədqiqat metodları', FALSE, 123, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (142, 'D089', 'Psixologiyanın əsasları', FALSE, 106, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (143, 'D090', 'Psixoloji qiymətləndirmə', FALSE, 52, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (144, 'D091', 'Psixopatologiya', FALSE, 52, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (145, 'D092', 'Qafqaz tarixi', FALSE, 30, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (146, 'D093', 'Qarabağ tarixi', FALSE, 85, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (147, 'D094', 'Qeyri-üzvi kimya', FALSE, 31, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (148, 'D095', 'Qədim dünya tarixi', FALSE, 85, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (149, 'D096', 'Riyazi analiz', FALSE, 89, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (150, 'D097', 'Riyazi analiz-1', FALSE, 89, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (151, 'D098', 'Riyazi analiz-2', FALSE, 7, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (152, 'D099', 'Riyazi analiz-3', FALSE, 7, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (153, 'D099', 'Riyazi analiz-3', FALSE, 89, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (154, 'D100', 'Riyazi məntiq', FALSE, 130, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (155, 'D101', 'Riyaziyyat', FALSE, 130, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (156, 'D102', 'Rəqəmsal məntiqi sxemlər', FALSE, 132, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (157, 'D103', 'Rəqəmsal pedaqogika və yardımçı tədris texnologiyaları', FALSE, 122, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (158, 'D104', 'Rəqəmsal siqnalların və təsvirlərin işlənməsi', FALSE, 11, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (159, 'D105', 'STEAM təhsilinə giriş', FALSE, 23, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (160, 'D106', 'Sağlamlıq imkanları məhdud şəxslərin təhsili', FALSE, 49, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (161, 'D107', 'Sensorlar və aktuatorlar', FALSE, 121, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (162, 'D108', 'Sinifin idarə olunması', FALSE, 13, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (163, 'D108', 'Sinifin idarə olunması', FALSE, 76, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (164, 'D109', 'Siqnallar və sistemlər', FALSE, 121, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (165, 'D110', 'Sitologiya', FALSE, 21, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (166, 'D111', 'Sivilizasiya tarixi-1', FALSE, 117, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (167, 'D112', 'Siyasi elmlərin əsasları', FALSE, 44, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (168, 'D113', 'Siyasi fikir tarixi', FALSE, 29, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (169, 'D113', 'Siyasi fikir tarixi', FALSE, 30, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (170, 'D114', 'Sosial elmlərdə riyaziyyat', FALSE, 130, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (171, 'D115', 'Sosial elmlərdə statistika-1', FALSE, 66, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (172, 'D116', 'Sosial elmlərdə tədqiqat metodları', FALSE, 44, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (173, 'D116', 'Sosial elmlərdə tədqiqat metodları', FALSE, 94, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (174, 'D117', 'Statika', FALSE, 102, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (175, 'D118', 'Sənaye robotları', FALSE, 41, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (176, 'D119', 'Tarixşünaslıq və mənbəşünaslıq', FALSE, 91, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (177, 'D120', 'Türk xalqlarının tarixi', FALSE, 134, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (178, 'D121', 'Tədris təcrübəsi', FALSE, 20, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (179, 'D121', 'Tədris təcrübəsi', FALSE, 34, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (180, 'D121', 'Tədris təcrübəsi', FALSE, 42, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (181, 'D121', 'Tədris təcrübəsi', FALSE, 62, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (182, 'D121', 'Tədris təcrübəsi', FALSE, 82, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (183, 'D121', 'Tədris təcrübəsi', FALSE, 104, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (184, 'D121', 'Tədris təcrübəsi', FALSE, 112, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (185, 'D122', 'Təhsildə müxtəliflik və inkluzivlik', FALSE, 27, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (186, 'D123', 'Təhsildə tədqiqat metodları', FALSE, 6, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (187, 'D123', 'Təhsildə tədqiqat metodları', FALSE, 24, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (188, 'D124', 'Təhsilə giriş', FALSE, 75, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (189, 'D124', 'Təhsilə giriş', FALSE, 131, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (190, 'D125', 'Tətbiqi riyaziyyat', FALSE, 7, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (191, 'D125', 'Tətbiqi riyaziyyat', FALSE, 82, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (192, 'D126', 'Uşaq inkişafı və təhsildə psixologiya', FALSE, 8, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (193, 'D127', 'Verilənlər bazasının idarəetmə sistemləri', FALSE, 11, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (194, 'D127', 'Verilənlər bazasının idarəetmə sistemləri', FALSE, 34, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (195, 'D127', 'Verilənlər bazasının idarəetmə sistemləri', FALSE, 92, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (196, 'D128', 'Verilənlərin strukturu və alqoritmlər-1', FALSE, 34, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (197, 'D129', 'Xarici siyasət təhlili', FALSE, 67, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (198, 'D130', 'Xətti cəbr və analitik həndəsə', FALSE, 62, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (199, 'D131', 'Xətti cəbr-2', FALSE, 127, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (200, 'D132', 'Yaradıcı yazı: bədii nəsr', FALSE, 83, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (201, 'D133', 'Yarımkeçiricilər fizikası', FALSE, 132, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (202, 'D134', 'Yazılı və şifahi tərcümə', FALSE, 133, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (203, 'D135', 'Öhdəliklər hüququ', FALSE, 73, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (204, 'D136', 'Öyrənmə psixologiyası', FALSE, 106, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (205, 'D137', 'Ümumi biologiya-1', FALSE, 124, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (206, 'D138', 'Ümumpsixoloji praktikum-1', FALSE, 106, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (207, 'D139', 'Üslubiyyat və natiqlik', FALSE, 46, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (208, 'D140', 'Üslubiyyata giriş', FALSE, 38, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (209, 'D141', 'İbtidai siniflərdə oxu və yazının tədrisi metodikası', FALSE, 84, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (210, 'D142', 'İbtidai siniflərdə riyaziyyatın tədrisi metodikası', FALSE, 33, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (211, 'D143', 'İbtidai siniflərdə təbiət elmlərinin tədrisi metodikası', FALSE, 128, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (212, 'D144', 'İctimai çıxış', FALSE, 38, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (213, 'D144', 'İctimai çıxış', FALSE, 71, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (214, 'D145', 'İlkin tibbi yardım', FALSE, 128, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (215, 'D146', 'İnformasiya və kommunikasiya texnologiyaları', FALSE, 2, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (216, 'D146', 'İnformasiya və kommunikasiya texnologiyaları', FALSE, 43, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (217, 'D146', 'İnformasiya və kommunikasiya texnologiyaları', FALSE, 92, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (218, 'D146', 'İnformasiya və kommunikasiya texnologiyaları', FALSE, 93, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (219, 'D147', 'İngilis dilinin fonetikası və fonologiyası', FALSE, 111, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (220, 'D148', 'İnkişaf psixologiyası', FALSE, 8, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (221, 'D149', 'İnsan coğrafiyası', FALSE, 86, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (222, 'D150', 'İnsan hüquqları', FALSE, 48, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (223, 'D151', 'İntensiv ingilis dili', FALSE, 19, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (224, 'D151', 'İntensiv ingilis dili', FALSE, 70, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (225, 'D151', 'İntensiv ingilis dili', FALSE, 78, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (226, 'D151', 'İntensiv ingilis dili', FALSE, 81, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (227, 'D151', 'İntensiv ingilis dili', FALSE, 98, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (228, 'D151', 'İntensiv ingilis dili', FALSE, 120, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (229, 'D152', 'İntensiv ingilis dili-1', FALSE, 3, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (230, 'D152', 'İntensiv ingilis dili-1', FALSE, 5, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (231, 'D152', 'İntensiv ingilis dili-1', FALSE, 9, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (232, 'D152', 'İntensiv ingilis dili-1', FALSE, 16, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (233, 'D152', 'İntensiv ingilis dili-1', FALSE, 28, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (234, 'D152', 'İntensiv ingilis dili-1', FALSE, 45, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (235, 'D152', 'İntensiv ingilis dili-1', FALSE, 53, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (236, 'D152', 'İntensiv ingilis dili-1', FALSE, 54, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (237, 'D152', 'İntensiv ingilis dili-1', FALSE, 55, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (238, 'D152', 'İntensiv ingilis dili-1', FALSE, 57, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (239, 'D152', 'İntensiv ingilis dili-1', FALSE, 61, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (240, 'D152', 'İntensiv ingilis dili-1', FALSE, 63, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (241, 'D152', 'İntensiv ingilis dili-1', FALSE, 64, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (242, 'D152', 'İntensiv ingilis dili-1', FALSE, 77, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (243, 'D152', 'İntensiv ingilis dili-1', FALSE, 88, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (244, 'D152', 'İntensiv ingilis dili-1', FALSE, 90, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (245, 'D152', 'İntensiv ingilis dili-1', FALSE, 95, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (246, 'D152', 'İntensiv ingilis dili-1', FALSE, 96, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (247, 'D152', 'İntensiv ingilis dili-1', FALSE, 109, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (248, 'D152', 'İntensiv ingilis dili-1', FALSE, 110, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (249, 'D152', 'İntensiv ingilis dili-1', FALSE, 113, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (250, 'D152', 'İntensiv ingilis dili-1', FALSE, 114, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (251, 'D152', 'İntensiv ingilis dili-1', FALSE, 115, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (252, 'D153', 'İnşaat materialları', FALSE, 104, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (253, 'D154', 'İnşaat mexanikası-1', FALSE, 104, 1, '#064e3b');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (254, 'D155', 'İqtisadiyyat', FALSE, 103, 1, '#059669');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (255, 'D156', 'İqtisadiyyatın əsasları', FALSE, 12, 1, '#10b981');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (256, 'D156', 'İqtisadiyyatın əsasları', FALSE, 103, 1, '#34d399');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (257, 'D157', 'İstehsal və paylama loqistikası', FALSE, 42, 1, '#065f46');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (258, 'D158', 'Şəxsiyyət psixologiyası', FALSE, 106, 1, '#047857');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (259, 'D159', 'Əmək hüququ', FALSE, 79, 1, '#0f8f5f');
INSERT INTO course (id, code, name, is_lab, teacher_id, university_id, color) VALUES (260, 'D160', 'Əqli mülkiyyət hüququ', FALSE, 50, 1, '#064e3b');

INSERT INTO system_settings (id, is_timetable_published, is_exam_published) VALUES (1, FALSE, FALSE);

INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (2, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (2, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (3, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (3, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (4, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (5, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (6, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (7, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (8, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (8, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (9, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (10, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (11, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (12, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (13, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (14, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (15, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (16, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (16, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (17, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (18, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (19, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (20, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (21, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (22, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (22, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (23, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (24, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (25, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (25, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (26, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (27, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (28, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (29, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (30, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (31, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (32, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (32, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (33, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (34, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (35, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (35, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (36, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (37, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (38, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (39, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (40, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (40, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (41, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (42, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (43, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (43, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (44, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (45, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (45, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (46, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (46, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (47, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (48, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (49, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (50, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (51, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (52, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (53, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (53, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (54, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (55, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (56, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (57, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (57, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (57, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (58, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (59, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (60, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (61, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (61, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (62, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (62, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (63, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (63, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (64, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (65, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (66, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (67, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (68, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (68, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (69, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (70, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (71, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (72, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (73, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (74, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (75, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (76, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (77, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (78, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (79, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (80, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (81, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (82, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (83, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (84, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (85, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (85, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (85, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (86, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (87, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (88, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (88, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (89, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (89, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (90, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (91, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (91, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (92, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (92, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (93, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (93, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (94, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (95, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (96, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (97, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (98, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (98, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (99, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (100, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (101, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (102, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (103, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (104, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (105, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (106, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (107, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (108, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (109, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (109, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (110, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (111, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (112, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (113, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (114, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (115, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (115, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (116, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (117, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (118, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (119, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (120, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (121, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (122, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (123, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (124, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (125, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (126, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (127, 2);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (127, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (128, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (129, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (130, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (130, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (130, 4);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (131, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (132, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (133, 3);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (134, 1);
INSERT INTO teacher_faculty (teacher_id, faculty_id) VALUES (134, 3);

INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (1, 2, 139, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (2, 2, 215, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (3, 2, 215, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (4, 2, 215, 8, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (5, 2, 215, 11, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (6, 2, 215, 25, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (7, 3, 105, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (8, 3, 105, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (9, 3, 229, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (10, 4, 65, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (11, 4, 65, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (12, 4, 65, 44, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (13, 5, 230, NULL, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (14, 6, 186, 8, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (15, 6, 186, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (16, 7, 50, 13, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (17, 7, 151, 13, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (18, 7, 151, 16, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (19, 7, 151, 54, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (20, 7, 152, 64, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (21, 7, 190, 46, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (22, 7, 190, 67, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (23, 8, 46, 61, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (24, 8, 192, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (25, 8, 192, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (26, 8, 220, 62, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (27, 9, 106, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (28, 9, 231, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (29, 10, 107, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (30, 11, 41, 13, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (31, 11, 87, 32, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (32, 11, 87, 33, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (33, 11, 158, 53, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (34, 11, 193, 30, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (35, 12, 85, 70, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (36, 12, 85, 71, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (37, 12, 255, 39, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (38, 13, 34, 18, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (39, 13, 34, 19, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (40, 13, 162, 2, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (41, 13, 162, 18, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (42, 13, 162, 19, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (43, 14, 108, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (44, 15, 17, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (45, 15, 17, 44, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (46, 15, 25, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (47, 16, 109, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (48, 16, 232, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (49, 16, 232, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (50, 17, 110, 44, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (51, 18, 111, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (52, 19, 223, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (53, 20, 72, 34, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (54, 20, 75, 33, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (55, 20, 178, 13, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (56, 21, 165, 8, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (57, 22, 51, 10, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (58, 22, 69, 67, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (59, 23, 102, 7, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (60, 23, 159, 7, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (61, 23, 159, 10, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (62, 23, 159, 47, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (63, 23, 159, 48, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (64, 24, 187, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (65, 24, 187, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (66, 24, 187, 25, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (67, 24, 187, 55, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (68, 24, 187, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (69, 25, 18, 11, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (70, 25, 18, 25, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (71, 25, 27, 27, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (72, 26, 7, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (73, 27, 185, 1, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (74, 27, 185, 2, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (75, 27, 185, 17, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (76, 27, 185, 56, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (77, 27, 185, 57, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (78, 28, 233, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (79, 29, 8, 26, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (80, 29, 60, 26, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (81, 29, 168, 68, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (82, 29, 168, 69, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (83, 30, 145, 26, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (84, 30, 169, 26, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (85, 31, 147, 10, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (86, 32, 61, 10, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (87, 32, 61, 49, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (88, 32, 61, 50, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (89, 32, 61, 64, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (90, 32, 84, 55, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (91, 33, 210, 58, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (92, 33, 210, 59, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (93, 34, 179, 34, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (94, 34, 194, 31, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (95, 34, 194, 53, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (96, 34, 196, 34, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (97, 35, 12, 11, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (98, 35, 12, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (99, 35, 12, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (100, 35, 12, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (101, 36, 140, 14, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (102, 36, 140, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (103, 37, 112, 65, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (104, 38, 89, 17, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (105, 38, 208, 18, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (106, 38, 208, 19, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (107, 38, 212, 3, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (108, 38, 212, 4, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (109, 38, 212, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (110, 39, 113, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (111, 40, 114, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (112, 40, 114, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (113, 41, 76, 30, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (114, 41, 76, 31, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (115, 41, 76, 32, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (116, 41, 175, 53, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (117, 42, 6, 45, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (118, 42, 80, 46, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (119, 42, 96, 46, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (120, 42, 180, 46, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (121, 42, 257, 45, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (122, 43, 95, 46, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (123, 43, 97, 45, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (124, 43, 99, 45, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (125, 43, 216, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (126, 44, 167, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (127, 44, 167, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (128, 44, 172, 27, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (129, 45, 115, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (130, 45, 234, NULL, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (131, 45, 234, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (132, 46, 13, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (133, 46, 13, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (134, 46, 78, 3, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (135, 46, 78, 4, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (136, 46, 207, 1, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (137, 46, 207, 2, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (138, 47, 66, 24, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (139, 48, 31, 37, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (140, 48, 31, 38, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (141, 48, 222, 37, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (142, 48, 222, 38, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (143, 49, 101, 56, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (144, 49, 101, 57, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (145, 49, 160, 17, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (146, 50, 64, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (147, 50, 64, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (148, 50, 64, 44, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (149, 50, 71, 36, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (150, 50, 260, 36, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (151, 51, 33, 7, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (152, 52, 52, 61, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (153, 52, 143, 61, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (154, 52, 144, 61, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (155, 53, 116, 12, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (156, 53, 116, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (157, 53, 235, 12, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (158, 54, 236, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (159, 55, 117, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (160, 55, 237, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (161, 55, 237, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (162, 56, 54, 31, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (163, 56, 54, 33, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (164, 57, 118, 9, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (165, 57, 238, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (166, 57, 238, 44, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (167, 58, 83, 53, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (168, 58, 98, 45, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (169, 59, 1, 3, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (170, 59, 1, 4, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (171, 59, 14, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (172, 59, 14, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (173, 59, 14, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (174, 59, 14, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (175, 60, 92, 37, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (176, 60, 92, 38, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (177, 61, 119, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (178, 61, 239, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (179, 61, 239, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (180, 62, 39, 64, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (181, 62, 39, 65, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (182, 62, 59, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (183, 62, 59, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (184, 62, 181, 64, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (185, 62, 198, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (186, 62, 198, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (187, 63, 120, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (188, 63, 240, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (189, 63, 240, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (190, 64, 121, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (191, 64, 241, 11, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (192, 64, 241, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (193, 65, 47, 56, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (194, 65, 47, 57, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (195, 66, 171, 62, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (196, 67, 40, 68, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (197, 67, 40, 69, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (198, 67, 197, 68, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (199, 67, 197, 69, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (200, 68, 19, 9, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (201, 68, 19, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (202, 68, 23, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (203, 69, 94, 56, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (204, 69, 94, 57, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (205, 70, 224, 14, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (206, 71, 79, 17, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (207, 71, 213, 20, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (208, 71, 213, 21, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (209, 71, 213, 24, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (210, 72, 36, 39, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (211, 72, 36, 40, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (212, 72, 36, 41, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (213, 72, 37, 37, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (214, 72, 37, 38, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (215, 73, 203, 39, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (216, 73, 203, 40, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (217, 73, 203, 41, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (218, 74, 122, 14, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (219, 75, 188, 8, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (220, 75, 188, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (221, 75, 188, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (222, 76, 163, 1, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (223, 76, 163, 47, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (224, 76, 163, 48, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (225, 76, 163, 56, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (226, 76, 163, 57, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (227, 77, 123, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (228, 77, 242, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (229, 78, 225, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (230, 79, 259, 37, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (231, 79, 259, 38, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (232, 80, 67, NULL, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (233, 81, 226, 65, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (234, 82, 3, 30, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (235, 82, 3, 31, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (236, 82, 3, 33, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (237, 82, 182, 64, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (238, 82, 191, 34, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (239, 83, 200, 1, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (240, 83, 200, 2, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (241, 84, 28, 3, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (242, 84, 28, 4, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (243, 84, 28, 58, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (244, 84, 28, 59, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (245, 84, 209, 58, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (246, 84, 209, 59, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (247, 85, 20, 12, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (248, 85, 146, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (249, 85, 148, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (250, 86, 49, 24, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (251, 86, 221, 24, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (252, 87, 124, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (253, 88, 125, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (254, 88, 243, 22, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (255, 88, 243, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (256, 89, 149, 55, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (257, 89, 150, 14, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (258, 89, 150, 49, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (259, 89, 150, 50, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (260, 89, 153, 47, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (261, 89, 153, 48, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (262, 90, 126, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (263, 90, 244, 8, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (264, 90, 244, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (265, 91, 21, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (266, 91, 26, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (267, 91, 93, 27, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (268, 91, 176, 29, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (269, 92, 88, 30, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (270, 92, 88, 31, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (271, 92, 138, 54, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (272, 92, 195, 32, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (273, 92, 195, 33, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (274, 92, 217, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (275, 92, 217, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (276, 93, 4, 32, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (277, 93, 73, 34, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (278, 93, 218, 13, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (279, 93, 218, 16, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (280, 93, 218, 54, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (281, 93, 218, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (282, 94, 45, 68, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (283, 94, 45, 69, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (284, 94, 173, 39, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (285, 94, 173, 40, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (286, 94, 173, 41, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (287, 94, 173, 70, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (288, 94, 173, 71, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (289, 95, 245, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (290, 96, 127, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (291, 96, 246, 11, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (292, 96, 246, 23, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (293, 97, 91, 39, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (294, 97, 91, 40, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (295, 97, 91, 41, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (296, 98, 128, NULL, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (297, 98, 227, 35, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (298, 99, 129, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (299, 100, 29, 68, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (300, 100, 29, 69, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (301, 101, 9, 36, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (302, 102, 63, 66, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (303, 102, 81, 66, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (304, 102, 174, 67, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (305, 103, 254, 41, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (306, 103, 256, 27, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (307, 103, 256, 40, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (308, 103, 256, 41, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (309, 104, 90, 66, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (310, 104, 183, 67, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (311, 104, 252, 66, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (312, 104, 253, 66, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (313, 105, 15, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (314, 105, 15, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (315, 106, 142, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (316, 106, 204, 62, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (317, 106, 206, 61, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (318, 106, 258, 62, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (319, 107, 2, 20, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (320, 107, 2, 21, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (321, 107, 42, 18, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (322, 107, 42, 19, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (323, 108, 130, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (324, 109, 131, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (325, 109, 247, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (326, 109, 247, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (327, 110, 132, 28, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (328, 110, 248, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (329, 111, 43, 20, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (330, 111, 43, 21, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (331, 111, 103, 49, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (332, 111, 103, 50, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (333, 111, 219, 20, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (334, 111, 219, 21, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (335, 112, 48, 16, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (336, 112, 55, 31, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (337, 112, 55, 32, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (338, 112, 55, 33, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (339, 112, 57, 15, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (340, 112, 82, 16, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (341, 112, 82, 67, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (342, 112, 184, 16, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (343, 112, 184, 54, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (344, 113, 133, 60, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (345, 113, 249, 25, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (346, 113, 249, 52, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (347, 113, 249, 55, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (348, 114, 134, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (349, 114, 250, 8, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (350, 114, 250, 51, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (351, 115, 135, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (352, 115, 251, 9, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (353, 115, 251, 42, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (354, 115, 251, 63, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (355, 116, 44, 3, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (356, 116, 44, 4, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (357, 116, 62, 5, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (358, 116, 62, 6, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (359, 117, 10, 26, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (360, 117, 68, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (361, 117, 68, 73, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (362, 117, 166, 27, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (363, 118, 136, 72, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (364, 119, 16, NULL, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (365, 120, 228, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (366, 121, 53, 15, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (367, 121, 161, 53, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (368, 121, 164, 15, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (369, 122, 74, 49, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (370, 122, 74, 50, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (371, 122, 157, 1, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (372, 122, 157, 2, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (373, 122, 157, 47, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (374, 122, 157, 48, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (375, 123, 141, 62, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (376, 124, 205, 9, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (377, 125, 30, 70, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (378, 125, 30, 71, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (379, 125, 86, 70, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (380, 125, 86, 71, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (381, 126, 70, 9, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (382, 126, 70, 12, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (383, 127, 5, 49, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (384, 127, 5, 50, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (385, 127, 35, 12, 2);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (386, 127, 38, 24, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (387, 127, 199, 47, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (388, 127, 199, 48, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (389, 128, 100, 7, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (390, 128, 211, 58, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (391, 128, 211, 59, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (392, 128, 214, 17, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (393, 129, 137, 43, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (394, 130, 32, 7, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (395, 130, 154, 64, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (396, 130, 154, 65, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (397, 130, 155, 10, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (398, 130, 155, 11, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (399, 130, 170, 70, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (400, 130, 170, 71, 4);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (401, 131, 11, 17, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (402, 131, 189, 25, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (403, 131, 189, 55, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (404, 132, 56, 30, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (405, 132, 58, 54, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (406, 132, 156, 15, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (407, 132, 201, 15, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (408, 133, 77, 18, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (409, 133, 77, 19, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (410, 133, 104, 58, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (411, 133, 104, 59, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (412, 133, 202, 20, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (413, 133, 202, 21, 3);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (414, 134, 22, 14, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (415, 134, 22, 65, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (416, 134, 22, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (417, 134, 24, 14, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (418, 134, 24, 65, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (419, 134, 24, 74, 1);
INSERT INTO teaching_assignment (id, teacher_id, course_id, group_id, faculty_id) VALUES (420, 134, 177, 29, 3);

COMMIT;

SELECT setval(pg_get_serial_sequence('university','id'), (SELECT MAX(id) FROM university));
SELECT setval(pg_get_serial_sequence('faculty','id'), (SELECT MAX(id) FROM faculty));
SELECT setval(pg_get_serial_sequence('major','id'), (SELECT MAX(id) FROM major));
SELECT setval(pg_get_serial_sequence('"group"','id'), (SELECT MAX(id) FROM "group"));
SELECT setval(pg_get_serial_sequence('"user"','id'), (SELECT MAX(id) FROM "user"));
SELECT setval(pg_get_serial_sequence('course','id'), (SELECT MAX(id) FROM course));
SELECT setval(pg_get_serial_sequence('system_settings','id'), (SELECT MAX(id) FROM system_settings));
SELECT setval(pg_get_serial_sequence('teaching_assignment','id'), (SELECT MAX(id) FROM teaching_assignment));
