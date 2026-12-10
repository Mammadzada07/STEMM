/* ═══════════════════════════════════════════════════════════════════
   stEMM — Smart University Timetable & Academic Portal
   Global Internationalization (EN / AZ) & Interactive Client Logic
   ═══════════════════════════════════════════════════════════════════ */

const translations = {
    en: {
        // Navigation & Global Shell
        nav_dashboard: 'Dashboard',
        nav_courses: 'Subjects',
        nav_grades: 'Grades',
        nav_profile: 'Profile',
        nav_my_classes: 'My Classes',
        nav_grade_management: 'Grade Management',
        nav_admin_dashboard: 'Admin Dashboard',
        nav_smart_timetable: 'Smart Timetable',
        nav_smart_exams: 'Smart Exam Schedule',
        nav_exams: 'Exam Schedule',
        nav_students: 'Students',
        nav_teachers: 'Teachers',
        nav_rooms: 'Rooms',
        nav_groups: 'Groups',
        nav_generated_timetable: 'Generated Timetable',
        nav_settings: 'Settings',
        my_timetable: 'My Timetable',
        my_schedule: 'My Schedule',
        karabakh_uni: 'EMM',
        smart_timetable: 'Smart Timetable',
        footer_text: 'EMM VSA',
        logout: 'Logout',

        // Login, Forgot Password & Reset Password
        login_hero_desc: 'A streamlined academic scheduling and examination management platform for modern universities.',
        feature_conflict_free: 'Conflict-free class and exam schedules',
        feature_multi_role: 'Student, Teacher, and Admin portals',
        feature_excel_bulk: 'Excel import and export support',
        feature_bilingual: 'Bilingual interface (EN / AZ)',
        welcome: 'Welcome Back',
        sign_in_hint: 'Sign in to your university account',
        email_label: 'University Email',
        email_placeholder: 'e.g. user@karabakh.edu.az',
        password_label: 'Password',
        sign_in_btn: 'Sign In',
        password_reset_btn: 'Password Reset',
        forgot_password: 'Forgot password?',
        predefined_roles: 'Predefined Roles',
        default_pw_label: 'Default PW',
        role_student: 'Student',
        role_teacher: 'Teacher',
        role_admin: 'Admin',
        demo_acc: 'Demo Accounts',

        account_recovery: 'Account Recovery',
        recovery_hero_desc: "Reset your university account password securely using a recovery token or restore your role's default password.",
        recovery_feat_token: 'Instant token-based password reset',
        recovery_feat_default: 'One-click restore to role default password',
        recovery_feat_roles: 'Supports Student, Teacher & Admin accounts',
        forgot_pw_title: 'Password Reset',
        forgot_pw_subtitle: 'Enter your university email to reset your password',
        recovery_link_ready: 'Recovery Link Ready',
        continue_set_password: 'Continue to Set New Password',
        send_reset_link: 'Reset with Custom Password',
        instant_reset_default: 'Instant Reset to Default',
        quick_select_account: 'Quick Select Account:',
        back_to_login: 'Back to Sign In',

        reset_pw_title: 'Set New Password',
        reset_pw_hero_desc: 'Choose a strong new password for your account or reset directly to the predefined role default.',
        reset_pw_subtitle: 'Choose a new password for your account',
        new_password_label: 'New Password',
        new_pw_placeholder: 'At least 8 chars (A-Z, a-z, 0-9, symbol)',
        confirm_password_label: 'Confirm New Password',
        confirm_pw_placeholder: 'Repeat your new password',
        update_password_btn: 'Update Password',
        reset_to_default_btn: 'Reset to Default',

        // Dashboards
        admin_dashboard_title: 'University Administration',
        system_status: 'System Status',
        open_builder: 'Open Timetable Builder',
        total_students: 'Total Students',
        total_teachers: 'Total Teachers',
        scheduled_exams: 'Scheduled Exams',
        conflicts: 'Conflicts',
        quick_actions: 'Quick Actions',
        generate_timetable: 'Smart Timetable Builder',
        manage_students: 'Manage Students',
        manage_teachers: 'Manage Teachers',
        manage_courses: 'Manage Subjects',
        manage_rooms: 'Manage Rooms',
        pw_reset_and_settings: 'Password Reset & Settings',
        recent_entries: 'Recently Generated Entries',
        recent_announcements: 'Recent Announcements',
        no_announcements: 'No announcements yet.',
        extra_lesson_notifications: 'Extra Lesson Notifications',
        no_extra_lesson_notifications: 'No extra lesson notifications yet.',
        student_dashboard_title: 'Student Dashboard',
        teacher_dashboard_title: 'Teacher Dashboard',
        welcome_back: 'Welcome back',
        year_prefix: 'Year',
        current_semester: 'Current Semester',
        student_tt_card_desc: 'View your full weekly class schedule on the dedicated timetable page.',
        view_my_timetable: 'View My Timetable',
        student_exam_card_desc: 'Check upcoming exam dates, time slots, rooms, and assigned invigilators.',
        view_exam_schedule: 'View Exam Schedule',
        assigned_classes: 'Assigned Classes',
        weekly_hours: 'Weekly Hours',
        pending_grades: 'Pending Grades',
        teaching_schedule: 'Teaching Schedule',
        teaching_schedule_not_published: 'The teaching schedule has not been published yet. Please check back later.',
        no_classes_scheduled_you: 'No classes have been scheduled for you yet.',

        // Common Table Headers & Labels
        day: 'Day',
        date: 'Date',
        date_and_day: 'Date & Day',
        time: 'Time',
        start_time: 'Start Time',
        end_time: 'End Time',
        course: 'Subject',
        teacher: 'Teacher',
        instructor: 'Instructor',
        room: 'Room',
        group: 'Group',
        type: 'Type',
        status: 'Status',
        mode: 'Mode',
        actions: 'Actions',
        message: 'Message',
        avatar: 'Avatar',
        name: 'Name',
        email: 'Email',
        department: 'Department',
        year: 'Year',
        color: 'Color',
        code: 'Code',
        course_code: 'Subject Code',
        course_name: 'Subject Name',
        credits: 'Credits',
        assigned_teacher: 'Assigned Teacher',
        assigned_courses: 'Assigned Subjects',
        room_name: 'Room Name',
        capacity: 'Capacity',
        room_type: 'Room Type',
        group_name: 'Group Name',
        group_size: 'Group Size',
        student_group: 'Student Group',
        student: 'Student',
        grade: 'Grade',
        attendance: 'Attendance',
        to_word: 'to',
        save: 'Save',
        cancel: 'Cancel',

        // Smart Exam Schedule & Portal
        smart_exam_title: 'Smart Exam Schedule',
        smart_exam_subtitle: 'Combine manual date/time pinning with intelligent constraint-based auto-generation for conflict-free university exams.',
        published: 'Published',
        draft: 'Draft',
        export_excel: 'Export Excel',
        download_excel: 'Download Excel',
        unpublish_exams: 'Unpublish Exams',
        publish_to_portals: 'Publish to Portals',
        clear_all: 'Clear All',
        total_scheduled_exams: 'Total Scheduled Exams',
        manual_mode_entries: 'Manual Mode Entries',
        smart_auto_generated: 'Smart Auto-Generated',
        active_exam_days: 'Active Exam Days',
        exam_control_center: 'Exam Schedule Control Center',
        smart_mode_tab: 'Smart Mode (Auto-Generate)',
        manual_mode_tab: 'Manual Mode (Add / Adjust Exam)',
        smart_generator_heading: 'Intelligent Constraint-Based Exam Generator',
        smart_generator_desc: 'Automatically assigns dates, times, rooms, and invigilators with zero group/room/teacher clashes and optimal rest days between exams.',
        clear_smart_only: 'Clear Smart Only (Keep Manual)',
        exam_start_date: 'Exam Period Start Date',
        exam_end_date: 'Exam Period End Date',
        exam_type: 'Exam Type',
        exam_duration: 'Exam Duration',
        min_days_gap: 'Min Days Gap (Per Group)',
        max_exams_per_day: 'Max Exams / Day (Per Group)',
        daily_exam_slots: 'Daily Exam Slots:',
        preserve_manual_exams: 'Preserve Manual Exams (Hybrid Mode)',
        include_saturdays: 'Include Saturdays',
        auto_generate_exams_btn: 'Auto-Generate Smart Exam Schedule',
        uses_active_data_hint: 'Uses active subjects, student groups, room capacities, and teacher assignments.',
        manual_exam_heading: 'Manual Exam Input & Adjustment',
        manual_exam_desc: 'Pin a specific exam date, time, room, and invigilator—or click "Adjust" on any scheduled exam below to modify it.',
        new_manual_entry: 'New Manual Entry',
        select_course_preset: 'Select Subject (Optional Preset)',
        custom_select_course: '-- Custom / Select Subject --',
        select_or_type: '-- Select or type below --',
        exam_room: 'Exam Room',
        select_room: '-- Select Room --',
        invigilator_teacher: 'Invigilator / Teacher',
        select_teacher: '-- Select Teacher --',
        teacher_invigilator_name: 'Teacher / Invigilator Name',
        exam_date: 'Exam Date',
        notes_instructions: 'Notes / Instructions',
        notes_placeholder: 'Optional instructions (e.g. Bring student ID, closed book)',
        force_save_override: 'Force Save / Override Conflict Check (allow overlapping room or group if intentional)',
        save_manual_exam: 'Save Manual Exam',
        update_exam_entry: 'Update Exam Entry',
        table_view: 'Table View',
        day_timeline: 'Day-by-Day Timeline',
        search_course_teacher: 'Search Subject / Teacher',
        exam_search_placeholder: 'Filter by code, subject, teacher...',
        scheduling_mode: 'Scheduling Mode',
        all_modes_hybrid: 'All Modes (Hybrid)',
        manual_mode_only: 'Manual Mode Only',
        smart_mode_only: 'Smart Auto-Generated Only',
        manual_badge: 'Manual',
        smart_badge: 'Smart',
        adjust: 'Adjust',
        adjust_date_time: 'Adjust Date/Time',
        no_exams_scheduled: 'No Exams Scheduled Yet',
        no_exams_scheduled_hint: 'Use Smart Mode above to automatically generate a conflict-free exam schedule across your chosen date range, or switch to Manual Mode to add individual exams.',
        exams_title: 'Exam Schedule',
        my_exam_schedule: 'My Exam Schedule',
        faculty_exam_schedule: 'Faculty Exam & Invigilation Schedule',
        exams_portal_subtitle: 'View your upcoming midterm, final, and practical exam dates, rooms, and time slots.',
        my_exams: 'My Exams',
        all_university_exams: 'All University Exams',
        exam_not_published_title: 'Exam Schedule Not Yet Published',
        exam_not_published_desc: 'The university administration is currently finalizing the exam dates and room assignments. Please check back soon.',
        search_course_room_placeholder: 'Search subject or room...',
        all_groups: 'All Groups',
        no_exams_portal_desc: 'No exam sessions have been scheduled for your subjects/group yet.',

        // Smart Timetable Builder & Master Timetable
        builder_title: 'Smart Timetable Builder',
        builder_desc: 'Generate optimized, conflict-free academic schedules using heuristic algorithms.',
        excel_builder_subtitle: 'Upload academic Excel data and generate an optimized conflict-free weekly timetable.',
        download_excel_template: 'Download Excel Template',
        send_to_teachers_students: 'Send to Teachers and Students',
        upload_excel_data: 'Upload Excel Data',
        drag_drop_excel: 'Drag and drop your Excel file here',
        click_to_browse_excel: 'or click to browse academic scheduling data',
        last_upload_label: 'Last upload:',
        use_this_file: 'Use This File',
        analyze_excel: 'Analyze Excel',
        parsed_data_summary: 'Parsed Data Summary',
        analysis_complete: 'Analysis Complete',
        generation_controls: 'Generation Controls',
        generate_optimal_timetable: 'Generate Optimal Timetable',
        export_timetable: 'Export Timetable',
        clear_results: 'Clear Results',
        analyzing_and_optimizing: 'Analyzing Excel data and optimizing timetable...',
        weekly_grid: 'Weekly Grid',
        send_timetable_to_teachers_students: 'Send Timetable to Teachers and Students',
        send_timetable_hint: 'Teachers will see only their own class hours. Students will see the weekly schedule for their group.',
        conflict_report: 'Conflict Report',
        latest_generated_timetable: 'Latest Generated Timetable',
        export_btn: 'Export',
        send_btn: 'Send',
        complete_timetable: 'Complete Master Timetable',
        total_classes: 'Total Classes',

        // Subjects, Subject Details & Grades
        search_placeholder: 'Search subjects by code or name...',
        all_semesters: 'All Semesters',
        lab_required: 'Lab Required',
        laboratory: 'Laboratory',
        lecture: 'Lecture',
        enrolled: 'Enrolled',
        available: 'Available',
        my_course: 'My Subject',
        active_status: 'Active',
        view_details: 'View Details',
        course_details: 'Subject Details',
        back_to_courses: 'Back to Subjects',
        your_grade: 'Your Grade',
        my_class_sessions: 'My Class Sessions',
        no_sessions_group: 'No sessions scheduled for your group in this subject yet.',
        your_performance: 'Your Performance',
        current_grade: 'Current Grade',
        excellent: 'Excellent',
        good: 'Good',
        average: 'Average',
        needs_improvement: 'Needs Improvement',
        satisfactory: 'Satisfactory',
        at_risk: 'At Risk',
        enrollment_status: 'Enrollment status',
        not_enrolled_course: 'You are not enrolled in this subject.',
        full_schedule: 'Full Schedule',
        no_sessions_yet: 'No sessions scheduled yet.',
        course_materials: 'Subject Materials',
        add_material: 'Add Material',
        material_title: 'Material Title',
        file_type: 'File Type',
        url_or_path: 'URL or File Path',
        upload_material: 'Upload Material',
        no_materials_uploaded: 'No subject materials have been uploaded yet.',
        course_info: 'Subject Info',
        your_group: 'Your Group',
        instructor_not_assigned: 'Instructor not yet assigned.',
        academic_perf: 'Academic Performance Overview',
        pending: 'Pending',
        passed: 'Passed',
        failed: 'Failed',
        in_progress: 'In Progress',
        no_grade_data: 'No grade data available.',

        // Timetables & Extra Lesson Request
        tt_not_published_title: 'Timetable Not Published Yet',
        tt_not_published_desc: "The administration has not published the timetable yet. Please check back later — you'll be able to view your full weekly schedule here once it is released.",
        weekly_schedule: 'Weekly Schedule',
        classes_scheduled_week: 'class session(s) scheduled for your group this week',
        no_timetable: 'No timetable generated for your group yet.',
        extra_lesson_request: 'Extra Lesson Request',
        message_to_admin: 'Message to Admin',
        optional_note_admin: 'Optional note for the admin',
        find_available_rooms: 'Find Available Rooms',
        available_room: 'Available Room',
        notify_admin: 'Notify Admin',
        no_rooms_available: 'No rooms are available for the selected date and time.',
        recent_extra_lesson_notifications: 'Recent Extra Lesson Notifications',
        no_assigned_courses_extra: 'No assigned subjects are available for extra lesson requests.',
        schedule_not_published_title: 'Schedule Not Published Yet',
        schedule_not_published_desc: 'The administration has not published the timetable yet. Your full teaching schedule will be available here once it is released.',
        sessions_assigned_week: 'teaching session(s) assigned to you this week',

        // Admin Management & Settings
        enrolled_students: 'Enrolled Students',
        faculty_members: 'Faculty Members',
        academic_courses: 'Academic Subjects',
        campus_rooms: 'Campus Rooms',
        student_groups: 'Student Groups',
        filter_by_code: 'Filter by subject code',
        filter_by_subject: 'Filter by subject name',
        groups_taking_subject: 'Groups Taking This Subject',
        no_students_in_group_subject: 'No students found in this group for this subject.',
        no_scheduled_groups_subject: 'No scheduled or enrolled groups found for this subject.',
        sys_settings: 'University Settings',
        uni_name: 'University Name',
        domain: 'Domain',
        address: 'Address',
        founded: 'Founded Year',
        save_changes: 'Save Changes',
        sys_details: 'System Details',
        version: 'Version',
        database: 'Database',
        last_backup: 'Last Backup',
        reset_db: 'Reset Database',
        account: 'Account',
        personal_info: 'Personal Information',
        full_name: 'Full Name',
        email_addr: 'Email Address',
        university: 'University',
        security: 'Security & Password Reset',
        security_desc: 'Manage your account password or reset it to the predefined role default (123456789).',
        change_password: 'Change Password',
        current_password: 'Current Password',
        new_password: 'New Password',
        confirm_new_password: 'Confirm New Password',
        nav_manage_rooms: 'Manage Rooms',
        nav_manage_students: 'Manage Students',
        nav_manage_teachers: 'Manage Teachers',
        full_generated_timetable: 'Full Generated Timetable',
        complete_master_timetable: 'Complete Master Timetable',
        students: 'Students',
        teachers: 'Teachers',
        filter_by_room_name: 'Filter by room name',
        filter_by_student_name: 'Filter by student name',
        filter_by_teacher_name: 'Filter by teacher name',
        filter_by_department: 'Filter by department',
        filter_by_year: 'Filter by year',
        filter_by_faculty: 'Filter by faculty',

        // Teacher Availability & Submission Deadline
        nav_availability: 'My Availability',
        teacher_availability_title: 'Teacher Availability & Time Windows',
        teacher_availability_subtitle: 'Submit and manage your weekly teaching availability windows before the administrative deadline.',
        submission_deadline: 'Submission Deadline',
        deadline_expired_badge: 'Expired / Locked',
        deadline_active_badge: 'Open',
        no_deadline_set: 'No Deadline Set (Open)',
        availability_locked_title: 'Availability Editing Locked:',
        availability_locked_desc: 'The submission deadline has expired. You can no longer modify your availability windows. Please contact the university administrator if an override is needed.',
        admin_availability_override: 'Admin Override & Teacher Selection',
        admin_override_active: 'Admin Override Active (Deadline Expired for Teachers)',
        availability_deadline_label: 'Submission Deadline (Date & Time)',
        availability_deadline_heading: 'Teacher Availability Submission Deadline',
        availability_deadline_desc: 'Set a date and time deadline for teachers to submit or edit their weekly availability windows. Once the deadline passes, teacher edits are automatically locked (Admins can override anytime).',
        update_deadline_btn: 'Save Deadline',
        clear_deadline_btn: 'Clear / Unlock',
        view_teacher_availability: 'Manage Teacher Availability',
        add_update_availability: 'Add / Update Availability Window',
        unavailable_status: 'Unavailable',
        save_availability_btn: 'Save Availability',
        configured_availability_windows: 'Configured Availability Windows',
        slots_label: 'Slot(s)',
        no_availability_configured: 'No availability windows configured yet. Use the form above to add your teaching availability.',
        edit_btn: 'Edit',

        // Faculty, Course Code/Credits & Lab Subgroups
        faculty: 'Faculty',
        faculties_heading: 'Academic Faculties',
        faculties_label: 'Faculties',
        faculty_code: 'Faculty Code',
        faculty_name: 'Faculty Name',
        add_faculty_btn: 'Save Faculty',
        add_edit_course: 'Add / Edit Academic Subject',
        second_lab_teacher: '2nd Lab Subgroup Teacher (Optional)',
        lecture_hours_label: 'Lecture Hours',
        lab_hours_label: 'Lab Hours',
        requires_lab_splitting: 'Laboratory Session (Auto-splits Group into Subgroup 1 & Subgroup 2)',
        save_course_btn: 'Save Subject',
        add_edit_group: 'Add / Edit Student Group',
        save_group_btn: 'Save Group',
        manage_groups: 'Manage Groups',
        lab_subgroups: 'Lab Subgroups (2-Split)',
        students_in_group: 'Students in This Group',
        add_edit_teacher: 'Add / Edit Teacher',
        save_teacher_btn: 'Save Teacher',
        add_edit_room: 'Add / Edit Campus Room',
        is_laboratory_room: 'Laboratory Room (Eligible for Lab Subgroup Sessions where Capacity >= Subgroup Size)',
        save_room_btn: 'Save Room',
        add_edit_student: 'Add / Edit Student',
        save_student_btn: 'Save Student',
        major: 'Major',
        shift: 'Shift',
        subgroup_label: 'Lab Subgroup',
        manual_schedule_entry: 'Manual Schedule Creation & Lab Subgroup Assignment',
        strict_lab_capacity_enforced: 'Strict Lab Capacity Constraint Active (Room Capacity >= Subgroup Size)',
        add_schedule_session_btn: 'Save Schedule Session',
        generate_from_db_btn: 'Generate from Database',

        // Milestone 1 & 2: 3NF Timeslots, Competencies, Classmates, Audit Log & Dynamic Filters
        nav_my_group_classmates: 'My Group & Classmates',
        nav_audit_log: 'Audit Log',
        my_course_competencies_heading: 'My Qualified Subject Competencies (BR3)',
        my_course_competencies_desc: 'Select the subjects you are qualified to teach. Only teachers with declared competency can be scheduled for a subject.',
        qualified_courses_badge: 'Qualified Subjects',
        save_competencies_btn: 'Save My Competencies',
        classmates_roster_heading: 'Enrolled Classmates in Your Academic Group',
        student_classmates_card_desc: 'View your academic group details, laboratory subgroup capacity split, and enrolled classmates.',
        view_my_classmates: 'View My Classmates',
        first_name_label: 'First Name',
        last_name_label: 'Last Name',
        academic_year_label: 'Academic Year',
        you_badge: 'You',
        audit_log_heading: 'Schedule Modification Audit Trail (BR10)',
        audit_log_subtitle: 'Automatic immutable history of all schedule CREATE, UPDATE, CONFIRM, and DELETE operations.',
        action_type_label: 'Action Type',
        performed_by_label: 'Performed By',
        timestamp_utc: 'Timestamp (UTC)',
        change_summary_label: 'Before / After Summary',
        filter_action_type: 'Filter by Action Type',
        all_actions: 'All Actions',
        no_audit_logs_yet: 'No schedule audit logs recorded yet.',
        timeslots_heading: '3NF Lesson Timeslots (TIMESLOT)',
        timeslots_label: 'Timeslots',
        timeslot_label: '3NF Lesson Timeslot',
        slot_label: 'Slot Label',
        save_timeslot_btn: 'Save Timeslot',
        weekly_timeslot_matrix: 'Weekly Day × Timeslot Availability Matrix (3NF)',
        weekly_timeslot_matrix_desc: 'Select the exact lesson timeslots you are available to teach across the week, then click Save Weekly Matrix.',
        save_matrix_btn: 'Save Weekly Matrix',
        building_label: 'Building',
        confirm_schedule_btn: 'Confirm All Schedules',
        confirmed: 'Confirmed',
        all_days: 'All Days',
        clear_filters: 'Clear Filters',
        user_code: 'Account Code',
        father_name: "Father's Name",
        gender: 'Gender',
        birth_date: 'Birth Date',
        phone: 'Phone',
        publication_controls_heading: 'Portal Publication Controls',
        class_timetable_status: 'Class Timetable',
        exam_schedule_status: 'Exam Schedule',
        publish_btn: 'Publish',
        unpublish_btn: 'Unpublish',
        force_pw_title: 'Change Your Password',
        force_pw_hero_desc: 'For your security, you must set a new password before continuing.',
        force_pw_hint: 'Use at least 8 characters. It must differ from your current/default password.',
        'Password must be at least 8 characters long.': 'Password must be at least 8 characters long.',
        'New password must be different from the current/default password.': 'New password must be different from the current/default password.',
        'Your password has been updated.': 'Your password has been updated.',
        logout_btn_force: 'Sign Out',
        course_limits_heading: 'Subject Limits',
        course_limits_desc: 'Set the base and extra subject limit for each academic title. Empty cells mean unconfigured (no limit).',
        academic_title_label: 'Academic Title',
        employment_type_label: 'Employment Type',
        employment_full_time: 'Full-time',
        employment_part_time: 'Part-time',
        base_limit_label: 'Base Limit',
        max_extra_limit_label: 'Max Extra',
        hard_max_label: 'Hard Max',
        save_limits_btn: 'Save Limits',
        selected_courses_label: 'Selected subjects',
        extra_label: 'Extra',
        extra_course_warning: 'This subject counts as an extra subject',
        course_limit_reached: 'You have reached the limit',
        availability_needs_courses: 'Add the subjects you will teach first to set your availability hours',
        manage_availability_btn: 'Set availability hours',
        add_courses_btn: 'Add subjects',
        announcements_heading: 'Announcements',
        claim_course_btn: 'Claim subject',
        auto_assigned_badge: 'Auto-assigned',
        course_claimed: 'Subject assigned to you',
        announcement_already_claimed: 'This announcement has already been claimed',
        cross_faculty_heading: 'Cross-faculty subject announcements',
        auto_assign_open_btn: 'Auto-assign open subjects',
        overflow_warning: 'No suitable teacher found — all teachers have reached their limit',
        host_faculty_label: 'Host',
        target_faculty_label: 'Target',
        specialty_label: 'Specialty',
        provider_faculty_label: 'Provider Faculty',
        subject_specialty_label: 'Subject Specialty',
        cf_status_open: 'Open',
        cf_status_claimed: 'Claimed',
        cf_status_auto_assigned: 'Auto-assigned',
        cf_status_unassigned_overflow: 'Overflow',
        no_cross_faculty: 'No open subject announcements.',
        nav_section_overview: 'Overview',
        nav_section_scheduling: 'Scheduling',
        nav_section_directory: 'Directory',
        nav_section_system: 'System',
        nav_section_academics: 'Academics',
        nav_section_teaching: 'Teaching',
        nav_section_account: 'Account',
        theme_dark: 'Dark',
        theme_light: 'Light',
        theme_switched_dark: 'Dark mode enabled (eye comfort)',
        theme_switched_light: 'Soft light mode enabled',
        show_form: 'Add New',
        hide_form: 'Hide Form',
        editing_badge: 'Editing',
        no_matching_records: 'No matching records found.',
        showing_count: 'Showing',
        of_count: 'of',
        search_courses_filter: 'Search subjects by code or name...',
        autosaves_hint: 'Autosaves automatically',
        saved_label: 'Saved',
        saving_label: 'Saving...',
        list_view: 'List View',
        select_all: 'Select All',
        clear_all_slots: 'Clear All',
        slots_selected: 'slots selected',
        step_upload: 'Upload File',
        step_validate: 'Review & Validate',
        step_generate: 'Generate & Publish',
        click_row_hint: 'Click any row to view full details',
        settings_jump_uni: 'University',
        settings_jump_pub: 'Publication',
        settings_jump_deadline: 'Deadline',
        settings_jump_slots: 'Timeslots',
        settings_jump_faculties: 'Faculties',
        settings_jump_passwords: 'Passwords',
        danger_zone: 'Danger Zone',
        view_courses_desc: 'Browse your enrolled subjects, instructors, and lecture materials.',
        view_grades_desc: 'Track your grades, attendance rates, and subject pass status.',
        open_courses: 'View Subjects',
        open_grades: 'View Grades',
        toggle_password_aria: 'Toggle password visibility',
        available_status_short: 'Available',
        off_status_short: 'Off',
        add_session_btn: 'Add Session',
        add_teacher_btn: 'Add Teacher',
        add_student_btn: 'Add Student',
        add_course_btn: 'Add Subject',
        add_room_btn: 'Add Room',
        add_group_btn: 'Add Group',
        quick_jump_label: 'Quick Jump',
        confirm_delete_title: 'Confirm Deletion',
        confirm_delete_message: 'Are you sure you want to delete this item? This action cannot be undone.',
        confirm_delete_btn: 'Yes, Delete',
        confirm_clear_exams_msg: 'Are you sure you want to clear all scheduled exams?',
        confirm_clear_smart_exams_msg: 'Are you sure you want to clear smart auto-generated exams? Manual exams will be kept.',
        confirm_reset_db_title: 'Reset Database',
        confirm_reset_db_msg: 'Are you sure you want to reset the database to factory defaults? All current edits will be lost.',
        confirm_proceed_btn: 'Yes, Confirm',
        pw_policy_heading: 'Password Security Policy',
        pw_strength_label: 'Password strength',
        pw_strength_weak: 'Weak',
        pw_strength_fair: 'Fair',
        pw_strength_good: 'Good',
        pw_strength_strong: 'Strong',
        pw_rule_len: 'At least 8 characters (max 72)',
        pw_rule_upper: 'One uppercase letter (A-Z)',
        pw_rule_lower: 'One lowercase letter (a-z)',
        pw_rule_digit: 'One number (0-9)',
        pw_rule_special: 'One special character (!@#$...)',
        pw_rule_nospace: 'No spaces allowed',
        pw_rule_noemail: 'Must not contain email username',
        pw_rule_noreuse: 'Differs from current & default passwords',
        pw_rule_match: 'Passwords match',
        pw_rule_first_login: 'First-login password change enforced',
        pw_rule_bcrypt: 'Passwords stored with bcrypt hashing',
        pw_policy_failed_toast: 'Please satisfy all password security requirements.',
        export_subjects_excel: 'Export Excel',
        export_subjects_csv: 'Export CSV',
        nav_search: 'Search',
        nav_group_timetables: 'Timetables',
        nav_group_people: 'People',
        nav_group_campus: 'Academics & Campus',
        nav_group_teacher_schedule: 'Timetable & Hours',
        nav_group_teacher_classes: 'Classes & Grading',
        nav_group_student_studies: 'Studies',
        portal_admin: 'Admin Portal',
        portal_teacher: 'Teacher Portal',
        portal_student: 'Student Portal',
        switcher_quick_jump: 'Quick Jump',
        switcher_preferences: 'Preferences',
        switcher_toggle_theme: 'Toggle Theme',
        switcher_switch_lang: 'Switch Language (EN / AZ)',
        cmd_search_short: 'Quick search...',
        cmd_placeholder: 'Search pages, schedules, or actions...',
        cmd_empty_hint: 'No matching pages or actions found.',
        cmd_section_nav: 'Navigation',
        cmd_section_actions: 'Quick Actions',
        cmd_action_toggle_sidebar: 'Toggle Sidebar',
        cmd_hint_navigate: 'Navigate',
        cmd_hint_open: 'Open',
        cmd_hint_close: 'Close'
    },
    az: {
        // Navigation & Global Shell
        nav_dashboard: 'İdarə Paneli',
        nav_courses: 'Fənlər',
        nav_grades: 'Qiymətlər',
        nav_profile: 'Profil',
        nav_my_classes: 'Mənim Dərslərim',
        nav_grade_management: 'Qiymət İdarəetməsi',
        nav_admin_dashboard: 'Admin Paneli',
        nav_smart_timetable: 'Ağıllı Cədvəl',
        nav_smart_exams: 'Ağıllı İmtahan Cədvəli',
        nav_exams: 'İmtahan Cədvəli',
        nav_students: 'Tələbələr',
        nav_teachers: 'Müəllimlər',
        nav_rooms: 'Otaqlar',
        nav_groups: 'Qruplar',
        nav_generated_timetable: 'Yaradılmış Cədvəl',
        nav_settings: 'Tənzimləmələr',
        my_timetable: 'Mənim Cədvəlim',
        my_schedule: 'Mənim Cədvəlim',
        karabakh_uni: 'EMM',
        smart_timetable: 'Ağıllı Cədvəl',
        footer_text: 'EMM VSA',
        logout: 'Çıxış',

        // Login, Forgot Password & Reset Password
        login_hero_desc: 'Müasir universitetlər üçün sadələşdirilmiş akademik dərs və imtahan cədvəli idarəetmə platforması.',
        feature_conflict_free: 'Münaqişəsiz dərs və imtahan cədvəlləri',
        feature_multi_role: 'Tələbə, Müəllim və Admin portalları',
        feature_excel_bulk: 'Excel idxal və ixrac dəstəyi',
        feature_bilingual: 'İkidilli interfeys (EN / AZ)',
        welcome: 'Xoş Gəldiniz',
        sign_in_hint: 'Universitet hesabınıza daxil olun',
        email_label: 'Universitet E-poçtu',
        email_placeholder: 'məs. user@karabakh.edu.az',
        password_label: 'Şifrə',
        sign_in_btn: 'Daxil Ol',
        password_reset_btn: 'Şifrəni Sıfırla',
        forgot_password: 'Şifrəni unutmusunuz?',
        predefined_roles: 'Standart Rollar',
        default_pw_label: 'Standart Şifrə',
        role_student: 'Tələbə',
        role_teacher: 'Müəllim',
        role_admin: 'Admin',
        demo_acc: 'Demo Hesablar',

        account_recovery: 'Hesabın Bərpası',
        recovery_hero_desc: 'Universitet hesabınızın şifrəsini bərpa tokeni ilə təhlükəsiz yeniləyin və ya standart şifrəni bərpa edin.',
        recovery_feat_token: 'Token vasitəsilə ani şifrə sıfırlama',
        recovery_feat_default: 'Bir kliklə standart rol şifrəsinə bərpa',
        recovery_feat_roles: 'Tələbə, Müəllim və Admin hesablarını dəstəkləyir',
        forgot_pw_title: 'Şifrənin Sıfırlanması',
        forgot_pw_subtitle: 'Şifrənizi sıfırlamaq üçün universitet e-poçtunuzu daxil edin',
        recovery_link_ready: 'Bərpa Keçidi Hazırdır',
        continue_set_password: 'Yeni Şifrə Təyin Etməyə Davam Et',
        send_reset_link: 'Fərdi Şifrə ilə Sıfırla',
        instant_reset_default: 'Standart Şifrəyə Ani Sıfırla',
        quick_select_account: 'Hesabı Sürətli Seç:',
        back_to_login: 'Giriş Səhifəsinə Qayıt',

        reset_pw_title: 'Yeni Şifrə Təyin Et',
        reset_pw_hero_desc: 'Hesabınız üçün güclü yeni şifrə seçin və ya birbaşa standart rol şifrəsinə sıfırlayın.',
        reset_pw_subtitle: 'Hesabınız üçün yeni şifrə seçin',
        new_password_label: 'Yeni Şifrə',
        new_pw_placeholder: 'Ən azı 8 simvol (A-Z, a-z, 0-9, simvol)',
        confirm_password_label: 'Yeni Şifrəni Təsdiqləyin',
        confirm_pw_placeholder: 'Yeni şifrənizi təkrar daxil edin',
        update_password_btn: 'Şifrəni Yenilə',
        reset_to_default_btn: 'Standart Şifrəyə Sıfırla',

        // Dashboards
        admin_dashboard_title: 'Universitet İdarəetməsi',
        system_status: 'Sistem Vəziyyəti',
        open_builder: 'Cədvəl Yaradıcısını Aç',
        total_students: 'Ümumi Tələbələr',
        total_teachers: 'Ümumi Müəllimlər',
        scheduled_exams: 'Planlaşdırılmış İmtahanlar',
        conflicts: 'Münaqişələr',
        quick_actions: 'Sürətli Əməliyyatlar',
        generate_timetable: 'Ağıllı Cədvəl Yaradıcısı',
        manage_students: 'Tələbələri İdarə Et',
        manage_teachers: 'Müəllimləri İdarə Et',
        manage_courses: 'Fənləri İdarə Et',
        manage_rooms: 'Otaqları İdarə Et',
        pw_reset_and_settings: 'Şifrə Sıfırlama və Tənzimləmələr',
        recent_entries: 'Son Yaradılmış Qeydlər',
        recent_announcements: 'Son Elanlar',
        no_announcements: 'Hələ elan yoxdur.',
        extra_lesson_notifications: 'Əlavə Dərs Bildirişləri',
        no_extra_lesson_notifications: 'Hələ əlavə dərs bildirişi yoxdur.',
        student_dashboard_title: 'Tələbə İdarə Paneli',
        teacher_dashboard_title: 'Müəllim İdarə Paneli',
        welcome_back: 'Xoş gördük',
        year_prefix: 'İl',
        current_semester: 'Cari Semestr',
        student_tt_card_desc: 'Həftəlik dərs cədvəlinizə xüsusi cədvəl səhifəsində tam baxın.',
        view_my_timetable: 'Cədvəlimə Bax',
        student_exam_card_desc: 'Qarşıdan gələn imtahan tarixlərini, saatlarını, otaqları və nəzarətçiləri yoxlayın.',
        view_exam_schedule: 'İmtahan Cədvəlinə Bax',
        assigned_classes: 'Təyin Olunmuş Dərslər',
        weekly_hours: 'Həftəlik Saatlar',
        pending_grades: 'Gözləyən Qiymətlər',
        teaching_schedule: 'Tədris Cədvəli',
        teaching_schedule_not_published: 'Tədris cədvəli hələ dərc edilməyib. Zəhmət olmasa daha sonra yenidən yoxlayın.',
        no_classes_scheduled_you: 'Sizin üçün hələ heç bir dərs planlaşdırılmayıb.',

        // Common Table Headers & Labels
        day: 'Gün',
        date: 'Tarix',
        date_and_day: 'Tarix və Gün',
        time: 'Saat',
        start_time: 'Başlama Saatı',
        end_time: 'Bitmə Saatı',
        course: 'Fənn',
        teacher: 'Müəllim',
        instructor: 'Müəllim',
        room: 'Otaq',
        group: 'Qrup',
        type: 'Tip',
        status: 'Status',
        mode: 'Rejim',
        actions: 'Əməliyyatlar',
        message: 'Mesaj',
        avatar: 'Avatar',
        name: 'Ad',
        email: 'E-poçt',
        department: 'Kafedra',
        year: 'İl',
        color: 'Rəng',
        code: 'Kod',
        course_code: 'Fənn Kodu',
        course_name: 'Fənn Adı',
        credits: 'Kreditlər',
        assigned_teacher: 'Təyin Olunmuş Müəllim',
        assigned_courses: 'Təyin Olunmuş Fənlər',
        room_name: 'Otaq Adı',
        capacity: 'Tutum',
        room_type: 'Otaq Tipi',
        group_name: 'Qrup Adı',
        group_size: 'Qrup Ölçüsü',
        student_group: 'Tələbə Qrupu',
        student: 'Tələbə',
        grade: 'Qiymət',
        attendance: 'Davamiyyət',
        to_word: '—',
        save: 'Yadda Saxla',
        cancel: 'Ləğv Et',

        // Smart Exam Schedule & Portal
        smart_exam_title: 'Ağıllı İmtahan Cədvəli',
        smart_exam_subtitle: 'Münaqişəsiz universitet imtahanları üçün əllə tarix/saat təyinini intellektual avtomatik generasiya ilə birləşdirin.',
        published: 'Dərc Edilib',
        draft: 'Qaralama',
        export_excel: 'Excel İxrac Et',
        download_excel: 'Excel Yüklə',
        unpublish_exams: 'Dərci Dayandır',
        publish_to_portals: 'Portallarda Dərc Et',
        clear_all: 'Hamısını Təmizlə',
        total_scheduled_exams: 'Ümumi Planlaşdırılmış İmtahanlar',
        manual_mode_entries: 'Əllə Əlavə Edilənlər',
        smart_auto_generated: 'Ağıllı Avto-Yaradılanlar',
        active_exam_days: 'Aktiv İmtahan Günləri',
        exam_control_center: 'İmtahan Cədvəli İdarəetmə Mərkəzi',
        smart_mode_tab: 'Ağıllı Rejim (Avto-Generasiya)',
        manual_mode_tab: 'Əl Rejimi (Əlavə Et / Düzəliş Et)',
        smart_generator_heading: 'Məhdudiyyətlərə Əsaslanan İntellektual İmtahan Yaradıcısı',
        smart_generator_desc: 'Qrup, otaq və müəllim toqquşması olmadan və imtahanlar arasında optimal istirahət günləri ilə tarix, saat və otaqları avtomatik təyin edir.',
        clear_smart_only: 'Yalnız Ağıllı Qeydləri Sil (Əl Qeydlərini Saxla)',
        exam_start_date: 'İmtahan Dövrünün Başlama Tarixi',
        exam_end_date: 'İmtahan Dövrünün Bitmə Tarixi',
        exam_type: 'İmtahan Növü',
        exam_duration: 'İmtahan Müddəti',
        min_days_gap: 'Minimum Gün Fasiləsi (Qrup üzrə)',
        max_exams_per_day: 'Gündəlik Maksimum İmtahan (Qrup üzrə)',
        daily_exam_slots: 'Gündəlik İmtahan Saatları:',
        preserve_manual_exams: 'Əllə Əlavə Edilmiş İmtahanları Qoru (Hibrid Rejim)',
        include_saturdays: 'Şənbə Günlərini Daxil Et',
        auto_generate_exams_btn: 'Ağıllı İmtahan Cədvəlini Avtomatik Yarat',
        uses_active_data_hint: 'Aktiv fənləri, tələbə qruplarını, otaq tutumlarını və müəllim təyinatlarını istifadə edir.',
        manual_exam_heading: 'Əllə İmtahan Daxiletmə və Düzəliş',
        manual_exam_desc: 'Konkret imtahan tarixini, saatını, otağını və nəzarətçini təyin edin — və ya aşağıdakı cədvəldə "Düzəliş" düyməsini sıxaraq dəyişdirin.',
        new_manual_entry: 'Yeni Əl Qeydi',
        select_course_preset: 'Fənn Seçin (İstəyə bağlı şablon)',
        custom_select_course: '-- Fərdi / Fənn Seçin --',
        select_or_type: '-- Seçin və ya aşağıda yazın --',
        exam_room: 'İmtahan Otağı',
        select_room: '-- Otaq Seçin --',
        invigilator_teacher: 'Nəzarətçi / Müəllim',
        select_teacher: '-- Müəllim Seçin --',
        teacher_invigilator_name: 'Müəllim / Nəzarətçi Adı',
        exam_date: 'İmtahan Tarixi',
        notes_instructions: 'Qeydlər / Təlimatlar',
        notes_placeholder: 'Əlavə təlimatlar (məs. Tələbə bileti gətirin)',
        force_save_override: 'Məcburi Yadda Saxla / Toqquşma Yoxlamasını Keç',
        save_manual_exam: 'İmtahanı Yadda Saxla',
        update_exam_entry: 'İmtahan Qeydini Yenilə',
        table_view: 'Cədvəl Görünüşü',
        day_timeline: 'Günlər üzrə Xronologiya',
        search_course_teacher: 'Fənn / Müəllim Axtar',
        exam_search_placeholder: 'Kod, fənn, müəllim üzrə süzgəc...',
        scheduling_mode: 'Planlaşdırma Rejimi',
        all_modes_hybrid: 'Bütün Rejimlər (Hibrid)',
        manual_mode_only: 'Yalnız Əl Rejimi',
        smart_mode_only: 'Yalnız Ağıllı Avto-Generasiya',
        manual_badge: 'Əl ilə',
        smart_badge: 'Ağıllı',
        adjust: 'Düzəliş',
        adjust_date_time: 'Tarix/Saat Düzəlişi',
        no_exams_scheduled: 'Hələ İmtahan Planlaşdırılmayıb',
        no_exams_scheduled_hint: 'Seçilmiş tarix aralığında münaqişəsiz imtahan cədvəli yaratmaq üçün yuxarıdakı Ağıllı Rejimi istifadə edin və ya Əl Rejiminə keçin.',
        exams_title: 'İmtahan Cədvəli',
        my_exam_schedule: 'Mənim İmtahan Cədvəlim',
        faculty_exam_schedule: 'Fakültə İmtahan və Nəzarət Cədvəli',
        exams_portal_subtitle: 'Qarşıdan gələn aralıq, yekun və praktiki imtahan tarixlərinə, otaqlarına və saatlarına baxın.',
        my_exams: 'Mənim İmtahanlarım',
        all_university_exams: 'Bütün Universitet İmtahanları',
        exam_not_published_title: 'İmtahan Cədvəli Hələ Dərc Edilməyib',
        exam_not_published_desc: 'Universitet rəhbərliyi hazırda imtahan tarixlərini və otaq təyinatlarını yekunlaşdırır. Zəhmət olmasa tezliklə yenidən yoxlayın.',
        search_course_room_placeholder: 'Fənn və ya otaq axtar...',
        all_groups: 'Bütün Qruplar',
        no_exams_portal_desc: 'Sizin fənləriniz/qrupunuz üçün hələ imtahan sessiyası planlaşdırılmayıb.',

        // Smart Timetable Builder & Master Timetable
        builder_title: 'Ağıllı Cədvəl Yaradıcısı',
        builder_desc: 'Evristik alqoritmlər istifadə edərək optimallaşdırılmış, münaqişəsiz akademik cədvəllər yaradın.',
        excel_builder_subtitle: 'Akademik Excel məlumatlarını yükləyin və optimallaşdırılmış münaqişəsiz həftəlik dərs cədvəli yaradın.',
        download_excel_template: 'Excel Şablonunu Yüklə',
        send_to_teachers_students: 'Müəllim və Tələbələrə Göndər',
        upload_excel_data: 'Excel Məlumatlarını Yüklə',
        drag_drop_excel: 'Excel faylınızı bura sürükləyin və buraxın',
        click_to_browse_excel: 'və ya akademik cədvəl faylını seçmək üçün klikləyin',
        last_upload_label: 'Son yükləmə:',
        use_this_file: 'Bu Faylı İstifadə Et',
        analyze_excel: 'Excel-i Təhlil Et',
        parsed_data_summary: 'Təhlil Edilmiş Məlumat Xülasəsi',
        analysis_complete: 'Təhlil Tamamlandı',
        generation_controls: 'Generasiya İdarəetməsi',
        generate_optimal_timetable: 'Optimal Cədvəl Yarat',
        export_timetable: 'Cədvəli İxrac Et',
        clear_results: 'Nəticələri Təmizlə',
        analyzing_and_optimizing: 'Excel məlumatları təhlil edilir və cədvəl optimallaşdırılır...',
        weekly_grid: 'Həftəlik Şəbəkə',
        send_timetable_to_teachers_students: 'Cədvəli Müəllim və Tələbələrə Göndər',
        send_timetable_hint: 'Müəllimlər yalnız öz dərs saatlarını, tələbələr isə öz qruplarının həftəlik cədvəlini görəcəklər.',
        conflict_report: 'Münaqişə Hesabatı',
        latest_generated_timetable: 'Son Yaradılmış Cədvəl',
        export_btn: 'İxrac',
        send_btn: 'Göndər',
        complete_timetable: 'Tam Master Cədvəl',
        total_classes: 'Ümumi Dərslər',

        // Courses, Course Details & Grades
        search_placeholder: 'Fənləri kod və ya adla axtarın...',
        all_semesters: 'Bütün Semestrlər',
        lab_required: 'Laboratoriya Tələb Olunur',
        laboratory: 'Laboratoriya',
        lecture: 'Mühazirə',
        enrolled: 'Qeydiyyatdadır',
        available: 'Açıqdır',
        my_course: 'Mənim Dərsim',
        active_status: 'Aktiv',
        view_details: 'Ətraflı Bax',
        course_details: 'Fənn Təfərrüatları',
        back_to_courses: 'Fənlərə Qayıt',
        your_grade: 'Sizin Qiymətiniz',
        my_class_sessions: 'Mənim Dərs Saatlarım',
        no_sessions_group: 'Bu fənn üzrə qrupunuz üçün hələ dərs saatı təyin edilməyib.',
        your_performance: 'Sizin Göstəriciləriniz',
        current_grade: 'Cari Qiymət',
        excellent: 'Əla',
        good: 'Yaxşı',
        average: 'Orta',
        needs_improvement: 'Təkmilləşdirilməlidir',
        satisfactory: 'Kafi',
        at_risk: 'Risk Altında',
        enrollment_status: 'Qeydiyyat statusu',
        not_enrolled_course: 'Siz bu fəndə qeydiyyatda deyilsiniz.',
        full_schedule: 'Tam Cədvəl',
        no_sessions_yet: 'Hələ dərs saatı planlaşdırılmayıb.',
        course_materials: 'Fənn Materialları',
        add_material: 'Material Əlavə Et',
        material_title: 'Materialın Başlığı',
        file_type: 'Fayl Növü',
        url_or_path: 'URL və ya Fayl Yolu',
        upload_material: 'Materialı Yüklə',
        no_materials_uploaded: 'Hələ heç bir dərs materialı yüklənməyib.',
        course_info: 'Fənn Məlumatı',
        your_group: 'Sizin Qrupunuz',
        instructor_not_assigned: 'Müəllim hələ təyin edilməyib.',
        academic_perf: 'Akademik Performans İcmalı',
        pending: 'Gözləyir',
        passed: 'Keçdi',
        failed: 'Kəsildi',
        in_progress: 'Davam Edir',
        no_grade_data: 'Heç bir qiymət məlumatı yoxdur.',

        // Timetables & Extra Lesson Request
        tt_not_published_title: 'Cədvəl Hələ Dərc Edilməyib',
        tt_not_published_desc: 'Administrasiya dərs cədvəlini hələ dərc etməyib. Zəhmət olmasa daha sonra yoxlayın — dərc edildikdə tam həftəlik cədvəlinizi burada görə biləcəksiniz.',
        weekly_schedule: 'Həftəlik Cədvəl',
        classes_scheduled_week: 'dərs bu həftə qrupunuz üçün planlaşdırılıb',
        no_timetable: 'Sizin qrupunuz üçün hələ cədvəl yaradılmayıb.',
        extra_lesson_request: 'Əlavə Dərs Sorğusu',
        message_to_admin: 'Adminə Mesaj',
        optional_note_admin: 'Admin üçün əlavə qeyd (istəyə bağlı)',
        find_available_rooms: 'Boş Otaqları Tap',
        available_room: 'Boş Otaq',
        notify_admin: 'Adminə Bildir',
        no_rooms_available: 'Seçilmiş tarix və saat üçün boş otaq yoxdur.',
        recent_extra_lesson_notifications: 'Son Əlavə Dərs Bildirişləri',
        no_assigned_courses_extra: 'Əlavə dərs sorğusu üçün təyin olunmuş fənn yoxdur.',
        schedule_not_published_title: 'Cədvəl Hələ Dərc Edilməyib',
        schedule_not_published_desc: 'Administrasiya dərs cədvəlini hələ dərc etməyib. Dərc edildikdən sonra tam tədris cədvəliniz burada görünəcək.',
        sessions_assigned_week: 'dərs bu həftə sizə təyin edilib',

        // Admin Management & Settings
        enrolled_students: 'Qeydiyyatdan Keçmiş Tələbələr',
        faculty_members: 'Fakültə Üzvləri',
        academic_courses: 'Akademik Fənlər',
        campus_rooms: 'Kampus Otaqları',
        student_groups: 'Tələbə Qrupları',
        filter_by_code: 'Fənn koduna görə süzgəc',
        filter_by_subject: 'Fənn adına görə süzgəc',
        groups_taking_subject: 'Bu Fənni Keçən Qruplar',
        no_students_in_group_subject: 'Bu fənn üzrə qrupda tələbə tapılmadı.',
        no_scheduled_groups_subject: 'Bu fənn üçün planlaşdırılmış və ya qeydiyyatda olan qrup tapılmadı.',
        sys_settings: 'Universitet Tənzimləmələri',
        uni_name: 'Universitet Adı',
        domain: 'Domen',
        address: 'Ünvan',
        founded: 'Yaradılma İli',
        save_changes: 'Dəyişiklikləri Yadda Saxla',
        sys_details: 'Sistem Məlumatları',
        version: 'Versiya',
        database: 'Məlumat Bazası',
        last_backup: 'Son Yedəkləmə',
        reset_db: 'Məlumat Bazasını Sıfırla',
        account: 'Hesab',
        personal_info: 'Şəxsi Məlumatlar',
        full_name: 'Tam Ad',
        email_addr: 'E-poçt Ünvanı',
        university: 'Universitet',
        security: 'Təhlükəsizlik və Şifrə Sıfırlama',
        security_desc: 'Hesab şifrənizi idarə edin və ya standart rol şifrəsinə (123456789) sıfırlayın.',
        change_password: 'Şifrəni Dəyişdir',
        current_password: 'Cari Şifrə',
        new_password: 'Yeni Şifrə',
        confirm_new_password: 'Yeni Şifrəni Təsdiqləyin',
        nav_manage_rooms: 'Otaqları İdarə Et',
        nav_manage_students: 'Tələbələri İdarə Et',
        nav_manage_teachers: 'Müəllimləri İdarə Et',
        full_generated_timetable: 'Tam Yaradılmış Cədvəl',
        complete_master_timetable: 'Tam Master Cədvəl',
        students: 'Tələbə',
        teachers: 'Müəllim',
        filter_by_room_name: 'Otaq adına görə süzgəc',
        filter_by_student_name: 'Tələbə adına görə süzgəc',
        filter_by_teacher_name: 'Müəllim adına görə süzgəc',
        filter_by_department: 'Kafedraya görə süzgəc',
        filter_by_year: 'İlə görə süzgəc',
        filter_by_faculty: 'Fakültəyə görə süzgəc',

        // Teacher Availability & Submission Deadline
        nav_availability: 'Müəllim Uyğunluğu',
        teacher_availability_title: 'Müəllim Uyğunluq Saatları',
        teacher_availability_subtitle: 'Son tarixə qədər həftəlik tədris uyğunluq saatlarınızı təqdim edin və idarə edin.',
        submission_deadline: 'Son Təqdimetmə Tarixi',
        deadline_expired_badge: 'Müddəti Bitib / Bağlıdır',
        deadline_active_badge: 'Açıqdır',
        no_deadline_set: 'Son Tarix Təyin Edilməyib (Açıqdır)',
        availability_locked_title: 'Uyğunluq Redaktəsi Bağlıdır:',
        availability_locked_desc: 'Təqdimetmə üçün son tarix başa çatıb. Artıq uyğunluq saatlarınızı dəyişdirə bilməzsiniz. Düzəliş üçün universitet administratoru ilə əlaqə saxlayın.',
        admin_availability_override: 'Admin Müdaxiləsi və Müəllim Seçimi',
        admin_override_active: 'Admin Müdaxiləsi Aktivdir (Müəllimlər üçün müddət bitib)',
        availability_deadline_label: 'Son Təqdimetmə Tarixi (Tarix və Saat)',
        availability_deadline_heading: 'Müəllim Uyğunluğu Üçün Son Tarix',
        availability_deadline_desc: 'Müəllimlərin həftəlik uyğunluq saatlarını daxil etməsi və ya dəyişdirməsi üçün son tarix və saat təyin edin. Müddət bitdikdən sonra müəllim düzəlişləri avtomatik bağlanır (Admin istənilən vaxt dəyişə bilər).',
        update_deadline_btn: 'Son Tarixi Yadda Saxla',
        clear_deadline_btn: 'Təmizlə / Kilidi Aç',
        view_teacher_availability: 'Müəllim Uyğunluğunu İdarə Et',
        add_update_availability: 'Uyğunluq Saatı Əlavə Et / Yenilə',
        unavailable_status: 'Uyğun Deyil',
        save_availability_btn: 'Uyğunluğu Yadda Saxla',
        configured_availability_windows: 'Təyin Edilmiş Uyğunluq Saatları',
        slots_label: 'Saat Aralığı',
        no_availability_configured: 'Hələ uyğunluq saatı təyin edilməyib. Yuxarıdakı formadan istifadə edərək əlavə edin.',
        edit_btn: 'Düzəliş',

        // Faculty, Course Code/Credits & Lab Subgroups
        faculty: 'Fakültə',
        faculties_heading: 'Akademik Fakültələr',
        faculties_label: 'Fakültələr',
        faculty_code: 'Fakültə Kodu',
        faculty_name: 'Fakültə Adı',
        add_faculty_btn: 'Fakültəni Yadda Saxla',
        add_edit_course: 'Akademik Fənn Əlavə Et / Düzəliş Et',
        second_lab_teacher: '2-ci Lab Altqrup Müəllimi (İstəyə bağlı)',
        lecture_hours_label: 'Mühazirə Saatı',
        lab_hours_label: 'Laboratoriya Saatı',
        requires_lab_splitting: 'Laboratoriya Dərsi (Qrupu avtomatik Altqrup 1 və Altqrup 2-yə bölür)',
        save_course_btn: 'Fənni Yadda Saxla',
        add_edit_group: 'Tələbə Qrupu Əlavə Et / Düzəliş Et',
        save_group_btn: 'Qrupu Yadda Saxla',
        manage_groups: 'Qrupları İdarə Et',
        lab_subgroups: 'Lab Altqrupları (2-yə Bölünmə)',
        students_in_group: 'Bu Qrupdakı Tələbələr',
        add_edit_teacher: 'Müəllim Əlavə Et / Düzəliş Et',
        save_teacher_btn: 'Müəllimi Yadda Saxla',
        add_edit_room: 'Kampus Otağı Əlavə Et / Düzəliş Et',
        is_laboratory_room: 'Laboratoriya Otağı (Tutumu >= Altqrup Ölçüsü olan Lab dərsləri üçün uyğundur)',
        save_room_btn: 'Otağı Yadda Saxla',
        add_edit_student: 'Tələbə Əlavə Et / Düzəliş Et',
        save_student_btn: 'Tələbəni Yadda Saxla',
        major: 'İxtisas',
        shift: 'Növbə',
        subgroup_label: 'Lab Altqrupu',
        manual_schedule_entry: 'Əllə Dərs Cədvəli və Lab Altqrup Təyinatı',
        strict_lab_capacity_enforced: 'Ciddi Lab Tutumu Məhdudiyyəti Aktivdir (Otaq Tutumu >= Altqrup Ölçüsü)',
        add_schedule_session_btn: 'Dərs Saatını Yadda Saxla',
        generate_from_db_btn: 'Məlumat Bazasından Yarat',

        // Milestone 1 & 2: 3NF Timeslots, Competencies, Classmates, Audit Log & Dynamic Filters
        nav_my_group_classmates: 'Qrupum və Qrup Yoldaşlarım',
        nav_audit_log: 'Audit Jurnalı',
        my_course_competencies_heading: 'Tədris Səlahiyyətim Olan Fənlər (BR3)',
        my_course_competencies_desc: 'Tədris etmək səlahiyyətiniz olan fənləri seçin. Yalnız səlahiyyəti təsdiqlənmiş müəllimlər həmin fənn üzrə cədvələ salına bilər.',
        qualified_courses_badge: 'Səlahiyyətli Fənlər',
        save_competencies_btn: 'Səlahiyyətləri Yadda Saxla',
        classmates_roster_heading: 'Akademik Qrupunuzdakı Qrup Yoldaşları',
        student_classmates_card_desc: 'Akademik qrup məlumatlarınıza, laboratoriya altqrup bölgüsünə və qrup yoldaşlarınıza baxın.',
        view_my_classmates: 'Qrup Yoldaşlarıma Bax',
        first_name_label: 'Ad',
        last_name_label: 'Soyad',
        academic_year_label: 'Tədris İli',
        you_badge: 'Siz',
        audit_log_heading: 'Cədvəl Dəyişiklikləri Audit Tarixçəsi (BR10)',
        audit_log_subtitle: 'Bütün cədvəl YARATMA, YENİLƏMƏ, TƏSDİQLƏMƏ və SİLMƏ əməliyyatlarının avtomatik qeydiyyatı.',
        action_type_label: 'Əməliyyat Növü',
        performed_by_label: 'İcra Edən',
        timestamp_utc: 'Tarix və Saat (UTC)',
        change_summary_label: 'Əvvəl / Sonra Xülasəsi',
        filter_action_type: 'Əməliyyat Növünə Görə Süzgəc',
        all_actions: 'Bütün Əməliyyatlar',
        no_audit_logs_yet: 'Hələ cədvəl audit qeydi yoxdur.',
        timeslots_heading: '3NF Dərs Saat Aralıqları (TIMESLOT)',
        timeslots_label: 'Saat Aralıqları',
        timeslot_label: '3NF Dərs Saat Aralığı',
        slot_label: 'Saat Etiketi',
        save_timeslot_btn: 'Saat Aralığını Yadda Saxla',
        weekly_timeslot_matrix: 'Həftəlik Gün × Saat Uyğunluq Matrisi (3NF)',
        weekly_timeslot_matrix_desc: 'Həftə ərzində dərs keçmək üçün uyğun olduğunuz dərs saatlarını seçin və Həftəlik Matrisi Yadda Saxla düyməsini sıxın.',
        save_matrix_btn: 'Həftəlik Matrisi Yadda Saxla',
        building_label: 'Korpus / Bina',
        confirm_schedule_btn: 'Bütün Cədvəli Təsdiqlə',
        confirmed: 'Təsdiqlənib',
        all_days: 'Bütün Günlər',
        clear_filters: 'Süzgəcləri Təmizlə',
        user_code: 'İstifadəçi Kodu',
        father_name: 'Ata Adı',
        gender: 'Cins',
        birth_date: 'Doğum Tarixi',
        phone: 'Telefon',
        publication_controls_heading: 'Portal Dərcetmə İdarəetməsi',
        class_timetable_status: 'Dərs Cədvəli',
        exam_schedule_status: 'İmtahan Cədvəli',
        publish_btn: 'Dərc Et',
        unpublish_btn: 'Gizlət',
        force_pw_title: 'Şifrənizi dəyişin',
        force_pw_hero_desc: 'Təhlükəsizliyiniz üçün davam etməzdən əvvəl yeni şifrə təyin etməlisiniz.',
        force_pw_hint: 'Ən azı 8 simvol istifadə edin. Cari/standart şifrədən fərqli olmalıdır.',
        'Password must be at least 8 characters long.': 'Şifrə ən azı 8 simvol olmalıdır.',
        'New password must be different from the current/default password.': 'Yeni şifrə cari/standart şifrədən fərqli olmalıdır.',
        'Your password has been updated.': 'Şifrəniz yeniləndi.',
        logout_btn_force: 'Çıxış',
        course_limits_heading: 'Fənn Limitləri',
        course_limits_desc: 'Hər elmi ad üçün əsas və əlavə fənn limitini təyin edin. Boş buraxılan xanalar limitsiz (təyin olunmamış) hesab olunur.',
        academic_title_label: 'Elmi ad',
        employment_type_label: 'İş rejimi',
        employment_full_time: 'Tamştat',
        employment_part_time: 'Yarımştat',
        base_limit_label: 'Əsas limit',
        max_extra_limit_label: 'Maks. əlavə',
        hard_max_label: 'Ümumi maks.',
        save_limits_btn: 'Limitləri yadda saxla',
        selected_courses_label: 'Seçilən fənlər',
        extra_label: 'Əlavə',
        extra_course_warning: 'Bu fənn əlavə fənn hesab olunur',
        course_limit_reached: 'Siz limitə çatmısınız',
        availability_needs_courses: 'Uyğunluq saatlarını təyin etmək üçün əvvəlcə tədris edəcəyiniz fənləri əlavə edin',
        manage_availability_btn: 'Uyğunluq saatlarını təyin et',
        add_courses_btn: 'Fənn əlavə et',
        announcements_heading: 'Elanlar',
        claim_course_btn: 'Dərsi götür',
        auto_assigned_badge: 'Avtomatik təyin edildi',
        course_claimed: 'Fənn sizə təyin edildi',
        announcement_already_claimed: 'Bu elan artıq götürülüb',
        cross_faculty_heading: 'Fakültələrarası fənn elanları',
        auto_assign_open_btn: 'Açıq fənləri avtomatik təyin et',
        overflow_warning: 'Uyğun müəllim tapılmadı — bütün müəllimlərin limiti doludur',
        host_faculty_label: 'Host fakültə',
        target_faculty_label: 'Hədəf fakültə',
        specialty_label: 'İxtisas',
        provider_faculty_label: 'Təminatçı fakültə',
        subject_specialty_label: 'Fənn ixtisası',
        cf_status_open: 'Açıq',
        cf_status_claimed: 'Götürülüb',
        cf_status_auto_assigned: 'Avtomatik təyin',
        cf_status_unassigned_overflow: 'Limit dolu',
        no_cross_faculty: 'Açıq fənn elanı yoxdur.',
        nav_section_overview: 'İcmal',
        nav_section_scheduling: 'Planlaşdırma',
        nav_section_directory: 'Kataloq',
        nav_section_system: 'Sistem',
        nav_section_academics: 'Tədris',
        nav_section_teaching: 'Tədris',
        nav_section_account: 'Hesab',
        theme_dark: 'Tünd',
        theme_light: 'Açıq',
        theme_switched_dark: 'Tünd rejim aktiv edildi',
        theme_switched_light: 'Yumşaq açıq rejim aktiv edildi',
        show_form: 'Yeni əlavə et',
        hide_form: 'Formu gizlət',
        editing_badge: 'Redaktə',
        no_matching_records: 'Uyğun məlumat tapılmadı.',
        showing_count: 'Göstərilir',
        of_count: '/',
        search_courses_filter: 'Fənn kodu və ya adı ilə axtar...',
        autosaves_hint: 'Avtomatik yadda saxlanılır',
        saved_label: 'Yadda saxlanıldı',
        saving_label: 'Saxlanılır...',
        list_view: 'Siyahı',
        select_all: 'Hamısını seç',
        clear_all_slots: 'Hamısını təmizlə',
        slots_selected: 'slot seçilib',
        step_upload: 'Fayl yüklə',
        step_validate: 'Yoxla',
        step_generate: 'Yarat və paylaş',
        click_row_hint: 'Ətraflı məlumat üçün sətirə klikləyin',
        settings_jump_uni: 'Universitet',
        settings_jump_pub: 'Paylaşım',
        settings_jump_deadline: 'Son tarix',
        settings_jump_slots: 'Dərs saatları',
        settings_jump_faculties: 'Fakültələr',
        settings_jump_passwords: 'Şifrələr',
        danger_zone: 'Təhlükəli zona',
        view_courses_desc: 'Fənlərinizə, müəllimlərə və dərs materiallarına baxın.',
        view_grades_desc: 'Qiymətlərinizi, davamiyyəti və nəticələri izləyin.',
        open_courses: 'Fənlərə bax',
        open_grades: 'Qiymətlərə bax',
        toggle_password_aria: 'Şifrəni göstər/gizlət',
        available_status_short: 'Uyğun',
        off_status_short: 'Qapalı',
        add_session_btn: 'Dərs əlavə et',
        add_teacher_btn: 'Müəllim əlavə et',
        add_student_btn: 'Tələbə əlavə et',
        add_course_btn: 'Fənn əlavə et',
        add_room_btn: 'Otaq əlavə et',
        add_group_btn: 'Qrup əlavə et',
        quick_jump_label: 'Sürətli keçid',
        confirm_delete_title: 'Silinməni Təsdiqlə',
        confirm_delete_message: 'Bunu həqiqətən silmək istəyirsinizmi? Bu əməliyyat geri qaytarıla bilməz.',
        confirm_delete_btn: 'Bəli, Sil',
        confirm_clear_exams_msg: 'Bütün planlaşdırılmış imtahanları silmək istədiyinizə əminsinizmi?',
        confirm_clear_smart_exams_msg: 'Avtomatik yaradılmış imtahanları silmək istədiyinizə əminsinizmi? Əllə əlavə edilənlər saxlanılacaq.',
        confirm_reset_db_title: 'Verilənlər Bazasını Sıfırla',
        confirm_reset_db_msg: 'Verilənlər bazasını ilkin vəziyyətə sıfırlamaq istədiyinizə əminsinizmi? Bütün dəyişikliklər silinəcək.',
        confirm_proceed_btn: 'Bəli, Təsdiqlə',
        pw_policy_heading: 'Şifrə Təhlükəsizlik Siyasəti',
        pw_strength_label: 'Şifrə gücü',
        pw_strength_weak: 'Zəif',
        pw_strength_fair: 'Orta',
        pw_strength_good: 'Yaxşı',
        pw_strength_strong: 'Güclü',
        pw_rule_len: 'Ən azı 8 simvol (maks. 72)',
        pw_rule_upper: 'Ən azı 1 böyük hərf (A–Z)',
        pw_rule_lower: 'Ən azı 1 kiçik hərf (a–z)',
        pw_rule_digit: 'Ən azı 1 rəqəm (0–9)',
        pw_rule_special: 'Ən azı 1 xüsusi simvol (!@#$...)',
        pw_rule_nospace: 'Boşluq olmamalıdır',
        pw_rule_noemail: 'E-poçt istifadəçi adını ehtiva etməməlidir',
        pw_rule_noreuse: 'Cari və standart şifrədən fərqli olmalıdır',
        pw_rule_match: 'Şifrələr uyğundur',
        pw_rule_first_login: 'İlk girişdə şifrə dəyişimi məcburidir',
        pw_rule_bcrypt: 'Şifrələr bcrypt ilə təhlükəsiz saxlanılır',
        pw_policy_failed_toast: 'Zəhmət olmasa bütün şifrə təhlükəsizlik tələblərini yerinə yetirin.',
        export_subjects_excel: 'Excel İxrac Et',
        export_subjects_csv: 'CSV İxrac Et',
        nav_search: 'Axtarış',
        nav_group_timetables: 'Cədvəllər',
        nav_group_people: 'İnsanlar',
        nav_group_campus: 'Tədris və Kampus',
        nav_group_teacher_schedule: 'Cədvəl və Saatlar',
        nav_group_teacher_classes: 'Dərslər və Qiymətləndirmə',
        nav_group_student_studies: 'Təhsil',
        portal_admin: 'Admin Portalı',
        portal_teacher: 'Müəllim Portalı',
        portal_student: 'Tələbə Portalı',
        switcher_quick_jump: 'Sürətli Keçid',
        switcher_preferences: 'Seçimlər',
        switcher_toggle_theme: 'Temanı Dəyiş',
        switcher_switch_lang: 'Dili Dəyiş (EN / AZ)',
        cmd_search_short: 'Sürətli axtarış...',
        cmd_placeholder: 'Səhifələri, cədvəlləri və ya əməliyyatları axtarın...',
        cmd_empty_hint: 'Uyğun səhifə və ya əməliyyat tapılmadı.',
        cmd_section_nav: 'Naviqasiya',
        cmd_section_actions: 'Sürətli Əməliyyatlar',
        cmd_action_toggle_sidebar: 'Yan Paneli Aç/Bağla',
        cmd_hint_navigate: 'Hərəkət et',
        cmd_hint_open: 'Aç',
        cmd_hint_close: 'Bağla'
    }
};

