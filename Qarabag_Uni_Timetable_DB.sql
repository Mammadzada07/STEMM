-- Ağıllı Dərs Cədvəli Sistemi üçün SQL Verilənlər Bazası (Relasiyalı Struktur)
-- Dialekt: PostgreSQL / MySQL / SQLite / SQL Server üçün uyğundur

-- 1. Müəllimlər Cədvəli
CREATE TABLE Teachers (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    max_hours INT
);

-- 2. Fənlər Cədvəli
CREATE TABLE Courses (
    id INT PRIMARY KEY,
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    credits INT,
    lecture_hours INT,
    lab_hours INT
);

-- 3. Otaqlar Cədvəli
CREATE TABLE Rooms (
    id INT PRIMARY KEY,
    room_number VARCHAR(20) UNIQUE NOT NULL,
    room_type VARCHAR(50),
    capacity INT
);

-- 4. Qruplar Cədvəli
CREATE TABLE Groups (
    id INT PRIMARY KEY,
    group_number VARCHAR(20) UNIQUE NOT NULL,
    major VARCHAR(100),
    student_count INT,
    shift VARCHAR(50)
);

-- 5. Cədvəl (Timetable) Cədvəli - Relasiyalı əlaqələr (Foreign Keys) ilə
CREATE TABLE Timetable (
    id INT PRIMARY KEY,
    group_id INT,
    course_id INT,
    teacher_id INT,
    room_id INT,
    day_of_week VARCHAR(20),
    start_time TIME,
    end_time TIME,
    class_type VARCHAR(50),
    FOREIGN KEY (group_id) REFERENCES Groups(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES Courses(id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id) REFERENCES Teachers(id) ON DELETE CASCADE,
    FOREIGN KEY (room_id) REFERENCES Rooms(id) ON DELETE CASCADE
);

-- --------------------------------------------------------
-- DATANIN DAXİL EDİLMƏSİ (DML - INSERT INTO)
-- --------------------------------------------------------

INSERT INTO Teachers (id, name, department, max_hours) VALUES
(1, 'Əli Həsənov', 'Kompüter Elmləri', 16),
(2, 'Vəfa Rüstəmova', 'Riyaziyyat', 20),
(3, 'Rəşad Əliyev', 'İnformasiya Texnologiyaları', 18),
(4, 'Samirə Quliyeva', 'Proqram Mühəndisliyi', 16),
(5, 'Tural Məmmədov', 'Kompüter Mühəndisliyi', 20);

INSERT INTO Courses (id, code, name, credits, lecture_hours, lab_hours) VALUES
(1, 'CE301', 'Əməliyyat Sistemləri', 6, 2, 2),
(2, 'CE205', 'Məlumat Strukturları və Alqoritmlər', 6, 2, 2),
(3, 'MATH201', 'Diskret Riyaziyyat', 5, 2, 1),
(4, 'CE401', 'Kompüter Qrafikası', 5, 2, 2),
(5, 'CS305', 'Relasiyalı Verilənlər Bazası', 6, 2, 2);

INSERT INTO Rooms (id, room_number, room_type, capacity) VALUES
(1, '301', 'Mühazirə', 60),
(2, '305', 'Laboratoriya', 30),
(3, '412', 'Seminar', 25),
(4, '415', 'Laboratoriya', 25),
(5, '202', 'Mühazirə', 100);

INSERT INTO Groups (id, group_number, major, student_count, shift) VALUES
(1, 'CE-261', 'Kompüter Mühəndisliyi', 24, 'Səhər'),
(2, 'CE-262', 'Kompüter Mühəndisliyi', 22, 'Səhər'),
(3, 'CS-251', 'Kompüter Elmləri', 28, 'Günorta'),
(4, 'IT-271', 'İnformasiya Texnologiyaları', 25, 'Səhər');

INSERT INTO Timetable (id, group_id, course_id, teacher_id, room_id, day_of_week, start_time, end_time, class_type) VALUES
(1, 1, 1, 1, 1, 'Bazar ertəsi', '09:00:00', '10:30:00', 'Mühazirə'),
(2, 1, 3, 2, 3, 'Bazar ertəsi', '10:45:00', '12:15:00', 'Seminar'),
(3, 1, 2, 3, 1, 'Çərşənbə axşamı', '09:00:00', '10:30:00', 'Mühazirə'),
(4, 1, 1, 1, 4, 'Çərşənbə axşamı', '10:45:00', '12:15:00', 'Laboratoriya'),
(5, 1, 4, 4, 2, 'Çərşənbə', '09:00:00', '10:30:00', 'Laboratoriya');