// Dictionary for dynamic DB words & common UI phrases
const dynamicDict = {
    en: {
        'University Admin': 'University Admin',
        'Admin': 'Admin',
        'EMM': 'EMM',
        'Computer Science': 'Computer Science',
        'Information Technology': 'Information Technology',
        'Mathematics': 'Mathematics',
        'Physics': 'Physics',
        'Engineering': 'Engineering',
        'student': 'student',
        'teacher': 'teacher',
        'admin': 'admin',
        'Student': 'Student',
        'Teacher': 'Teacher',
        'Spring 2026': 'Spring 2026',
        'Fall 2025': 'Fall 2025',
        'Fall 2026': 'Fall 2026',
        'Discrete Mathematics': 'Discrete Mathematics',
        'Probability Theory and Statistics': 'Probability Theory and Statistics',
        'Computer Graphics': 'Computer Graphics',
        'Data Analysis': 'Data Analysis',
        'Web Engineering': 'Web Engineering',
        'Artificial Intelligence': 'Artificial Intelligence',
        'Database Systems': 'Database Systems',
        'TBA': 'TBA',
        'To Be Announced': 'To Be Announced',
        'Unassigned': 'Unassigned',
        'Monday': 'Monday',
        'Tuesday': 'Tuesday',
        'Wednesday': 'Wednesday',
        'Thursday': 'Thursday',
        'Friday': 'Friday',
        'Saturday': 'Saturday',
        'Sunday': 'Sunday',
        'N/A': 'N/A',
        'IMPORTANT': 'IMPORTANT',
        'INFO': 'INFO',
        'WARNING': 'WARNING',
        'Active': 'Active',
        'active': 'active',
        'Final': 'Final',
        'Midterm': 'Midterm',
        'Quiz': 'Quiz',
        'Practical': 'Practical',
        'Makeup': 'Makeup',
        'Final Exam': 'Final Exam',
        'Midterm Exam': 'Midterm Exam',
        'Quiz / Assessment': 'Quiz / Assessment',
        'Practical / Lab Exam': 'Practical / Lab Exam',
        'Makeup Exam': 'Makeup Exam',
        'lecture': 'lecture',
        'lab': 'lab',
        'Lecture': 'Lecture',
        'Lab': 'Lab',
        'Laboratory': 'Laboratory',
        'Standard Class': 'Standard Class',
        'scheduled': 'scheduled',
        'ready': 'ready',
        'Midterm Exam Schedule Released': 'Midterm Exam Schedule Released',
        'Lab sessions moved to Lab-2 this week': 'Lab sessions moved to Lab-2 this week',
        'Registration deadline: May 20': 'Registration deadline: May 20',
        'Manage Groups': 'Manage Groups',
        'Manage Rooms': 'Manage Rooms',
        'Manage Students': 'Manage Students',
        'Manage Teachers': 'Manage Teachers',
        'Manage Courses': 'Manage Subjects',
        'Manage Subjects': 'Manage Subjects',
        'Subject': 'Subject',
        'Subjects': 'Subjects',
        'Subject Name': 'Subject Name',
        'Subject Code': 'Subject Code',
        'System Settings': 'System Settings',
        'Full Generated Timetable': 'Full Generated Timetable',
        'Complete Master Timetable': 'Complete Master Timetable',
        'Role & Account Password Reset': 'Role & Account Password Reset',
        'Admin Password': 'Admin Password',
        'Select User Account': 'Select User Account',
        'Password Reset': 'Password Reset',
        'Reset PW': 'Reset PW',
        'Reset All Students': 'Reset All Students',
        'Reset All Teachers': 'Reset All Teachers',
        'Go to Builder': 'Go to Builder',
        'Qarabağ Universiteti': 'Karabakh University',
        'Rəhbərlik': 'Administration',
        'Kompüter Elmləri': 'Computer Science',
        'Riyaziyyat': 'Mathematics',
        'İnformasiya Texnologiyaları': 'Information Technology',
        'Proqram Mühəndisliyi': 'Software Engineering',
        'Kompüter Mühəndisliyi': 'Computer Engineering',
        'Əməliyyat Sistemləri': 'Operating Systems',
        'Məlumat Strukturları və Alqoritmlər': 'Data Structures and Algorithms',
        'Diskret Riyaziyyat': 'Discrete Mathematics',
        'Kompüter Qrafikası': 'Computer Graphics',
        'Relasiyalı Verilənlər Bazası': 'Relational Databases',
        'Mühazirə': 'Lecture',
        'Seminar': 'Seminar',
        'Laboratoriya': 'Laboratory',
        'Səhər': 'Morning',
        'Günorta': 'Afternoon',
        'Max Hours': 'Max Hours',
        'Lecture / Lab Hours': 'Lecture / Lab Hours',
        'Major': 'Major',
        'Shift': 'Shift',
        'Subgroup 1': 'Subgroup 1',
        'Subgroup 2': 'Subgroup 2',
        'Mühəndislik Fakültəsi': 'Faculty of Engineering',
        'İnformasiya Texnologiyaları və Kompüter Elmləri Fakültəsi': 'Faculty of IT & Computer Science',
        'Təbiət və Dəqiq Elmlər Fakültəsi': 'Faculty of Natural & Exact Sciences',
        'İqtisadiyyat və İdarəetmə Fakültəsi': 'Faculty of Economics & Management'
    },
    az: {
        'University Admin': 'Universitet Admini',
        'Admin': 'Admin',
        'EMM': 'EMM',
        'Computer Science': 'Kompüter Elmləri',
        'Information Technology': 'İnformasiya Texnologiyaları',
        'Mathematics': 'Riyaziyyat',
        'Physics': 'Fizika',
        'Engineering': 'Mühəndislik',
        'student': 'tələbə',
        'teacher': 'müəllim',
        'admin': 'admin',
        'Student': 'Tələbə',
        'Teacher': 'Müəllim',
        'Spring 2026': 'Yaz 2026',
        'Fall 2025': 'Payız 2025',
        'Fall 2026': 'Payız 2026',
        'Discrete Mathematics': 'Diskret Riyaziyyat',
        'Probability Theory and Statistics': 'Ehtimal Nəzəriyyəsi və Statistika',
        'Computer Graphics': 'Kompüter Qrafikası',
        'Data Analysis': 'Verilənlərin Analizi',
        'Web Engineering': 'Veb Mühəndisliyi',
        'Artificial Intelligence': 'Süni İntellekt',
        'Database Systems': 'Verilənlər Bazası Sistemləri',
        'TBA': 'Elan Ediləcək',
        'To Be Announced': 'Elan Ediləcək',
        'Unassigned': 'Təyin Edilməyib',
        'Monday': 'Bazar ertəsi',
        'Tuesday': 'Çərşənbə axşamı',
        'Wednesday': 'Çərşənbə',
        'Thursday': 'Cümə axşamı',
        'Friday': 'Cümə',
        'Saturday': 'Şənbə',
        'Sunday': 'Bazar',
        'N/A': 'Yoxdur',
        'IMPORTANT': 'VACİB',
        'INFO': 'MƏLUMAT',
        'WARNING': 'XƏBƏRDARLIQ',
        'Active': 'Aktiv',
        'active': 'aktiv',
        'Final': 'Yekun',
        'Midterm': 'Aralıq',
        'Quiz': 'Kollokvium',
        'Practical': 'Praktiki',
        'Makeup': 'Təkrar',
        'Final Exam': 'Yekun İmtahan',
        'Midterm Exam': 'Aralıq İmtahan',
        'Quiz / Assessment': 'Kollokvium / Qiymətləndirmə',
        'Practical / Lab Exam': 'Praktiki / Laboratoriya İmtahanı',
        'Makeup Exam': 'Təkrar İmtahan',
        'lecture': 'mühazirə',
        'lab': 'lab',
        'Lecture': 'Mühazirə',
        'Lab': 'Lab',
        'Laboratory': 'Laboratoriya',
        'Standard Class': 'Auditoriya',
        'scheduled': 'planlaşdırılıb',
        'ready': 'hazırdır',
        'Midterm Exam Schedule Released': 'Aralıq İmtahan Cədvəli Elan Edildi',
        'Lab sessions moved to Lab-2 this week': 'Bu həftə laboratoriya dərsləri Lab-2-yə keçirildi',
        'Registration deadline: May 20': 'Qeydiyyat üçün son tarix: 20 May',
        'Manage Groups': 'Qrupları İdarə Et',
        'Manage Rooms': 'Otaqları İdarə Et',
        'Manage Students': 'Tələbələri İdarə Et',
        'Manage Teachers': 'Müəllimləri İdarə Et',
        'Manage Courses': 'Fənləri İdarə Et',
        'Manage Subjects': 'Fənləri İdarə Et',
        'Subject': 'Fənn',
        'Subjects': 'Fənlər',
        'Subject Name': 'Fənn Adı',
        'Subject Code': 'Fənn Kodu',
        'System Settings': 'Sistem Tənzimləmələri',
        'Full Generated Timetable': 'Tam Yaradılmış Cədvəl',
        'Complete Master Timetable': 'Tam Master Cədvəl',
        'Role & Account Password Reset': 'Rol və Hesab Şifrə Sıfırlanması',
        'Admin Password': 'Admin Şifrəsi',
        'Select User Account': 'İstifadəçi Hesabını Seçin',
        'Password Reset': 'Şifrəni Sıfırla',
        'Reset PW': 'Şifrəni Sıfırla',
        'Reset All Students': 'Bütün Tələbələri Sıfırla',
        'Reset All Teachers': 'Bütün Müəllimləri Sıfırla',
        'Go to Builder': 'Yaradıcıya Keç',
        'Qarabağ Universiteti': 'Qarabağ Universiteti',
        'Karabakh University': 'Qarabağ Universiteti',
        'Rəhbərlik': 'Rəhbərlik',
        'Administration': 'Rəhbərlik',
        'Kompüter Elmləri': 'Kompüter Elmləri',
        'Riyaziyyat': 'Riyaziyyat',
        'İnformasiya Texnologiyaları': 'İnformasiya Texnologiyaları',
        'Proqram Mühəndisliyi': 'Proqram Mühəndisliyi',
        'Software Engineering': 'Proqram Mühəndisliyi',
        'Kompüter Mühəndisliyi': 'Kompüter Mühəndisliyi',
        'Computer Engineering': 'Kompüter Mühəndisliyi',
        'Əməliyyat Sistemləri': 'Əməliyyat Sistemləri',
        'Operating Systems': 'Əməliyyat Sistemləri',
        'Məlumat Strukturları və Alqoritmlər': 'Məlumat Strukturları və Alqoritmlər',
        'Data Structures and Algorithms': 'Məlumat Strukturları və Alqoritmlər',
        'Diskret Riyaziyyat': 'Diskret Riyaziyyat',
        'Kompüter Qrafikası': 'Kompüter Qrafikası',
        'Relasiyalı Verilənlər Bazası': 'Relasiyalı Verilənlər Bazası',
        'Relational Databases': 'Relasiyalı Verilənlər Bazası',
        'Mühazirə': 'Mühazirə',
        'Seminar': 'Seminar',
        'Laboratoriya': 'Laboratoriya',
        'Səhər': 'Səhər',
        'Morning': 'Səhər',
        'Günorta': 'Günorta',
        'Afternoon': 'Günorta',
        'Max Hours': 'Maks. Saat',
        'Lecture / Lab Hours': 'Mühazirə / Lab Saatı',
        'Major': 'İxtisas',
        'Shift': 'Növbə',
        'Subgroup 1': 'Altqrup 1',
        'Subgroup 2': 'Altqrup 2',
        'Mühəndislik Fakültəsi': 'Mühəndislik Fakültəsi',
        'Faculty of Engineering': 'Mühəndislik Fakültəsi',
        'İnformasiya Texnologiyaları və Kompüter Elmləri Fakültəsi': 'İnformasiya Texnologiyaları və Kompüter Elmləri Fakültəsi',
        'Faculty of IT & Computer Science': 'İnformasiya Texnologiyaları və Kompüter Elmləri Fakültəsi',
        'Təbiət və Dəqiq Elmlər Fakültəsi': 'Təbiət və Dəqiq Elmlər Fakültəsi',
        'Faculty of Natural & Exact Sciences': 'Təbiət və Dəqiq Elmlər Fakültəsi',
        'İqtisadiyyat və İdarəetmə Fakültəsi': 'İqtisadiyyat və İdarəetmə Fakültəsi',
        'Faculty of Economics & Management': 'İqtisadiyyat və İdarəetmə Fakültəsi'
    }
};

// Build reverse lookup of all English phrases -> Azerbaijani phrases
const phraseMapEnToAz = Object.assign({}, dynamicDict.az);
Object.keys(translations.en).forEach(k => {
    const enVal = translations.en[k];
    const azVal = translations.az[k];
    if (enVal && azVal) {
        phraseMapEnToAz[enVal] = azVal;
    }
});

let currentLang = localStorage.getItem('appLang') || 'en';

window.t = function (key, fallback) {
    if (translations[currentLang] && translations[currentLang][key]) {
        return translations[currentLang][key];
    }
    return fallback || key;
};

window.tDynamic = function (str) {
    if (str === null || str === undefined) return '';
    const trimmed = String(str).trim();
    if (!trimmed) return String(str);
    if (currentLang === 'en') {
        return dynamicDict.en[trimmed] || trimmed;
    }
    if (phraseMapEnToAz[trimmed]) {
        return phraseMapEnToAz[trimmed];
    }
    // Pattern translations for dynamic counts/labels in AZ
    return trimmed
        .replace(/^(\d+)\s+Students$/i, '$1 Tələbə')
        .replace(/^(\d+)\s+Teachers$/i, '$1 Müəllim')
        .replace(/^(\d+)\s+Courses$/i, '$1 Fənn')
        .replace(/^(\d+)\s+Groups$/i, '$1 Qrup')
        .replace(/^(\d+)\s+Subjects$/i, '$1 Fənn')
        .replace(/^(\d+)\s+Classes$/i, '$1 Dərs')
        .replace(/^(\d+)\s+Class$/i, '$1 Dərs')
        .replace(/^(\d+)\s+Total Classes$/i, '$1 Ümumi Dərs')
        .replace(/^(\d+)\s+Conflicts$/i, '$1 Münaqişə')
        .replace(/^(\d+)\s+session\(s\)$/i, '$1 dərs')
        .replace(/^(\d+)\s+files$/i, '$1 fayl')
        .replace(/^Year\s+(\d+)$/i, 'İl $1')
        .replace(/^All Dates\s*\((\d+)\)$/i, 'Bütün Tarixlər ($1)')
        .replace(/^All Groups\s*\((\d+)\)$/i, 'Bütün Qruplar ($1)')
        .replace(/^All Rooms\s*\((\d+)\)$/i, 'Bütün Otaqlar ($1)')
        .replace(/^(\d+)\s+Minutes\s*\(([^)]+)\)$/i, '$1 Dəqiqə ($2)')
        .replace(/^(\d+)\s+Days?\s+Rest Between Group Exams$/i, 'Qrup İmtahanları Arasında $1 Gün İstirahət')
        .replace(/^0 Days \(Same\/Consecutive days allowed\)$/i, '0 Gün (Ardıcıl günlərə icazə verilir)')
        .replace(/^Max\s+(\d+)\s+Exams?\s+per Day per Group$/i, 'Qrup üzrə Gündə Maksimum $1 İmtahan');
};

function applyTranslations(lang) {
    currentLang = lang;

    // 1. Elements with [data-i18n]
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        const val = translations[lang] && translations[lang][key];
        if (!val) return;

        if ((el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') && !el.hasAttribute('data-i18n-placeholder')) {
            if (el.hasAttribute('placeholder')) {
                el.placeholder = val;
            }
            return;
        }

        const icon = el.querySelector(':scope > i');
        if (icon && el.children.length === 1) {
            el.innerHTML = '';
            el.appendChild(icon);
            el.appendChild(document.createTextNode(' ' + val));
        } else if (el.children.length === 0) {
            el.textContent = val;
        }
    });

    // 2. Elements with [data-i18n-placeholder]
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        const val = translations[lang] && translations[lang][key];
        if (val) {
            el.placeholder = val;
        }
    });

    // 3. Elements with [data-i18n-dynamic]
    document.querySelectorAll('[data-i18n-dynamic]').forEach(el => {
        const originalText = el.getAttribute('data-original-text') || el.textContent.trim();
        if (!el.getAttribute('data-original-text')) {
            el.setAttribute('data-original-text', originalText);
        }
        const translated = lang === 'en' ? originalText : window.tDynamic(originalText);
        const icon = el.querySelector(':scope > i');
        if (icon && el.children.length === 1) {
            el.innerHTML = '';
            el.appendChild(icon);
            el.appendChild(document.createTextNode(' ' + translated));
        } else if (el.children.length === 0) {
            el.textContent = translated;
        }
    });

    // 4. Translate select <option> elements & unannotated leaf text blocks / placeholders
    document.querySelectorAll('option, th, label, button, a, h1, h2, h3, h4, span, p, strong').forEach(el => {
        if (el.hasAttribute('data-i18n') || el.hasAttribute('data-i18n-dynamic')) return;
        if (el.id === 'langToggle' || el.id === 'langToggleLogin' || el.closest('#langToggle, #langToggleLogin')) return;
        if (el.id === 'themeToggle' || el.id === 'themeToggleLogin' || el.closest('#themeToggle, #themeToggleLogin')) return;
        if (el.closest('#confirm-action-modal, #command-palette-modal, .pw-policy-box') || el.tagName === 'KBD') return;
        if (el.children.length > 0) return;
        const orig = el.getAttribute('data-orig-leaf') || el.textContent.trim();
        if (!orig) return;
        if (!el.getAttribute('data-orig-leaf')) {
            el.setAttribute('data-orig-leaf', orig);
        }
        el.textContent = lang === 'en' ? orig : window.tDynamic(orig);
    });

    document.querySelectorAll('input[placeholder], textarea[placeholder]').forEach(el => {
        if (el.hasAttribute('data-i18n') || el.hasAttribute('data-i18n-placeholder')) return;
        const orig = el.getAttribute('data-orig-ph') || el.getAttribute('placeholder') || '';
        if (!orig) return;
        if (!el.getAttribute('data-orig-ph')) {
            el.setAttribute('data-orig-ph', orig);
        }
        el.placeholder = lang === 'en' ? orig : window.tDynamic(orig);
    });

    // 5. Update Language Toggle Button Label
    document.querySelectorAll('#langToggle, #langToggleLogin').forEach(btn => {
        const span = btn.querySelector('span');
        if (span) {
            span.textContent = lang === 'en' ? 'AZ' : 'EN';
        }
    });

    document.documentElement.lang = lang;
    updateThemeToggleUI();
    window.dispatchEvent(new CustomEvent('stemm:langchange', { detail: { lang } }));
}

function getPreferredTheme() {
    const saved = localStorage.getItem('appTheme');
    if (saved === 'dark' || saved === 'light') return saved;
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        return 'dark';
    }
    return 'light';
}

function updateThemeToggleUI() {
    const theme = document.documentElement.getAttribute('data-theme') || getPreferredTheme();
    document.querySelectorAll('#themeToggle, #themeToggleLogin').forEach(btn => {
        const icon = btn.querySelector('i');
        const label = btn.querySelector('span');
        const isDark = theme === 'dark';
        if (icon) {
            icon.className = isDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
        }
        if (label) {
            label.textContent = isDark
                ? window.t('theme_light', 'Light')
                : window.t('theme_dark', 'Dark');
        }
        btn.setAttribute('aria-pressed', String(isDark));
    });
}

function applyTheme(theme, notify = false) {
    const next = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('appTheme', next);
    updateThemeToggleUI();
    if (notify && typeof showToast === 'function') {
        const msg = next === 'dark'
            ? window.t('theme_switched_dark', 'Dark mode enabled (eye comfort)')
            : window.t('theme_switched_light', 'Soft light mode enabled');
        showToast(msg, 'success');
    }
}

window.applyCurrentTranslations = function () {
    applyTranslations(currentLang);
};

document.addEventListener('DOMContentLoaded', () => {
    // Initialize Theme
    applyTheme(getPreferredTheme(), false);
    document.querySelectorAll('#themeToggle, #themeToggleLogin').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const current = document.documentElement.getAttribute('data-theme') || 'light';
            applyTheme(current === 'dark' ? 'light' : 'dark', true);
        });
    });

    // Sidebar, Workspace Switcher, Accordions & Command Palette
    initializeDashboardSidebar();

    // Dismissible flash alerts
    document.querySelectorAll('.alert-dismiss').forEach(btn => {
        btn.addEventListener('click', () => {
            const alertEl = btn.closest('.alert');
            if (alertEl) alertEl.remove();
        });
    });

    // Course Search/Filter (cards + count + empty state)
    const courseSearch = document.getElementById('courseSearch');
    if (courseSearch) {
        courseSearch.addEventListener('input', (e) => {
            const term = e.target.value.trim().toLowerCase();
            const cards = document.querySelectorAll('.course-card');
            let visible = 0;

            cards.forEach(card => {
                const text = card.innerText.toLowerCase();
                const match = !term || text.includes(term);
                card.style.display = match ? 'flex' : 'none';
                if (match) visible++;
            });

            const countBadge = document.getElementById('course-count-badge');
            if (countBadge) {
                countBadge.textContent = visible;
            }
            const emptyState = document.getElementById('course-search-empty');
            if (emptyState) {
                emptyState.hidden = visible > 0 || cards.length === 0;
            }
        });
    }

    // Timetable Generator Form (DB mode)
    const generateBtn = document.getElementById('btn-generate-timetable');
    if (generateBtn) {
        generateBtn.addEventListener('click', async () => {
            const semester = document.getElementById('semester')?.value || 'Spring 2026';
            const maxPerDay = document.getElementById('max_per_day')?.value || 3;
            const startHour = document.getElementById('start_hour')?.value || 9;
            const endHour = document.getElementById('end_hour')?.value || 17;

            const originalText = generateBtn.innerHTML;
            generateBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating...';
            generateBtn.disabled = true;

            try {
                const response = await fetch('/admin/generate-timetable', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        semester: semester,
                        max_per_day: maxPerDay,
                        start_hour: startHour,
                        end_hour: endHour
                    })
                });

                const data = await response.json();

                if (data.success) {
                    showToast(`Success! Generated ${data.count} timetable entries.`, 'success');

                    const statEntries = document.getElementById('stat-entries');
                    const statConflicts = document.getElementById('stat-conflicts');
                    if (statEntries) statEntries.innerText = data.count;
                    if (statConflicts) statConflicts.innerText = data.conflicts;

                    setTimeout(() => {
                        window.location.reload();
                    }, 1200);
                } else {
                    showToast('Failed to generate timetable.', 'error');
                }
            } catch (error) {
                console.error(error);
                showToast('An error occurred during generation.', 'error');
            } finally {
                generateBtn.innerHTML = originalText;
                generateBtn.disabled = false;
            }
        });
    }

    initializeExcelTimetableBuilder();
    initializeAdminTools();
    initializePasswordToggles();
    initializePasswordPolicies();
    initializeConfirmModal();
    initializeCollapsiblePanels();
    initializeCompetencySearch();

    // Initialize Language
    applyTranslations(currentLang);

    // Language Toggle Click
    document.querySelectorAll('#langToggle, #langToggleLogin').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            currentLang = currentLang === 'en' ? 'az' : 'en';
            localStorage.setItem('appLang', currentLang);
            applyTranslations(currentLang);

            if (typeof showToast === 'function') {
                showToast(currentLang === 'az' ? 'Dil dəyişdirildi (AZ)' : 'Language changed (EN)', 'success');
            }
        });
    });
});

function initializeExcelTimetableBuilder() {
    const zone = document.getElementById('upload-zone');
    if (!zone) return;

    const fileInput = document.getElementById('excel-file-input');
    const btnAnalyze = document.getElementById('btn-analyze');
    const btnGenerate = document.getElementById('btn-generate');
    const btnExport = document.getElementById('btn-export');
    const btnClearFile = document.getElementById('btn-clear-file');
    const btnClearResults = document.getElementById('btn-clear-results');
    const btnToggleView = document.getElementById('btn-toggle-view');
    const btnReuseLast = document.getElementById('btn-reuse-last');
    const generatingStatus = document.getElementById('generating-status');
    const state = { pendingFile: null, uploadedFilename: null, currentView: 'table' };

    zone.addEventListener('click', () => fileInput.click());
    zone.addEventListener('keydown', (event) => {
        if (event.key === 'Enter' || event.key === ' ') {
            event.preventDefault();
            fileInput.click();
        }
    });
    zone.addEventListener('dragover', (event) => {
        event.preventDefault();
        zone.classList.add('upload-zone-active');
    });
    zone.addEventListener('dragleave', () => zone.classList.remove('upload-zone-active'));
    zone.addEventListener('drop', (event) => {
        event.preventDefault();
        zone.classList.remove('upload-zone-active');
        if (event.dataTransfer.files.length) {
            handleSelectedFile(event.dataTransfer.files[0]);
        }
    });
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) {
            handleSelectedFile(fileInput.files[0]);
        }
    });

    if (btnClearFile) btnClearFile.addEventListener('click', clearFile);
    if (btnAnalyze) btnAnalyze.addEventListener('click', uploadAndAnalyze);
    if (btnGenerate) btnGenerate.addEventListener('click', generateTimetable);
    if (btnExport) btnExport.addEventListener('click', () => { window.location.href = '/admin/export-timetable'; });
    if (btnClearResults) btnClearResults.addEventListener('click', clearResults);
    if (btnToggleView) btnToggleView.addEventListener('click', toggleView);
    if (btnReuseLast) {
        btnReuseLast.addEventListener('click', () => {
            state.uploadedFilename = btnReuseLast.dataset.filename;
            state.pendingFile = null;
            showFilePreview(state.uploadedFilename);
            btnAnalyze.disabled = false;
            showToast('Previous upload selected for analysis.', 'success');
        });
    }

    function setBuilderStep(stepNum) {
        const steps = document.querySelectorAll('.builder-step[data-step]');
        if (!steps.length) return;
        steps.forEach(el => {
            const n = parseInt(el.dataset.step, 10);
            el.classList.toggle('is-done', n < stepNum);
            el.classList.toggle('is-active', n === stepNum);
        });
    }

    function handleSelectedFile(file) {
        const isExcel = /\.(xlsx|xls)$/i.test(file.name);
        if (!isExcel) {
            showToast('Only .xlsx and .xls files are allowed.', 'error');
            return;
        }
        state.pendingFile = file;
        state.uploadedFilename = null;
        showFilePreview(file.name);
        btnAnalyze.disabled = false;
        document.getElementById('analysis-section').hidden = true;
        document.getElementById('results-section').hidden = true;
        renderLatestGeneratedPanel([], 'No timetable has been generated for the latest uploaded file yet.');
        btnExport.hidden = true;
        setBuilderStep(1);
    }

    function showFilePreview(filename) {
        document.getElementById('file-name-label').textContent = filename;
        document.getElementById('file-preview').hidden = false;
        const icon = zone.querySelector('.upload-zone-icon');
        const text = zone.querySelector('.upload-zone-text');
        if (icon) icon.hidden = true;
        if (text) text.hidden = true;
        zone.classList.add('has-file');
    }

    function clearFile(event) {
        if (event) event.stopPropagation();
        state.pendingFile = null;
        state.uploadedFilename = null;
        fileInput.value = '';
        document.getElementById('file-preview').hidden = true;
        const icon = zone.querySelector('.upload-zone-icon');
        const text = zone.querySelector('.upload-zone-text');
        if (icon) icon.hidden = false;
        if (text) text.hidden = false;
        zone.classList.remove('has-file');
        btnAnalyze.disabled = true;
        document.getElementById('analysis-section').hidden = true;
        clearResults();
        setBuilderStep(1);
    }

    async function uploadAndAnalyze() {
        setButtonLoading(btnAnalyze, true, 'Uploading...');
        try {
            if (state.pendingFile) {
                const formData = new FormData();
                formData.append('file', state.pendingFile);
                const uploadData = await fetchJson('/admin/upload-excel', { method: 'POST', body: formData });
                if (!uploadData.success) {
                    throw new Error(uploadData.error || 'Upload failed.');
                }
                state.uploadedFilename = uploadData.filename;
                state.pendingFile = null;
                renderLatestGeneratedPanel([], 'No timetable has been generated for the latest uploaded file yet.');
                if (uploadData.message) {
                    showToast(uploadData.message, 'success');
                }
            }

            if (!state.uploadedFilename) {
                throw new Error('Please select an Excel file first.');
            }

            setButtonLoading(btnAnalyze, true, 'Analyzing...');
            const analysisData = await fetchJson('/admin/analyze-excel', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filename: state.uploadedFilename })
            });

            if (!analysisData.success) {
                throw new Error(analysisData.error || 'Analysis failed.');
            }

            renderAnalysis(analysisData);
            renderLatestGeneratedPanel([], 'No timetable has been generated for the latest uploaded file yet.');
            showToast(analysisData.can_generate ? 'Excel analyzed successfully.' : 'Excel analyzed with issues.', analysisData.can_generate ? 'success' : 'error');
        } catch (error) {
            showToast(error.message, 'error');
        } finally {
            setButtonLoading(btnAnalyze, false, `<i class="fa-solid fa-magnifying-glass-chart"></i> <span data-i18n="analyze_excel">${escapeHtml(window.t('analyze_excel', 'Analyze Excel'))}</span>`);
        }
    }

    function renderAnalysis(data) {
        const summary = data.summary || {};
        const cards = [
            { label: window.t('nav_teachers', 'Teachers'), value: summary.teachers || 0, icon: 'fa-chalkboard-user' },
            { label: window.t('nav_rooms', 'Rooms'), value: summary.rooms || 0, icon: 'fa-door-open' },
            { label: window.t('nav_courses', 'Subjects'), value: summary.courses || 0, icon: 'fa-book-open' },
            { label: window.t('nav_groups', 'Groups'), value: summary.groups || 0, icon: 'fa-users' },
            { label: 'Time Slots', value: summary.time_slots || 0, icon: 'fa-clock' },
            { label: 'Warnings', value: summary.warnings || 0, icon: 'fa-triangle-exclamation' }
        ];

        document.getElementById('summary-cards').innerHTML = cards.map(card => `
            <div class="summary-stat-card">
                <div class="summary-stat-icon"><i class="fa-solid ${card.icon}"></i></div>
                <div class="summary-stat-body">
                    <div class="summary-stat-value">${escapeHtml(card.value)}</div>
                    <div class="summary-stat-label">${escapeHtml(card.label)}</div>
                </div>
            </div>
        `).join('');

        renderValidationPanel(data.errors || [], data.warnings || []);
        document.getElementById('analysis-section').hidden = false;
        btnGenerate.disabled = !data.can_generate;
        if (!data.can_generate) {
            btnGenerate.title = 'Fix validation errors before generating.';
        } else {
            btnGenerate.removeAttribute('title');
        }
        setBuilderStep(2);
        window.applyCurrentTranslations();
    }

    function renderValidationPanel(errors, warnings) {
        const panel = document.getElementById('validation-panel');
        const header = document.getElementById('validation-header');
        const list = document.getElementById('validation-list');
        panel.hidden = false;

        if (errors.length) {
            panel.className = 'validation-panel validation-panel-error';
            header.innerHTML = `<i class="fa-solid fa-circle-xmark"></i> ${errors.length} issue(s) found. Please fix them before generating.`;
        } else if (warnings.length) {
            panel.className = 'validation-panel validation-panel-warning';
            header.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> ${warnings.length} warning(s) found. Generation can continue.`;
        } else {
            panel.className = 'validation-panel validation-panel-success';
            header.innerHTML = '<i class="fa-solid fa-circle-check"></i> All checks passed. Ready to generate.';
        }

        const errorItems = errors.map(item => validationItem(item, 'error'));
        const warningItems = warnings.map(item => validationItem(item, 'warning'));
        list.innerHTML = [...errorItems, ...warningItems].join('');
    }

    function validationItem(message, type) {
        const icon = type === 'error' ? 'fa-circle-xmark' : 'fa-triangle-exclamation';
        return `<li class="validation-item validation-${type}">
            <i class="fa-solid ${icon}"></i>
            <span>${escapeHtml(message)}</span>
        </li>`;
    }

    async function generateTimetable() {
        if (!state.uploadedFilename) {
            showToast('Analyze an Excel file first.', 'error');
            return;
        }

        setButtonLoading(btnGenerate, true, 'Generating...');
        generatingStatus.hidden = false;
        try {
            const result = await fetchJson('/admin/generate-from-excel', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filename: state.uploadedFilename })
            });

            if (!result.success) {
                if (result.errors || result.warnings) {
                    renderValidationPanel(result.errors || [], result.warnings || []);
                }
                throw new Error(result.error || 'Generation failed.');
            }

            renderResults(result);
            showToast(`Timetable generated. ${result.summary.scheduled_sessions} sessions scheduled.`, 'success');
        } catch (error) {
            showToast(error.message, 'error');
        } finally {
            setButtonLoading(btnGenerate, false, `<i class="fa-solid fa-wand-magic-sparkles"></i> <span data-i18n="generate_optimal_timetable">${escapeHtml(window.t('generate_optimal_timetable', 'Generate Optimal Timetable'))}</span>`);
            generatingStatus.hidden = true;
        }
    }

    function renderResults(data) {
        const summary = data.summary || {};
        const resultCards = [
            { label: 'Scheduled Sessions', value: summary.scheduled_sessions || 0, icon: 'fa-calendar-check', cardCls: 'result-stat-primary', iconCls: '' },
            { label: 'Unresolved Sessions', value: summary.unresolved_sessions || 0, icon: 'fa-calendar-xmark', cardCls: 'result-stat-warning', iconCls: 'stat-icon-amber' },
            { label: 'Conflicts', value: summary.conflict_count || 0, icon: 'fa-triangle-exclamation', cardCls: 'result-stat-danger', iconCls: 'stat-icon-rose' },
            { label: 'Optimization Score', value: `${summary.optimization_score || 0}%`, icon: 'fa-gauge-high', cardCls: 'result-stat-info', iconCls: 'stat-icon-blue' }
        ];
        document.getElementById('result-summary-cards').innerHTML = resultCards.map(card => `
            <div class="stat-card result-stat-card ${card.cardCls}">
                <div class="stat-icon ${card.iconCls}"><i class="fa-solid ${card.icon}"></i></div>
                <div class="stat-details">
                    <h3>${escapeHtml(card.label)}</h3>
                    <p>${escapeHtml(card.value)}</p>
                </div>
            </div>
        `).join('');

        const timetable = data.timetable || [];
        renderTimetableTable(timetable);
        renderWeeklyGrid(timetable);
        renderLatestGeneratedPanel(timetable);
        renderConflicts(data.conflicts || []);
        document.getElementById('results-section').hidden = false;
        btnExport.hidden = false;
        setBuilderStep(3);
        window.applyCurrentTranslations();
        const latestPanel = document.getElementById('latest-generated-panel');
        (latestPanel || document.getElementById('results-section')).scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function getSortedTimetableEntries(entries) {
        const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
        return [...entries].sort((a, b) => {
            const dayCompare = days.indexOf(a.day) - days.indexOf(b.day);
            return dayCompare || String(a.start_time).localeCompare(String(b.start_time));
        });
    }

    function groupAndSubgroupBadges(entry) {
        let html = `<span class="badge badge-info">${escapeHtml(entry.group_name)}</span>`;
        if (entry.subgroup) {
            const sgSize = entry.subgroup_size ? ` (${escapeHtml(entry.subgroup_size)})` : '';
            html += ` <span class="badge lab-room-badge"><i class="fa-solid fa-people-arrows"></i> <span data-i18n-dynamic="true">${escapeHtml(entry.subgroup)}</span>${sgSize}</span>`;
        }
        return html;
    }

    function renderTimetableTable(entries) {
        const sorted = getSortedTimetableEntries(entries);
        const tbody = document.getElementById('result-tbody');
        if (!sorted.length) {
            tbody.innerHTML = '<tr><td colspan="8" class="empty-table-message">No scheduled sessions were generated.</td></tr>';
            return;
        }

        tbody.innerHTML = sorted.map(entry => `
            <tr>
                <td><span class="badge badge-primary" data-i18n-dynamic="true">${escapeHtml(entry.day)}</span></td>
                <td>${escapeHtml(entry.start_time)} - ${escapeHtml(entry.end_time)}</td>
                <td>
                    <span class="badge badge-primary">${escapeHtml(entry.course_id)}</span>
                    <strong data-i18n-dynamic="true">${escapeHtml(entry.course_name)}</strong>
                    ${entry.credits ? `<span class="badge badge-info">${escapeHtml(entry.credits)} cr</span>` : ''}
                </td>
                <td>${escapeHtml(entry.teacher_name)}</td>
                <td>${roomBadge(entry)}</td>
                <td>${groupAndSubgroupBadges(entry)}</td>
                <td><span class="badge ${entry.course_type === 'lab' ? 'badge-warning' : 'badge-primary'}" data-i18n-dynamic="true">${escapeHtml(entry.course_type)}</span></td>
                <td><span class="badge badge-success"><i class="fa-solid fa-check"></i> <span data-i18n-dynamic="true">${escapeHtml(entry.status)}</span></span></td>
            </tr>
        `).join('');
    }

    function renderLatestGeneratedPanel(entries, emptyMessage = 'No scheduled sessions were generated.') {
        const panel = document.getElementById('latest-generated-panel');
        const tbody = document.getElementById('latest-generated-tbody');
        const count = document.getElementById('latest-generated-count');
        const actions = document.getElementById('latest-generated-actions');
        if (!panel || !tbody) return;

        const sorted = getSortedTimetableEntries(entries);
        panel.hidden = false;
        if (actions) {
            actions.hidden = sorted.length === 0;
        }
        if (count) {
            count.textContent = `${sorted.length} ${sorted.length === 1 ? 'Class' : 'Classes'}`;
        }

        if (!sorted.length) {
            tbody.innerHTML = `<tr><td colspan="8" class="empty-table-message">${escapeHtml(emptyMessage)}</td></tr>`;
            return;
        }

        tbody.innerHTML = sorted.map(entry => {
            const courseType = entry.course_type || 'lecture';
            const status = entry.status || 'scheduled';
            return `
                <tr>
                    <td><span class="badge badge-primary" data-i18n-dynamic="true">${escapeHtml(entry.day)}</span></td>
                    <td>${escapeHtml(entry.start_time)} - ${escapeHtml(entry.end_time)}</td>
                    <td>
                        <span class="badge badge-primary">${escapeHtml(entry.course_id)}</span>
                        <strong data-i18n-dynamic="true">${escapeHtml(entry.course_name)}</strong>
                        ${entry.credits ? `<span class="badge badge-info">${escapeHtml(entry.credits)} cr</span>` : ''}
                    </td>
                    <td>${escapeHtml(entry.teacher_name)}</td>
                    <td>${roomBadge(entry)}</td>
                    <td>${groupAndSubgroupBadges(entry)}</td>
                    <td><span class="badge ${courseType === 'lab' ? 'badge-warning' : 'badge-primary'}" data-i18n-dynamic="true">${escapeHtml(courseType)}</span></td>
                    <td><span class="badge badge-success"><i class="fa-solid fa-check"></i> <span data-i18n-dynamic="true">${escapeHtml(status)}</span></span></td>
                </tr>
            `;
        }).join('');
    }

    function roomBadge(entry) {
        if (entry.course_type === 'lab') {
            return `<span class="badge lab-room-badge"><i class="fa-solid fa-flask"></i> ${escapeHtml(entry.room_name)}</span>`;
        }
        return escapeHtml(entry.room_name);
    }

    function renderWeeklyGrid(entries) {
        const container = document.getElementById('weekly-grid-container');
        const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
        const slots = Array.from(new Set(entries.map(entry => `${entry.start_time}|${entry.end_time}`))).sort();
        const bySlotDay = {};
        entries.forEach(entry => {
            const key = `${entry.day}|${entry.start_time}|${entry.end_time}`;
            bySlotDay[key] = bySlotDay[key] || [];
            bySlotDay[key].push(entry);
        });

        if (!slots.length) {
            container.innerHTML = '<div class="weekly-grid-empty">No scheduled lessons to preview.</div>';
            container.style.gridTemplateColumns = '1fr';
            return;
        }

        container.style.gridTemplateColumns = `96px repeat(${days.length}, minmax(150px, 1fr))`;
        let html = `<div class="wg-header wg-corner" data-i18n="time">${escapeHtml(window.t('time', 'Time'))}</div>`;
        days.forEach(day => { html += `<div class="wg-header" data-i18n-dynamic="true">${escapeHtml(day)}</div>`; });

        slots.forEach(slot => {
            const [start, end] = slot.split('|');
            html += `<div class="wg-time">${escapeHtml(start)}<span>${escapeHtml(end)}</span></div>`;
            days.forEach(day => {
                const items = bySlotDay[`${day}|${start}|${end}`] || [];
                html += `<div class="wg-cell">${items.map(entry => `
                    <div class="wg-class ${entry.course_type === 'lab' ? 'wg-class-lab' : ''}">
                        <div class="wg-class-code">${escapeHtml(entry.course_id)}${entry.credits ? ` (${escapeHtml(entry.credits)} cr)` : ''}</div>
                        <div class="wg-class-name" data-i18n-dynamic="true">${escapeHtml(entry.course_name)}</div>
                        <div class="wg-class-meta"><i class="fa-solid fa-user"></i>${escapeHtml(entry.teacher_name)}</div>
                        <div class="wg-class-meta"><i class="fa-solid fa-door-open"></i>${escapeHtml(entry.room_name)} <span>${escapeHtml(entry.group_name)}${entry.subgroup ? ` - ${escapeHtml(entry.subgroup)}` : ''}</span></div>
                    </div>
                `).join('')}</div>`;
            });
        });
        container.innerHTML = html;
    }

    function renderConflicts(conflicts) {
        const panel = document.getElementById('conflict-panel');
        const list = document.getElementById('conflict-list');
        const badge = document.getElementById('conflict-count-badge');
        if (!conflicts.length) {
            panel.hidden = true;
            return;
        }
        panel.hidden = false;
        badge.textContent = `${conflicts.length} conflict(s)`;
        list.innerHTML = conflicts.map(conflict => `
            <li class="conflict-item">
                <i class="fa-solid fa-triangle-exclamation"></i>
                <span><strong>${escapeHtml(conflict.course_id)} - ${escapeHtml(conflict.course_name || '')}</strong>: ${escapeHtml(conflict.reason)}</span>
            </li>
        `).join('');
    }

    function toggleView() {
        const tableView = document.getElementById('table-view');
        const gridView = document.getElementById('grid-view');
        const icon = document.getElementById('view-toggle-icon');
        const text = document.getElementById('view-toggle-text');

        if (state.currentView === 'table') {
            tableView.hidden = true;
            gridView.hidden = false;
            icon.className = 'fa-solid fa-table';
            text.setAttribute('data-i18n', 'table_view');
            text.textContent = window.t('table_view', 'Table View');
            state.currentView = 'grid';
        } else {
            gridView.hidden = true;
            tableView.hidden = false;
            icon.className = 'fa-solid fa-calendar-week';
            text.setAttribute('data-i18n', 'weekly_grid');
            text.textContent = window.t('weekly_grid', 'Weekly Grid');
            state.currentView = 'table';
        }
    }

    function clearResults() {
        document.getElementById('results-section').hidden = true;
        btnExport.hidden = true;
        document.getElementById('result-summary-cards').innerHTML = '';
        document.getElementById('result-tbody').innerHTML = '';
        document.getElementById('weekly-grid-container').innerHTML = '';
        document.getElementById('conflict-panel').hidden = true;
    }
}

function initializeAdminTools() {
    const filterInputs = document.querySelectorAll('.admin-filter-input');
    filterInputs.forEach(input => {
        input.addEventListener('input', () => applyAdminFilters(input.dataset.adminFilterTarget));
    });

    document.querySelectorAll('.admin-click-row[data-detail-target]').forEach(row => {
        row.addEventListener('click', event => {
            if (event.target.closest('button, a, input, select, textarea, label, form')) return;
            const target = document.getElementById(row.dataset.detailTarget);
            if (!target) return;
            target.hidden = !target.hidden;
            row.classList.toggle('is-open', !target.hidden);
        });
    });

    document.querySelectorAll('[data-nested-target]').forEach(button => {
        button.addEventListener('click', event => {
            event.stopPropagation();
            const target = document.getElementById(button.dataset.nestedTarget);
            if (!target) return;
            target.hidden = !target.hidden;
        });
    });
}

function applyAdminFilters(scope) {
    if (!scope) return;
    const inputs = Array.from(document.querySelectorAll(`.admin-filter-input[data-admin-filter-target="${scope}"]`));
    const rows = Array.from(document.querySelectorAll(`.admin-data-row[data-filter-scope="${scope}"]`));
    let visibleCount = 0;

    rows.forEach(row => {
        const visible = inputs.every(input => {
            const value = input.value.trim().toLowerCase();
            if (!value) return true;
            const field = input.dataset.adminFilterField;
            return String(row.dataset[field] || '').toLowerCase().includes(value);
        });
        row.hidden = !visible;
        if (visible) visibleCount++;
        if (!visible && row.dataset.detailTarget) {
            const detail = document.getElementById(row.dataset.detailTarget);
            if (detail) detail.hidden = true;
            row.classList.remove('is-open');
        }
    });

    // Empty state row inside matching table tbody
    const firstRow = rows[0];
    if (firstRow && firstRow.parentElement) {
        const tbody = firstRow.parentElement;
        let emptyRow = tbody.querySelector(`.table-empty-row[data-empty-scope="${scope}"]`);
        if (visibleCount === 0 && rows.length > 0) {
            if (!emptyRow) {
                const table = tbody.closest('table');
                const colCount = table ? table.querySelectorAll('thead th').length : 8;
                emptyRow = document.createElement('tr');
                emptyRow.className = 'table-empty-row';
                emptyRow.setAttribute('data-empty-scope', scope);
                emptyRow.innerHTML = `<td colspan="${colCount}"><i class="fa-solid fa-magnifying-glass" style="margin-right: 6px;"></i><span data-i18n="no_matching_records">${escapeHtml(window.t('no_matching_records', 'No matching records found.'))}</span></td>`;
                tbody.appendChild(emptyRow);
            }
            emptyRow.hidden = false;
        } else if (emptyRow) {
            emptyRow.hidden = true;
        }
    }

    // Live filter status bar ("Showing X of Y" + Clear Filters)
    const hasActiveFilter = inputs.some(input => input.value.trim().length > 0);
    const filterBar = inputs[0]?.closest('.admin-filter-bar');
    const host = filterBar?.closest('.filter-toolbar') || filterBar?.parentElement;
    if (host && filterBar) {
        let statusBar = host.querySelector(`.filter-status-bar[data-status-scope="${scope}"]`);
        if (hasActiveFilter) {
            if (!statusBar) {
                statusBar = document.createElement('div');
                statusBar.className = 'filter-status-bar';
                statusBar.setAttribute('data-status-scope', scope);
                filterBar.insertAdjacentElement('afterend', statusBar);
            }
            statusBar.hidden = false;
            statusBar.innerHTML = `
                <span><i class="fa-solid fa-filter text-primary" style="margin-right: 6px;"></i>${escapeHtml(window.t('showing_count', 'Showing'))} <strong>${visibleCount}</strong> ${escapeHtml(window.t('of_count', 'of'))} <strong>${rows.length}</strong></span>
                <button type="button" class="btn btn-outline btn-sm" data-clear-scope="${escapeHtml(scope)}">
                    <i class="fa-solid fa-rotate-left"></i> ${escapeHtml(window.t('clear_filters', 'Clear Filters'))}
                </button>
            `;
            statusBar.querySelector('[data-clear-scope]')?.addEventListener('click', () => {
                inputs.forEach(inp => { inp.value = ''; });
                applyAdminFilters(scope);
            });
        } else if (statusBar) {
            statusBar.hidden = true;
        }
    }
}

function initializePasswordToggles() {
    document.querySelectorAll('input[type="password"]').forEach(input => {
        if (input.closest('.password-field-wrap')) return;
        const wrap = document.createElement('div');
        wrap.className = 'password-field-wrap';
        input.parentNode.insertBefore(wrap, input);
        wrap.appendChild(input);

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'password-toggle-btn';
        btn.setAttribute('aria-label', window.t('toggle_password_aria', 'Toggle password visibility'));
        btn.innerHTML = '<i class="fa-regular fa-eye"></i>';
        btn.addEventListener('click', () => {
            const isHidden = input.type === 'password';
            input.type = isHidden ? 'text' : 'password';
            btn.innerHTML = isHidden
                ? '<i class="fa-regular fa-eye-slash"></i>'
                : '<i class="fa-regular fa-eye"></i>';
        });
        wrap.appendChild(btn);
    });
}

function updateCollapsibleToggleUI(panel) {
    if (!panel) return;
    const isCollapsed = panel.classList.contains('is-collapsed');
    const toggleBtn = panel.querySelector('.panel-collapsible-toggle');
    if (toggleBtn) {
        toggleBtn.setAttribute('aria-expanded', String(!isCollapsed));
        const label = toggleBtn.querySelector('[data-toggle-label]');
        if (label) {
            const openText = toggleBtn.dataset.openLabel || window.t('show_form', 'Add New');
            const closeText = toggleBtn.dataset.closeLabel || window.t('hide_form', 'Hide Form');
            label.textContent = isCollapsed ? openText : closeText;
        }
    }
}

window.openCollapsiblePanel = function (panelId, isEditing = false) {
    const panel = document.getElementById(panelId);
    if (!panel) return;
    panel.classList.remove('is-collapsed');
    panel.classList.toggle('is-editing', Boolean(isEditing));
    updateCollapsibleToggleUI(panel);
};

window.closeCollapsiblePanel = function (panelId) {
    const panel = document.getElementById(panelId);
    if (!panel) return;
    panel.classList.add('is-collapsed');
    panel.classList.remove('is-editing');
    updateCollapsibleToggleUI(panel);
};

window.toggleCollapsiblePanel = function (panelId) {
    const panel = document.getElementById(panelId);
    if (!panel) return;
    const willOpen = panel.classList.contains('is-collapsed');
    panel.classList.toggle('is-collapsed', !willOpen);
    if (!willOpen) panel.classList.remove('is-editing');
    updateCollapsibleToggleUI(panel);
};

function initializeCollapsiblePanels() {
    document.querySelectorAll('.panel-collapsible[data-collapsible-panel]').forEach(panel => {
        updateCollapsibleToggleUI(panel);
        const header = panel.querySelector('.panel-collapsible-header');
        if (header) {
            header.addEventListener('click', (e) => {
                if (e.target.closest('a, input, select, form')) return;
                window.toggleCollapsiblePanel(panel.id);
            });
        }
    });
}

window.syncCompetencyCheckedStyles = function (container) {
    const root = typeof container === 'string' ? document.getElementById(container) : container;
    if (!root) return;
    root.querySelectorAll('.competency-option').forEach(opt => {
        const cb = opt.querySelector('input[type="checkbox"]');
        opt.classList.toggle('is-checked', Boolean(cb && cb.checked));
    });
};

function initializeCompetencySearch() {
    document.querySelectorAll('input[data-competency-search]').forEach(input => {
        const gridId = input.dataset.competencySearch;
        const grid = document.getElementById(gridId);
        if (!grid) return;

        input.addEventListener('input', () => {
            const q = input.value.trim().toLowerCase();
            grid.querySelectorAll('.competency-option').forEach(opt => {
                const match = !q || opt.innerText.toLowerCase().includes(q);
                opt.hidden = !match;
            });
        });

        grid.addEventListener('change', (e) => {
            if (e.target.matches('input[type="checkbox"]')) {
                window.syncCompetencyCheckedStyles(grid);
            }
        });
        window.syncCompetencyCheckedStyles(grid);
    });
}

window.buildPortalWeeklyGrid = function (itemSelector, gridContainerId) {
    const container = document.getElementById(gridContainerId);
    if (!container) return;
    const items = Array.from(document.querySelectorAll(itemSelector));
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
    const entries = items
        .filter(el => el.style.display !== 'none' && !el.hidden)
        .map(el => ({
            day: el.dataset.dayLabel || '',
            start: el.dataset.timeStart || '',
            end: el.dataset.timeEnd || '',
            code: el.dataset.code || '',
            title: el.dataset.title || '',
            meta1: el.dataset.meta1 || '',
            meta2: el.dataset.meta2 || '',
            isLab: el.dataset.isLab === '1'
        }));

    const slots = Array.from(new Set(entries.map(e => `${e.start}|${e.end}`))).filter(s => s !== '|').sort();
    if (!slots.length) {
        container.innerHTML = `<div class="weekly-grid-empty">${escapeHtml(window.t('no_matching_records', 'No matching records found.'))}</div>`;
        container.style.gridTemplateColumns = '1fr';
        return;
    }

    const byKey = {};
    entries.forEach(e => {
        const k = `${e.day.toLowerCase()}|${e.start}|${e.end}`;
        byKey[k] = byKey[k] || [];
        byKey[k].push(e);
    });

    container.style.gridTemplateColumns = `96px repeat(${days.length}, minmax(150px, 1fr))`;
    let html = `<div class="wg-header wg-corner">${escapeHtml(window.t('time', 'Time'))}</div>`;
    days.forEach(d => {
        html += `<div class="wg-header">${escapeHtml(window.tDynamic ? window.tDynamic(d) : d)}</div>`;
    });

    slots.forEach(slot => {
        const [start, end] = slot.split('|');
        html += `<div class="wg-time">${escapeHtml(start)}<span>${escapeHtml(end)}</span></div>`;
        days.forEach(d => {
            const list = byKey[`${d.toLowerCase()}|${start}|${end}`] || [];
            html += `<div class="wg-cell">${list.map(e => `
                <div class="wg-class ${e.isLab ? 'wg-class-lab' : ''}">
                    <div class="wg-class-code">${escapeHtml(e.code)}</div>
                    <div class="wg-class-name">${escapeHtml(e.title)}</div>
                    ${e.meta1 ? `<div class="wg-class-meta"><i class="fa-solid fa-door-open"></i>${escapeHtml(e.meta1)}</div>` : ''}
                    ${e.meta2 ? `<div class="wg-class-meta"><i class="fa-solid fa-user"></i>${escapeHtml(e.meta2)}</div>` : ''}
                </div>
            `).join('')}</div>`;
        });
    });

    container.innerHTML = html;
};

async function fetchJson(url, options) {
    const response = await fetch(url, options);
    const text = await response.text();
    let data;
    try {
        data = JSON.parse(text);
    } catch (error) {
        throw new Error('Server returned an unexpected response.');
    }
    if (!response.ok) {
        throw new Error(data.error || 'Request failed.');
    }
    return data;
}

function setButtonLoading(button, loading, content) {
    if (!button) return;
    if (loading) {
        button.dataset.previousContent = button.innerHTML;
        button.disabled = true;
        button.innerHTML = `<span class="spinner-inline"></span> ${content}`;
    } else {
        button.disabled = false;
        button.innerHTML = content || button.dataset.previousContent || button.innerHTML;
    }
}

function escapeHtml(value) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return String(value ?? '').replace(/[&<>"']/g, char => map[char]);
}

function showToast(message, type = 'success') {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    const icon = type === 'success' ? 'fa-circle-check' : 'fa-circle-exclamation';
    toast.className = `toast-notification toast-${type === 'success' ? 'success' : 'error'}`;
    toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${escapeHtml(message)}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.classList.add('toast-hide');
        setTimeout(() => toast.remove(), 250);
    }, 3500);
}

function initializeConfirmModal() {
    const modal = document.getElementById('confirm-action-modal');
    const titleEl = document.getElementById('confirm-modal-title');
    const msgEl = document.getElementById('confirm-modal-message');
    const itemEl = document.getElementById('confirm-modal-item');
    const cancelBtn = document.getElementById('confirm-modal-cancel');
    const okBtn = document.getElementById('confirm-modal-ok');
    let pendingForm = null;
    let pendingSubmitter = null;

    function closeModal() {
        if (!modal) return;
        modal.classList.remove('is-open');
        modal.setAttribute('aria-hidden', 'true');
        pendingForm = null;
        pendingSubmitter = null;
    }

    function openModal(form, submitter) {
        pendingForm = form;
        pendingSubmitter = submitter || null;
        const titleKey = form.dataset.confirmTitleKey || 'confirm_delete_title';
        const msgKey = form.dataset.confirmMsgKey || 'confirm_delete_message';
        const btnKey = form.dataset.confirmBtnKey || 'confirm_delete_btn';
        const itemLabel = (form.dataset.confirmItem || '').trim();

        if (titleEl) titleEl.textContent = window.t(titleKey, 'Confirm Deletion');
        if (msgEl) msgEl.textContent = window.t(msgKey, 'Are you sure you want to delete this item? This action cannot be undone.');
        if (okBtn) {
            const iconHtml = '<i class="fa-solid fa-trash"></i> ';
            okBtn.innerHTML = iconHtml + escapeHtml(window.t(btnKey, 'Yes, Delete'));
        }
        if (itemEl) {
            if (itemLabel) {
                itemEl.textContent = itemLabel;
                itemEl.hidden = false;
            } else {
                itemEl.hidden = true;
            }
        }
        modal.classList.add('is-open');
        modal.setAttribute('aria-hidden', 'false');
        if (cancelBtn) cancelBtn.focus();
    }

    if (modal) {
        if (cancelBtn) cancelBtn.addEventListener('click', closeModal);
        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal();
        });
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && modal.classList.contains('is-open')) {
                closeModal();
            }
        });
        if (okBtn) {
            okBtn.addEventListener('click', () => {
                const formToSubmit = pendingForm;
                const submitter = pendingSubmitter;
                if (!formToSubmit) {
                    closeModal();
                    return;
                }
                formToSubmit.dataset.confirmApproved = '1';
                if (submitter && submitter.name) {
                    let hiddenSubmit = formToSubmit.querySelector('input[data-confirm-submitter="1"]');
                    if (!hiddenSubmit) {
                        hiddenSubmit = document.createElement('input');
                        hiddenSubmit.type = 'hidden';
                        hiddenSubmit.setAttribute('data-confirm-submitter', '1');
                        formToSubmit.appendChild(hiddenSubmit);
                    }
                    hiddenSubmit.name = submitter.name;
                    hiddenSubmit.value = submitter.value || '';
                }
                closeModal();
                HTMLFormElement.prototype.submit.call(formToSubmit);
            });
        }
    }

    document.addEventListener('submit', (e) => {
        const form = e.target;
        if (!form || form.tagName !== 'FORM') return;
        if (form.dataset.confirmApproved === '1') return;

        const action = form.getAttribute('action') || '';
        const isDeleteAction =
            form.hasAttribute('data-confirm') ||
            form.hasAttribute('data-confirm-delete') ||
            /\/delete(\/|$)/i.test(action) ||
            Boolean(form.querySelector('button[type="submit"] .fa-trash'));

        if (!isDeleteAction) return;

        if (!modal) {
            const fallbackMsg = window.t(form.dataset.confirmMsgKey || 'confirm_delete_message', 'Are you sure you want to delete this item?');
            if (!window.confirm(fallbackMsg)) {
                e.preventDefault();
            }
            return;
        }

        e.preventDefault();
        openModal(form, e.submitter || null);
    });
}

function initializePasswordPolicies() {
    const inputs = Array.from(document.querySelectorAll('input[data-password-policy="true"]'));
    if (!inputs.length) return;
    const encoder = new TextEncoder();

    inputs.forEach(input => {
        const form = input.closest('form');
        const confirmSelector = input.dataset.confirmInput || '';
        const confirmInput = confirmSelector ? document.querySelector(confirmSelector) : null;
        const emailRaw = (input.dataset.userEmail || '').trim().toLowerCase();
        const emailLocal = emailRaw.includes('@') ? emailRaw.split('@')[0].trim() : '';
        const isOptional = input.dataset.policyOptional === 'true';

        const box = document.createElement('div');
        box.className = 'pw-policy-box';

        const rules = [
            { id: 'len', key: 'pw_rule_len', fallback: 'At least 8 characters (max 72)', test: v => v.length >= 8 && encoder.encode(v).length <= 72 },
            { id: 'upper', key: 'pw_rule_upper', fallback: 'One uppercase letter (A–Z)', test: v => /[A-Z]/.test(v) },
            { id: 'lower', key: 'pw_rule_lower', fallback: 'One lowercase letter (a–z)', test: v => /[a-z]/.test(v) },
            { id: 'digit', key: 'pw_rule_digit', fallback: 'One number (0–9)', test: v => /[0-9]/.test(v) },
            { id: 'special', key: 'pw_rule_special', fallback: 'One special character (!@#$...)', test: v => /[^A-Za-z0-9\s]/.test(v) },
            { id: 'nospace', key: 'pw_rule_nospace', fallback: 'No spaces allowed', test: v => v.length > 0 && !/\s/.test(v) }
        ];
        if (emailLocal.length >= 3) {
            rules.push({
                id: 'noemail',
                key: 'pw_rule_noemail',
                fallback: 'Must not contain email username',
                test: v => v.length > 0 && !v.toLowerCase().includes(emailLocal)
            });
        }
        if (confirmInput) {
            rules.push({
                id: 'match',
                key: 'pw_rule_match',
                fallback: 'Passwords match',
                test: v => v.length > 0 && confirmInput.value === v
            });
        }

        function renderStructure() {
            box.innerHTML = `
                <div class="pw-strength-header">
                    <span>${escapeHtml(window.t('pw_strength_label', 'Password strength'))}</span>
                    <span class="pw-strength-label"></span>
                </div>
                <div class="pw-strength-track">
                    <div class="pw-strength-seg"></div>
                    <div class="pw-strength-seg"></div>
                    <div class="pw-strength-seg"></div>
                    <div class="pw-strength-seg"></div>
                </div>
                <ul class="pw-policy-list">
                    ${rules.map(r => `
                        <li class="pw-policy-item" data-rule-id="${r.id}">
                            <i class="fa-regular fa-circle"></i>
                            <span>${escapeHtml(window.t(r.key, r.fallback))}</span>
                        </li>
                    `).join('')}
                </ul>
            `;
        }

        renderStructure();
        const anchor = input.closest('.password-field-wrap') || input;
        anchor.insertAdjacentElement('afterend', box);

        function evaluate(markErrors = false) {
            const val = input.value || '';
            const segs = Array.from(box.querySelectorAll('.pw-strength-seg'));
            const strengthLabel = box.querySelector('.pw-strength-label');
            let metCount = 0;
            let allOk = true;

            rules.forEach(r => {
                const met = r.test(val);
                if (met) metCount++;
                else allOk = false;
                const item = box.querySelector(`.pw-policy-item[data-rule-id="${r.id}"]`);
                if (item) {
                    item.classList.toggle('is-met', met);
                    item.classList.toggle('is-error', Boolean(markErrors && !met));
                    const icon = item.querySelector('i');
                    if (icon) {
                        icon.className = met ? 'fa-solid fa-circle-check' : 'fa-regular fa-circle';
                    }
                }
            });

            // 4-segment visual meter based on core complexity rules
            const coreChecks = ['len', 'upper', 'lower', 'digit', 'special', 'nospace'];
            const coreScore = coreChecks.filter(id => {
                const r = rules.find(x => x.id === id);
                return r && r.test(val);
            }).length;

            let level = '';
            let activeSegs = 0;
            let text = '';
            if (val.length > 0) {
                if (coreScore <= 2) {
                    level = 'is-weak'; activeSegs = 1; text = window.t('pw_strength_weak', 'Weak');
                } else if (coreScore <= 4) {
                    level = 'is-fair'; activeSegs = 2; text = window.t('pw_strength_fair', 'Fair');
                } else if (coreScore === 5) {
                    level = 'is-good'; activeSegs = 3; text = window.t('pw_strength_good', 'Good');
                } else {
                    level = 'is-strong'; activeSegs = 4; text = window.t('pw_strength_strong', 'Strong');
                }
            }

            segs.forEach((seg, idx) => {
                seg.className = 'pw-strength-seg' + (idx < activeSegs && level ? ` ${level}` : '');
            });
            if (strengthLabel) {
                strengthLabel.className = 'pw-strength-label' + (level ? ` ${level}` : '');
                strengthLabel.textContent = text;
            }
            return allOk;
        }

        input.addEventListener('input', () => evaluate(false));
        if (confirmInput) {
            confirmInput.addEventListener('input', () => evaluate(false));
        }
        window.addEventListener('stemm:langchange', () => {
            renderStructure();
            evaluate(false);
        });

        if (form) {
            form.addEventListener('submit', (e) => {
                const submitter = e.submitter;
                if (submitter && submitter.value === 'reset_default') return;
                if (isOptional && !(input.value || '').trim()) return;
                const ok = evaluate(true);
                if (!ok) {
                    e.preventDefault();
                    input.focus();
                    showToast(window.t('pw_policy_failed_toast', 'Please satisfy all password security requirements.'), 'error');
                }
            });
        }

        evaluate(false);
    });
}

window.exportSubjectsWithFilters = function (baseUrl, format = 'xlsx') {
    const params = new URLSearchParams();
    params.set('format', format);

    const codeInput = document.querySelector('.admin-filter-input[data-admin-filter-target="courses"][data-admin-filter-field="code"]');
    const nameInput = document.querySelector('.admin-filter-input[data-admin-filter-target="courses"][data-admin-filter-field="name"]');
    const facInput = document.querySelector('.admin-filter-input[data-admin-filter-target="courses"][data-admin-filter-field="faculty"]');
    const portalSearch = document.getElementById('courseSearch');

    if (codeInput && codeInput.value.trim()) params.set('code', codeInput.value.trim());
    if (nameInput && nameInput.value.trim()) params.set('name', nameInput.value.trim());
    if (facInput && facInput.value.trim()) params.set('faculty', facInput.value.trim());
    if (portalSearch && portalSearch.value.trim()) params.set('q', portalSearch.value.trim());

    window.location.href = `${baseUrl}?${params.toString()}`;
};

function initializeDashboardSidebar() {
    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;

    const toggleBtn = document.getElementById('sidebar-toggle');
    const backdrop = document.getElementById('sidebar-backdrop');
    const switcher = document.getElementById('sidebar-switcher');
    const switcherBtn = document.getElementById('sidebar-switcher-btn');
    const switcherMenu = document.getElementById('sidebar-switcher-menu');
    const settingsLink = document.getElementById('sidebar-settings-link');

    // 1. OS-aware keyboard shortcut labels (⌘ on macOS, Ctrl on Windows/Linux)
    const platformHint = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || navigator.userAgent || '';
    const isMac = /mac/i.test(platformHint);
    document.querySelectorAll('[data-shortcut-key]').forEach(el => {
        const key = el.dataset.shortcutKey || 'K';
        el.textContent = isMac ? `⌘${key}` : `Ctrl ${key}`;
    });

    // 2. Desktop collapse & mobile drawer toggle
    const isMobileViewport = () => window.innerWidth <= 768;

    const updateToggleAria = () => {
        if (!toggleBtn) return;
        const expanded = isMobileViewport()
            ? sidebar.classList.contains('show')
            : document.documentElement.getAttribute('data-sidebar-collapsed') !== 'true';
        toggleBtn.setAttribute('aria-expanded', String(expanded));
    };

    const closeMobileDrawer = () => {
        sidebar.classList.remove('show');
        if (backdrop) backdrop.classList.remove('show');
        updateToggleAria();
    };

    const toggleSidebar = () => {
        if (isMobileViewport()) {
            const willOpen = !sidebar.classList.contains('show');
            sidebar.classList.toggle('show', willOpen);
            if (backdrop) backdrop.classList.toggle('show', willOpen);
            updateToggleAria();
        } else {
            const isCollapsed = document.documentElement.getAttribute('data-sidebar-collapsed') === 'true';
            if (isCollapsed) {
                document.documentElement.removeAttribute('data-sidebar-collapsed');
                localStorage.setItem('sidebarCollapsed', 'false');
            } else {
                document.documentElement.setAttribute('data-sidebar-collapsed', 'true');
                localStorage.setItem('sidebarCollapsed', 'true');
            }
            updateToggleAria();
        }
    };

    if (toggleBtn) {
        toggleBtn.addEventListener('click', toggleSidebar);
    }
    if (backdrop) {
        backdrop.addEventListener('click', closeMobileDrawer);
    }
    document.addEventListener('click', (e) => {
        if (isMobileViewport() && sidebar.classList.contains('show')) {
            if (!sidebar.contains(e.target) && (!toggleBtn || !toggleBtn.contains(e.target))) {
                closeMobileDrawer();
            }
        }
    });
    window.addEventListener('resize', () => {
        if (!isMobileViewport() && sidebar.classList.contains('show')) {
            closeMobileDrawer();
        } else {
            updateToggleAria();
        }
    });
    updateToggleAria();

    // 3. Workspace / Portal Switcher Popover
    const setSwitcherOpen = (open) => {
        if (!switcherMenu || !switcherBtn) return;
        switcherMenu.hidden = !open;
        switcherBtn.setAttribute('aria-expanded', String(open));
    };

    if (switcherBtn && switcherMenu) {
        switcherBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            setSwitcherOpen(switcherMenu.hidden);
        });
        document.addEventListener('click', (e) => {
            if (!switcherMenu.hidden && switcher && !switcher.contains(e.target)) {
                setSwitcherOpen(false);
            }
        });
        switcherMenu.querySelectorAll('[data-switcher-action="toggle-theme"]').forEach(btn => {
            btn.addEventListener('click', () => {
                setSwitcherOpen(false);
                document.getElementById('themeToggle')?.click();
            });
        });
        switcherMenu.querySelectorAll('[data-switcher-action="toggle-lang"]').forEach(btn => {
            btn.addEventListener('click', () => {
                setSwitcherOpen(false);
                document.getElementById('langToggle')?.click();
            });
        });
    }

    // 4. Collapsible Nested Nav Groups
    let savedGroups = {};
    try {
        savedGroups = JSON.parse(localStorage.getItem('sidebarNavGroups') || '{}') || {};
    } catch (err) {
        savedGroups = {};
    }

    document.querySelectorAll('.nav-group-toggle[data-nav-group]').forEach(btn => {
        const parent = btn.closest('.nav-parent');
        const groupId = btn.dataset.navGroup;
        if (!parent || !groupId) return;

        const hasActive = parent.dataset.hasActive === 'true';
        const shouldOpen = hasActive ? true : savedGroups[groupId] !== false;
        parent.classList.toggle('is-open', shouldOpen);
        btn.setAttribute('aria-expanded', String(shouldOpen));

        btn.addEventListener('click', () => {
            const nextOpen = !parent.classList.contains('is-open');
            parent.classList.toggle('is-open', nextOpen);
            btn.setAttribute('aria-expanded', String(nextOpen));
            savedGroups[groupId] = nextOpen;
            try {
                localStorage.setItem('sidebarNavGroups', JSON.stringify(savedGroups));
            } catch (err) {}
        });
    });

    // 5. Command Palette Modal (⌘K / Ctrl+K)
    const cmdModal = document.getElementById('command-palette-modal');
    const cmdInput = document.getElementById('cmd-input');
    const cmdResults = document.getElementById('cmd-results');
    const cmdEmpty = document.getElementById('cmd-empty');
    const cmdEscBtn = document.getElementById('cmd-esc-btn');
    const cmdCloseBtn = document.getElementById('cmd-close-btn');

    let filteredItems = [];
    let selectedIndex = 0;

    const buildCmdItems = () => {
        const items = [];
        sidebar.querySelectorAll('a.nav-item[data-cmd-item="true"]').forEach(link => {
            const labelEl = link.querySelector('.nav-label');
            const title = (labelEl ? labelEl.textContent : link.textContent).trim();
            const href = link.getAttribute('href');
            if (!title || !href) return;
            const sectionRaw = link.dataset.cmdSection || '';
            const section = sectionRaw
                ? (window.tDynamic ? window.tDynamic(sectionRaw) : sectionRaw)
                : window.t('cmd_section_nav', 'Navigation');
            const iconSvg = link.querySelector('.nav-icon')?.outerHTML || '';
            items.push({
                title,
                section,
                iconHtml: iconSvg,
                action: () => { window.location.href = href; }
            });
        });

        // Admin Settings quick-jump anchors when available
        const settingsHref = settingsLink?.getAttribute('href') || '';
        if (settingsHref.includes('/admin/settings')) {
            const settingsIcon = settingsLink.querySelector('.nav-icon')?.outerHTML || '';
            const settingsSection = window.t('nav_settings', 'Settings');
            [
                { key: 'settings_jump_uni', fallback: 'University', hash: '#uni-settings-panel' },
                { key: 'settings_jump_pub', fallback: 'Publication', hash: '#publication-controls-panel' },
                { key: 'settings_jump_deadline', fallback: 'Deadline', hash: '#availability-deadline-panel' },
                { key: 'settings_jump_slots', fallback: 'Timeslots', hash: '#timeslots-panel' },
                { key: 'settings_jump_faculties', fallback: 'Faculties', hash: '#faculties-panel' },
                { key: 'settings_jump_passwords', fallback: 'Passwords', hash: '#password-reset-panel' }
            ].forEach(anchor => {
                items.push({
                    title: `${settingsSection}: ${window.t(anchor.key, anchor.fallback)}`,
                    section: settingsSection,
                    iconHtml: settingsIcon,
                    action: () => { window.location.href = `${settingsHref}${anchor.hash}`; }
                });
            });
        }

        // Quick Actions
        const actionsSection = window.t('cmd_section_actions', 'Quick Actions');
        const themeIcon = switcherMenu?.querySelector('[data-switcher-action="toggle-theme"] svg')?.outerHTML || '';
        const langIcon = switcherMenu?.querySelector('[data-switcher-action="toggle-lang"] svg')?.outerHTML || '';
        const sidebarIcon = toggleBtn?.querySelector('.toggle-icon-close')?.outerHTML || '';
        items.push(
            {
                title: window.t('switcher_toggle_theme', 'Toggle Theme'),
                section: actionsSection,
                iconHtml: themeIcon,
                action: () => document.getElementById('themeToggle')?.click()
            },
            {
                title: window.t('switcher_switch_lang', 'Switch Language (EN / AZ)'),
                section: actionsSection,
                iconHtml: langIcon,
                action: () => document.getElementById('langToggle')?.click()
            },
            {
                title: window.t('cmd_action_toggle_sidebar', 'Toggle Sidebar'),
                section: actionsSection,
                iconHtml: sidebarIcon,
                action: () => toggleSidebar()
            }
        );

        return items;
    };

    const renderCmdResults = () => {
        if (!cmdResults || !cmdEmpty) return;
        const query = (cmdInput?.value || '').trim().toLowerCase();
        const all = buildCmdItems();
        filteredItems = all.filter(item =>
            !query ||
            item.title.toLowerCase().includes(query) ||
            item.section.toLowerCase().includes(query)
        );

        if (!filteredItems.length) {
            cmdResults.innerHTML = '';
            cmdResults.hidden = true;
            cmdEmpty.hidden = false;
            selectedIndex = -1;
            return;
        }

        cmdResults.hidden = false;
        cmdEmpty.hidden = true;
        if (selectedIndex < 0 || selectedIndex >= filteredItems.length) {
            selectedIndex = 0;
        }

        let html = '';
        let lastSection = '';
        filteredItems.forEach((item, idx) => {
            if (item.section !== lastSection) {
                html += `<div class="cmd-section-title">${escapeHtml(item.section)}</div>`;
                lastSection = item.section;
            }
            html += `
                <button type="button" class="cmd-item ${idx === selectedIndex ? 'is-selected' : ''}" data-cmd-idx="${idx}" role="option" aria-selected="${idx === selectedIndex}">
                    <span class="cmd-item-left">
                        <span class="cmd-item-icon">${item.iconHtml}</span>
                        <span class="cmd-item-title">${escapeHtml(item.title)}</span>
                    </span>
                    <span class="cmd-item-tag">${escapeHtml(item.section)}</span>
                </button>
            `;
        });
        cmdResults.innerHTML = html;

        cmdResults.querySelectorAll('.cmd-item').forEach(btn => {
            btn.addEventListener('click', () => {
                const idx = parseInt(btn.dataset.cmdIdx || '-1', 10);
                const chosen = filteredItems[idx];
                closeCommandPalette();
                if (chosen) chosen.action();
            });
            btn.addEventListener('mouseenter', () => {
                const idx = parseInt(btn.dataset.cmdIdx || '0', 10);
                selectedIndex = idx;
                updateCmdSelection();
            });
        });
    };

    const updateCmdSelection = () => {
        if (!cmdResults) return;
        const buttons = cmdResults.querySelectorAll('.cmd-item');
        buttons.forEach(btn => {
            const idx = parseInt(btn.dataset.cmdIdx || '-1', 10);
            const active = idx === selectedIndex;
            btn.classList.toggle('is-selected', active);
            btn.setAttribute('aria-selected', String(active));
            if (active) {
                btn.scrollIntoView({ block: 'nearest' });
            }
        });
    };

    const openCommandPalette = () => {
        if (!cmdModal) return;
        setSwitcherOpen(false);
        cmdModal.hidden = false;
        selectedIndex = 0;
        if (cmdInput) {
            cmdInput.value = '';
        }
        renderCmdResults();
        setTimeout(() => cmdInput?.focus(), 10);
    };

    const closeCommandPalette = () => {
        if (!cmdModal) return;
        cmdModal.hidden = true;
    };

    document.querySelectorAll('[data-open-cmd="true"]').forEach(trigger => {
        trigger.addEventListener('click', (e) => {
            e.preventDefault();
            openCommandPalette();
        });
    });

    if (cmdInput) {
        cmdInput.addEventListener('input', () => {
            selectedIndex = 0;
            renderCmdResults();
        });
        cmdInput.addEventListener('keydown', (e) => {
            if (!filteredItems.length) return;
            if (e.key === 'ArrowDown') {
                e.preventDefault();
                selectedIndex = (selectedIndex + 1) % filteredItems.length;
                updateCmdSelection();
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                selectedIndex = (selectedIndex - 1 + filteredItems.length) % filteredItems.length;
                updateCmdSelection();
            } else if (e.key === 'Enter') {
                e.preventDefault();
                const chosen = filteredItems[selectedIndex];
                closeCommandPalette();
                if (chosen) chosen.action();
            }
        });
    }

    if (cmdModal) {
        cmdModal.addEventListener('click', (e) => {
            if (e.target === cmdModal) closeCommandPalette();
        });
    }
    if (cmdEscBtn) cmdEscBtn.addEventListener('click', closeCommandPalette);
    if (cmdCloseBtn) cmdCloseBtn.addEventListener('click', closeCommandPalette);

    window.addEventListener('stemm:langchange', () => {
        if (cmdModal && !cmdModal.hidden) {
            renderCmdResults();
        }
    });

    document.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            if (cmdModal && !cmdModal.hidden) {
                closeCommandPalette();
            } else {
                openCommandPalette();
            }
            return;
        }
        if ((e.metaKey || e.ctrlKey) && e.key === ',') {
            if (e.target && e.target.closest('input, textarea, select, [contenteditable="true"]')) {
                return;
            }
            const href = settingsLink?.getAttribute('href');
            if (href) {
                e.preventDefault();
                window.location.href = href;
            }
            return;
        }
        if (e.key === 'Escape') {
            if (cmdModal && !cmdModal.hidden) {
                closeCommandPalette();
            } else if (switcherMenu && !switcherMenu.hidden) {
                setSwitcherOpen(false);
            } else if (sidebar.classList.contains('show')) {
                closeMobileDrawer();
            }
        }
    });
}
