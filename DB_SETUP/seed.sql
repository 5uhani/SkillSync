-- SkillSync fresh seed script for backend_schema.sql
-- WARNING: THIS DELETES ALL EXISTING APPLICATION DATA.
-- Demo password for ALL seeded users: SkillSync@123
-- Password hash is Werkzeug-compatible scrypt.

BEGIN;

TRUNCATE TABLE
    notifications, certifications, milestones, goals, roadmap_items, roadmaps,
    course_skills, courses, training_feedback, session_participants,
    training_modules, training_sessions, training_requests, sme_profiles,
    project_skill_requirements, project_members, projects,
    skill_validations, user_skills, skills, skill_categories,
    user_roles, users, roles, locations, departments
RESTART IDENTITY CASCADE;

INSERT INTO roles (role_name) VALUES
('ADMIN'), ('EMPLOYEE'), ('MANAGER'), ('SME');

INSERT INTO departments (department_name, description) VALUES
('Engineering','Software engineering and technology'),
('Human Resources','People and human resources'),
('Finance','Finance and accounting'),
('Operations','Business operations');

INSERT INTO locations (location_name, city, state, country) VALUES
('Chennai Office','Chennai','Tamil Nadu','India'),
('Bangalore Office','Bangalore','Karnataka','India'),
('Hyderabad Office','Hyderabad','Telangana','India');

INSERT INTO skill_categories (category_name, description) VALUES
('Programming','Programming languages and development'),
('Web Development','Frontend and backend web technologies'),
('Cloud & DevOps','Cloud, containers and DevOps'),
('Database','Database technologies'),
('AI & Machine Learning','AI, ML and generative AI'),
('Soft Skills','Communication and leadership');

INSERT INTO skills (category_id,skill_name,description,max_level,is_active)
SELECT sc.category_id,x.skill_name,x.description,5,TRUE
FROM (VALUES
('Programming','Python','Python programming'),
('Programming','Java','Java programming'),
('Programming','JavaScript','JavaScript programming'),
('Web Development','React','React frontend development'),
('Web Development','Flask','Python Flask backend development'),
('Cloud & DevOps','Git','Version control with Git'),
('Cloud & DevOps','AWS','Amazon Web Services'),
('Cloud & DevOps','Azure','Microsoft Azure'),
('Cloud & DevOps','Docker','Containerization with Docker'),
('Cloud & DevOps','Kubernetes','Container orchestration'),
('Database','PostgreSQL','PostgreSQL database'),
('Database','MySQL','MySQL database'),
('AI & Machine Learning','Machine Learning','Machine learning fundamentals'),
('AI & Machine Learning','Deep Learning','Deep learning'),
('AI & Machine Learning','Generative AI','Generative AI and LLM concepts'),
('Soft Skills','Communication','Professional communication'),
('Soft Skills','Leadership','Leadership skills')
) AS x(category_name,skill_name,description)
JOIN skill_categories sc ON sc.category_name=x.category_name;

-- Same scrypt hash is valid for the demo password for all seeded users.
INSERT INTO users
(employee_code,full_name,email,password_hash,department_id,location_id,experience_level,is_active)
SELECT x.employee_code,x.full_name,x.email,
'scrypt:32768:8:1$5c40d77512384485324eee257fbda600$aecc2b80d66c03ce584f9757b26b3217dee1270e9e6b357c4f2f592ded7b71fcc6da58e3a7564b3addf07c9af142e0c2f8278df19b039b2fcef725119cab3dcd',
d.department_id,l.location_id,x.experience_level,TRUE
FROM (VALUES
('ADM001','System Administrator','admin@skillsync.local','Senior','Engineering','Chennai Office'),
('MGR001','Arun Kumar','arun.manager@skillsync.local','Senior','Engineering','Chennai Office'),
('EMP001','Rahul Raj','rahul.employee@skillsync.local','Intermediate','Engineering','Chennai Office'),
('EMP002','Sneha Iyer','sneha.employee@skillsync.local','Beginner','Human Resources','Bangalore Office'),
('SME001','Ravi Menon','ravi.sme@skillsync.local','Expert','Engineering','Bangalore Office'),
('EMP003','Karthik S','karthik.employee@skillsync.local','Beginner','Engineering','Chennai Office'),
('EMP004','Priya Nair','priya.employee@skillsync.local','Intermediate','Engineering','Bangalore Office'),
('EMP005','Vignesh Kumar','vignesh.employee@skillsync.local','Intermediate','Operations','Hyderabad Office'),
('EMP006','Ananya Rao','ananya.employee@skillsync.local','Beginner','Human Resources','Bangalore Office'),
('EMP007','Sanjay Patel','sanjay.employee@skillsync.local','Senior','Finance','Chennai Office'),
('EMP008','Divya Menon','divya.employee@skillsync.local','Intermediate','Engineering','Hyderabad Office'),
('EMP009','Arjun Sharma','arjun.employee@skillsync.local','Senior','Operations','Chennai Office'),
('EMP010','Meera Krishnan','meera.employee@skillsync.local','Beginner','Finance','Bangalore Office'),
('EMP011','Naveen Kumar','naveen.employee@skillsync.local','Intermediate','Engineering','Chennai Office'),
('EMP012','Aishwarya Iyer','aishwarya.employee@skillsync.local','Beginner','Human Resources','Hyderabad Office'),
('MGR002','Lakshmi Priya','lakshmi.manager@skillsync.local','Senior','Engineering','Bangalore Office'),
('MGR003','Vikram Singh','vikram.manager@skillsync.local','Senior','Operations','Hyderabad Office'),
('SME002','Neha Sharma','neha.sme@skillsync.local','Expert','Engineering','Chennai Office'),
('SME003','Aditya Menon','aditya.sme@skillsync.local','Expert','Engineering','Bangalore Office'),
('SME004','Kavya Reddy','kavya.sme@skillsync.local','Expert','Finance','Hyderabad Office'),
('SME005','Suresh Kumar','suresh.sme@skillsync.local','Expert','Operations','Chennai Office'),
('SME006','Divya Sharma','divya.sme@skillsync.local','Expert','Human Resources','Bangalore Office')
) AS x(employee_code,full_name,email,experience_level,department_name,location_name)
JOIN departments d ON d.department_name=x.department_name
JOIN locations l ON l.location_name=x.location_name;

INSERT INTO user_roles(user_id,role_id)
SELECT u.user_id,r.role_id
FROM users u CROSS JOIN roles r
WHERE (u.employee_code='ADM001' AND r.role_name='ADMIN')
   OR (u.employee_code='MGR001' AND r.role_name IN ('EMPLOYEE','MANAGER'))
   OR (u.employee_code IN
       ('EMP001','EMP002','EMP003','EMP004','EMP005','EMP006',
        'EMP007','EMP008','EMP009','EMP010','EMP011','EMP012')
       AND r.role_name='EMPLOYEE')
   OR (u.employee_code='SME001' AND r.role_name IN ('EMPLOYEE','SME'))
   OR (u.employee_code IN ('MGR002','MGR003') AND r.role_name IN ('EMPLOYEE','MANAGER'))
   OR (u.employee_code IN ('SME002','SME003','SME004','SME005','SME006') AND r.role_name IN ('EMPLOYEE','SME'));

INSERT INTO user_skills
(user_id,skill_id,self_level,validated_level,target_level,validation_status,is_sme,years_experience)
SELECT u.user_id,s.skill_id,x.self_level,x.validated_level,x.target_level,
       x.validation_status,x.is_sme,x.years_experience
FROM (VALUES
('EMP001','Python',3,3,5,'VALIDATED',FALSE,2.5),
('EMP001','Flask',3,3,4,'VALIDATED',FALSE,2.0),
('EMP001','PostgreSQL',2,2,4,'VALIDATED',FALSE,1.5),
('EMP001','Git',4,4,5,'VALIDATED',FALSE,3.0),
('EMP002','JavaScript',2,NULL,4,'NOT_VALIDATED',FALSE,1.0),
('EMP002','React',2,NULL,4,'NOT_VALIDATED',FALSE,0.8),
('MGR001','Python',4,4,5,'VALIDATED',FALSE,5.0),
('MGR001','Leadership',5,5,5,'VALIDATED',FALSE,7.0),
('SME001','Python',5,5,5,'VALIDATED',TRUE,8.0),
('SME001','Machine Learning',5,5,5,'VALIDATED',TRUE,7.0),
('SME001','Generative AI',4,4,5,'VALIDATED',TRUE,4.0),
('EMP003','Python',2,NULL,4,'NOT_VALIDATED',FALSE,0.5),
('EMP003','Git',2,NULL,4,'NOT_VALIDATED',FALSE,0.5),
('EMP004','React',3,3,5,'VALIDATED',FALSE,2.0),
('EMP004','JavaScript',3,3,5,'VALIDATED',FALSE,2.5),
('EMP005','Java',3,3,4,'VALIDATED',FALSE,2.0),
('EMP005','Git',3,3,4,'VALIDATED',FALSE,2.0),
('EMP006','Communication',4,4,5,'VALIDATED',FALSE,3.0),
('EMP006','Leadership',2,NULL,4,'NOT_VALIDATED',FALSE,1.0),
('EMP007','PostgreSQL',3,3,5,'VALIDATED',FALSE,3.0),
('EMP007','Python',2,2,4,'VALIDATED',FALSE,1.5),
('EMP008','Flask',3,3,5,'VALIDATED',FALSE,2.0),
('EMP008','Docker',2,NULL,4,'NOT_VALIDATED',FALSE,1.0),
('EMP009','AWS',4,4,5,'VALIDATED',FALSE,4.0),
('EMP009','Docker',4,4,5,'VALIDATED',FALSE,3.5),
('EMP010','MySQL',2,NULL,4,'NOT_VALIDATED',FALSE,1.0),
('EMP010','Communication',3,3,4,'VALIDATED',FALSE,2.0),
('EMP011','Java',3,3,5,'VALIDATED',FALSE,2.5),
('EMP011','JavaScript',2,NULL,4,'NOT_VALIDATED',FALSE,1.0),
('EMP012','Communication',4,4,5,'VALIDATED',FALSE,3.0),
('EMP012','React',2,NULL,4,'NOT_VALIDATED',FALSE,0.8),
('MGR002','Python',4,4,5,'VALIDATED',FALSE,6.0),
('MGR002','Leadership',5,5,5,'VALIDATED',FALSE,8.0),
('MGR002','AWS',4,4,5,'VALIDATED',FALSE,5.0),
('MGR003','Leadership',5,5,5,'VALIDATED',FALSE,9.0),
('MGR003','Communication',5,5,5,'VALIDATED',FALSE,9.0),
('MGR003','Docker',3,3,4,'VALIDATED',FALSE,4.0),
('SME002','Python',5,5,5,'VALIDATED',TRUE,9.0),
('SME002','Flask',5,5,5,'VALIDATED',TRUE,8.0),
('SME002','Docker',4,4,5,'VALIDATED',TRUE,6.0),
('SME003','Machine Learning',5,5,5,'VALIDATED',TRUE,9.0),
('SME003','Deep Learning',5,5,5,'VALIDATED',TRUE,8.0),
('SME003','Generative AI',5,5,5,'VALIDATED',TRUE,6.0),
('SME004','PostgreSQL',5,5,5,'VALIDATED',TRUE,8.0),
('SME004','MySQL',5,5,5,'VALIDATED',TRUE,8.0),
('SME004','Python',4,4,5,'VALIDATED',TRUE,6.0),
('SME005','AWS',5,5,5,'VALIDATED',TRUE,8.0),
('SME005','Docker',5,5,5,'VALIDATED',TRUE,7.0),
('SME005','Kubernetes',4,4,5,'VALIDATED',TRUE,5.0),
('SME006','Communication',5,5,5,'VALIDATED',TRUE,10.0),
('SME006','Leadership',5,5,5,'VALIDATED',TRUE,9.0)
) AS x(employee_code,skill_name,self_level,validated_level,target_level,validation_status,is_sme,years_experience)
JOIN users u ON u.employee_code=x.employee_code
JOIN skills s ON s.skill_name=x.skill_name;

INSERT INTO sme_profiles(user_id,is_available,available_hours_per_week,bio,impact_score,average_rating)
SELECT user_id,TRUE,10.0,'Senior technical SME specializing in Python, machine learning and Generative AI.',85.0,4.70
FROM users WHERE employee_code='SME001';
INSERT INTO sme_profiles(user_id,is_available,available_hours_per_week,bio,impact_score,average_rating)
SELECT user_id,TRUE,8.0,'Backend and cloud engineering SME.',82.0,4.60
FROM users WHERE employee_code='SME002';

INSERT INTO sme_profiles(user_id,is_available,available_hours_per_week,bio,impact_score,average_rating)
SELECT user_id,TRUE,10.0,'AI and machine learning SME.',91.0,4.85
FROM users WHERE employee_code='SME003';

INSERT INTO sme_profiles(user_id,is_available,available_hours_per_week,bio,impact_score,average_rating)
SELECT user_id,TRUE,7.0,'Finance and database SME.',80.0,4.55
FROM users WHERE employee_code='SME004';

INSERT INTO sme_profiles(user_id,is_available,available_hours_per_week,bio,impact_score,average_rating)
SELECT user_id,TRUE,9.0,'Cloud and DevOps SME.',84.0,4.65
FROM users WHERE employee_code='SME005';

INSERT INTO sme_profiles(user_id,is_available,available_hours_per_week,bio,impact_score,average_rating)
SELECT user_id,TRUE,6.0,'HR, communication and leadership SME.',87.0,4.75
FROM users WHERE employee_code='SME006';


INSERT INTO projects(project_name,description,department_id,manager_id,start_date,end_date,status)
SELECT 'SkillSync Platform','Internal skill development and workforce training platform.',
       d.department_id,u.user_id,CURRENT_DATE,CURRENT_DATE+180,'ACTIVE'
FROM departments d JOIN users u ON u.employee_code='MGR001'
WHERE d.department_name='Engineering';

INSERT INTO project_members(project_id,user_id,project_role)
SELECT p.project_id,u.user_id,
CASE u.employee_code WHEN 'MGR001' THEN 'Project Manager' WHEN 'EMP001' THEN 'Backend Developer'
WHEN 'EMP002' THEN 'Frontend Developer' WHEN 'SME001' THEN 'Technical SME' END
FROM projects p JOIN users u ON u.employee_code IN ('MGR001','EMP001','EMP002','SME001');
INSERT INTO project_members(project_id,user_id,project_role)
SELECT p.project_id,u.user_id,
CASE u.employee_code
 WHEN 'EMP003' THEN 'Python Developer'
 WHEN 'EMP004' THEN 'Frontend Developer'
 WHEN 'EMP005' THEN 'Java Developer'
 WHEN 'EMP006' THEN 'HR Analyst'
 WHEN 'EMP007' THEN 'Database Developer'
 WHEN 'EMP008' THEN 'Backend Developer'
 WHEN 'EMP009' THEN 'Cloud Engineer'
 WHEN 'EMP010' THEN 'Finance Analyst'
 WHEN 'EMP011' THEN 'Application Developer'
 WHEN 'EMP012' THEN 'HR Technology Associate'
END
FROM projects p
JOIN users u ON u.employee_code IN
('EMP003','EMP004','EMP005','EMP006','EMP007','EMP008','EMP009','EMP010','EMP011','EMP012');


INSERT INTO project_skill_requirements
(project_id,skill_id,required_level,required_people,required_smes,required_by_date,priority)
SELECT p.project_id,s.skill_id,x.required_level,x.required_people,x.required_smes,CURRENT_DATE+90,x.priority
FROM (VALUES
('Python',4,2,1,'HIGH'),('Flask',4,1,0,'HIGH'),('PostgreSQL',3,1,0,'MEDIUM'),
('React',3,1,0,'MEDIUM'),('Generative AI',4,1,1,'HIGH')
) x(skill_name,required_level,required_people,required_smes,priority)
JOIN projects p ON p.project_name='SkillSync Platform'
JOIN skills s ON s.skill_name=x.skill_name;

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,2,4,'Request training to improve PostgreSQL skills for backend development.',
'HIGH','ASSIGNED',sme.user_id,CURRENT_DATE+7,120
FROM users emp JOIN skills s ON s.skill_name='PostgreSQL'
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP001';
INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,2,4,'Python development training for application development.',
'MEDIUM','ASSIGNED',sme.user_id,CURRENT_DATE+10,90
FROM users emp
JOIN skills s ON s.skill_name='Python'
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP003';

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,3,5,'Advanced React training for frontend development.',
'HIGH','ASSIGNED',sme.user_id,CURRENT_DATE+14,120
FROM users emp
JOIN skills s ON s.skill_name='React'
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP004';

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,4,5,'AWS cloud deployment training.',
'HIGH','ASSIGNED',sme.user_id,CURRENT_DATE+18,120
FROM users emp
JOIN skills s ON s.skill_name='AWS'
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP009';

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,2,4,'Communication and collaboration training.',
'MEDIUM','ASSIGNED',sme.user_id,CURRENT_DATE+21,90
FROM users emp
JOIN skills s ON s.skill_name='Communication'
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP012';


INSERT INTO training_sessions
(training_request_id,sme_id,title,description,scheduled_start,scheduled_end,meeting_url,location,status)
SELECT tr.request_id,sme.user_id,'PostgreSQL Backend Training','Practical PostgreSQL training for backend development.',
CURRENT_TIMESTAMP+INTERVAL '7 days',CURRENT_TIMESTAMP+INTERVAL '7 days 2 hours',
'https://meet.example.com/skillsync-postgresql','Online','SCHEDULED'
FROM training_requests tr JOIN users emp ON emp.user_id=tr.requested_by
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP001';

INSERT INTO training_sessions
(training_request_id,sme_id,title,description,scheduled_start,scheduled_end,meeting_url,location,status)
SELECT tr.request_id,sme.user_id,'Python Development Training',
'Practical Python training for application development.',
CURRENT_TIMESTAMP+INTERVAL '10 days',
CURRENT_TIMESTAMP+INTERVAL '10 days 90 minutes',
'https://meet.example.com/skillsync-python','Online','SCHEDULED'
FROM training_requests tr
JOIN users emp ON emp.user_id=tr.requested_by
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP003';

INSERT INTO training_sessions
(training_request_id,sme_id,title,description,scheduled_start,scheduled_end,meeting_url,location,status)
SELECT tr.request_id,sme.user_id,'React Frontend Training',
'Advanced React frontend development training.',
CURRENT_TIMESTAMP+INTERVAL '14 days',
CURRENT_TIMESTAMP+INTERVAL '14 days 2 hours',
'https://meet.example.com/skillsync-react','Online','SCHEDULED'
FROM training_requests tr
JOIN users emp ON emp.user_id=tr.requested_by
JOIN users sme ON sme.employee_code='SME001'
WHERE emp.employee_code='EMP004';


INSERT INTO training_modules
(session_id,module_order,title,description,scheduled_start,scheduled_end,meeting_url,location,status,is_published)
SELECT ts.session_id,x.module_order,x.title,x.description,ts.scheduled_start+x.start_offset,
       ts.scheduled_start+x.end_offset,ts.meeting_url,'Online','SCHEDULED',TRUE
FROM training_sessions ts CROSS JOIN (VALUES
(1,'PostgreSQL Fundamentals','Database structure, tables, keys and SQL.',INTERVAL '0 minutes',INTERVAL '40 minutes'),
(2,'PostgreSQL for Flask','Connecting Flask and SQLAlchemy to PostgreSQL.',INTERVAL '40 minutes',INTERVAL '80 minutes'),
(3,'Queries and Optimization','Indexes, joins and query optimization.',INTERVAL '80 minutes',INTERVAL '120 minutes')
) x(module_order,title,description,start_offset,end_offset)
WHERE ts.title='PostgreSQL Backend Training';

INSERT INTO session_participants(session_id,employee_id,attendance_status,pre_level)
SELECT ts.session_id,u.user_id,'REGISTERED',2
FROM training_sessions ts JOIN users u ON u.employee_code='EMP001'
WHERE ts.title='PostgreSQL Backend Training';

INSERT INTO courses(title,description,provider,course_url,difficulty,duration_hours,course_type,is_internal,is_active)
VALUES ('PostgreSQL Fundamentals','Introduction to PostgreSQL and relational database concepts.',
        'SkillSync Internal','https://example.com/skillsync/postgresql','Beginner',8.0,'TECHNICAL',TRUE,TRUE);
INSERT INTO courses(title,description,provider,course_url,difficulty,duration_hours,course_type,is_internal,is_active)
VALUES
('Python Application Development','Practical Python programming for backend and automation tasks.',
 'SkillSync Internal','https://example.com/skillsync/python','Intermediate',10.0,'TECHNICAL',TRUE,TRUE),
('React Frontend Development','Building responsive frontend applications using React.',
 'SkillSync Internal','https://example.com/skillsync/react','Intermediate',12.0,'TECHNICAL',TRUE,TRUE),
('Cloud and Docker Essentials','Cloud fundamentals and Docker deployment practices.',
 'SkillSync Internal','https://example.com/skillsync/cloud','Intermediate',10.0,'TECHNICAL',TRUE,TRUE);


INSERT INTO course_skills(course_id,skill_id,level_from,level_to)
SELECT c.course_id,s.skill_id,1,3
FROM courses c JOIN skills s ON s.skill_name='PostgreSQL';
INSERT INTO course_skills(course_id,skill_id,level_from,level_to)
SELECT c.course_id,s.skill_id,1,4
FROM courses c JOIN skills s ON s.skill_name='Python'
WHERE c.title='Python Application Development';

INSERT INTO course_skills(course_id,skill_id,level_from,level_to)
SELECT c.course_id,s.skill_id,2,5
FROM courses c JOIN skills s ON s.skill_name='React'
WHERE c.title='React Frontend Development';

INSERT INTO course_skills(course_id,skill_id,level_from,level_to)
SELECT c.course_id,s.skill_id,2,5
FROM courses c JOIN skills s ON s.skill_name='Docker'
WHERE c.title='Cloud and Docker Essentials';


INSERT INTO roadmaps(user_id,title,description,start_date,target_date,status)
SELECT user_id,'Backend Developer Roadmap','Learning roadmap for improving backend development skills.',
       CURRENT_DATE,CURRENT_DATE+90,'IN_PROGRESS'
FROM users WHERE employee_code='EMP001';


INSERT INTO roadmaps(user_id,title,description,start_date,target_date,status)
SELECT user_id,'Frontend Developer Roadmap',
'Structured React and JavaScript learning roadmap.',
CURRENT_DATE,CURRENT_DATE+120,'IN_PROGRESS'
FROM users
WHERE employee_code='EMP004';

INSERT INTO roadmap_items
(roadmap_id,course_id,skill_id,sequence_number,planned_start,planned_end,status,priority,target_level)
SELECT r.roadmap_id,c.course_id,s.skill_id,1,CURRENT_DATE,CURRENT_DATE+45,
'IN_PROGRESS','HIGH',5
FROM roadmaps r
JOIN users u ON u.user_id=r.user_id
JOIN courses c ON c.title='React Frontend Development'
JOIN skills s ON s.skill_name='React'
WHERE u.employee_code='EMP004';

INSERT INTO roadmap_items(roadmap_id,course_id,skill_id,sequence_number,planned_start,planned_end,status,priority,target_level)
SELECT r.roadmap_id,c.course_id,s.skill_id,1,CURRENT_DATE,CURRENT_DATE+30,'IN_PROGRESS','HIGH',4
FROM roadmaps r JOIN users u ON u.user_id=r.user_id
JOIN courses c ON c.title='PostgreSQL Fundamentals'
JOIN skills s ON s.skill_name='PostgreSQL'
WHERE u.employee_code='EMP001';

INSERT INTO goals(user_id,created_by,title,description,start_date,target_date,status,progress_percentage)
SELECT emp.user_id,mgr.user_id,'Improve Backend Database Skills',
       'Reach PostgreSQL skill level 4 for backend development.',CURRENT_DATE,CURRENT_DATE+90,'IN_PROGRESS',25.0
FROM users emp JOIN users mgr ON mgr.employee_code='MGR001'
WHERE emp.employee_code='EMP001';

INSERT INTO goals
(user_id,created_by,title,description,start_date,target_date,status,progress_percentage)
SELECT emp.user_id,mgr.user_id,'Improve React Capability',
'Reach React skill level 5 through structured learning.',
CURRENT_DATE,CURRENT_DATE+120,'IN_PROGRESS',10.0
FROM users emp
JOIN users mgr ON mgr.employee_code='MGR001'
WHERE emp.employee_code='EMP004';


INSERT INTO milestones(goal_id,title,due_date,status,progress_percentage)
SELECT g.goal_id,'Complete PostgreSQL Fundamentals',CURRENT_DATE+30,'IN_PROGRESS',25.0
FROM goals g JOIN users u ON u.user_id=g.user_id
WHERE u.employee_code='EMP001';

INSERT INTO certifications(user_id,name,issuer,issue_date,expiry_date,certificate_url,verification_url,status)
SELECT user_id,'PostgreSQL Associate - Demo','SkillSync',CURRENT_DATE,CURRENT_DATE+365,
       'https://example.com/certificates/demo','https://example.com/verify/demo','ACTIVE'
FROM users WHERE employee_code='EMP001';

INSERT INTO certifications
(user_id,name,issuer,issue_date,expiry_date,certificate_url,verification_url,status)
SELECT user_id,'Python Fundamentals - Demo','SkillSync',
CURRENT_DATE,CURRENT_DATE+365,
'https://example.com/certificates/python-demo',
'https://example.com/verify/python-demo','ACTIVE'
FROM users WHERE employee_code='EMP003';

INSERT INTO certifications
(user_id,name,issuer,issue_date,expiry_date,certificate_url,verification_url,status)
SELECT user_id,'React Developer - Demo','SkillSync',
CURRENT_DATE,CURRENT_DATE+365,
'https://example.com/certificates/react-demo',
'https://example.com/verify/react-demo','ACTIVE'
FROM users WHERE employee_code='EMP004';


INSERT INTO notifications(user_id,type,title,message,reference_type,reference_id,is_read)
SELECT u.user_id,'TRAINING','Training Session Scheduled',
       'Your PostgreSQL training session has been scheduled.',
       'TRAINING_SESSION',ts.session_id,FALSE
FROM users u JOIN training_sessions ts ON ts.title='PostgreSQL Backend Training'
WHERE u.employee_code='EMP001';

INSERT INTO notifications
(user_id,type,title,message,reference_type,reference_id,is_read)
SELECT u.user_id,'SKILL_GAP','Skill Gap Identified',
'Your Python target level is higher than your current level.',
'SKILL',s.skill_id,FALSE
FROM users u
JOIN skills s ON s.skill_name='Python'
WHERE u.employee_code='EMP003';

INSERT INTO notifications
(user_id,type,title,message,reference_type,reference_id,is_read)
SELECT u.user_id,'TRAINING','Training Request Assigned',
'Your React training request has been assigned to an SME.',
'TRAINING_REQUEST',tr.request_id,FALSE
FROM users u
JOIN training_requests tr ON tr.requested_by=u.user_id
WHERE u.employee_code='EMP004';


INSERT INTO project_members(project_id,user_id,project_role)
SELECT p.project_id,u.user_id,
CASE u.employee_code
 WHEN 'MGR002' THEN 'Engineering Manager'
 WHEN 'MGR003' THEN 'Operations Manager'
 WHEN 'SME002' THEN 'Backend SME'
 WHEN 'SME003' THEN 'AI/ML SME'
 WHEN 'SME004' THEN 'Database SME'
 WHEN 'SME005' THEN 'Cloud SME'
 WHEN 'SME006' THEN 'HR SME'
END
FROM projects p
JOIN users u ON u.employee_code IN
('MGR002','MGR003','SME002','SME003','SME004','SME005','SME006');

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,2,5,'Advanced machine learning training.',
'HIGH','ASSIGNED',sme.user_id,CURRENT_DATE+12,120
FROM users emp
JOIN skills s ON s.skill_name='Machine Learning'
JOIN users sme ON sme.employee_code='SME003'
WHERE emp.employee_code='EMP003';

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,2,5,'Kubernetes and cloud deployment training.',
'HIGH','ASSIGNED',sme.user_id,CURRENT_DATE+16,120
FROM users emp
JOIN skills s ON s.skill_name='Kubernetes'
JOIN users sme ON sme.employee_code='SME005'
WHERE emp.employee_code='EMP009';

INSERT INTO training_requests
(requested_by,skill_id,current_level,target_level,description,priority,status,assigned_sme_id,preferred_date,preferred_duration_minutes)
SELECT emp.user_id,s.skill_id,2,5,'Leadership and communication development.',
'MEDIUM','ASSIGNED',sme.user_id,CURRENT_DATE+20,90
FROM users emp
JOIN skills s ON s.skill_name='Leadership'
JOIN users sme ON sme.employee_code='SME006'
WHERE emp.employee_code='EMP012';


COMMIT;

-- ============================================================
-- Verification
-- Expected total users: 22
-- ADM001 + MGR001-MGR003 + SME001-SME006 + EMP001 through EMP012
-- ============================================================

SELECT COUNT(*) AS total_users FROM users;

SELECT employee_code,full_name,email
FROM users
ORDER BY employee_code;

SELECT u.employee_code,r.role_name
FROM user_roles ur
JOIN users u ON u.user_id=ur.user_id
JOIN roles r ON r.role_id=ur.role_id
ORDER BY u.employee_code,r.role_name;

SELECT COUNT(*) AS employee_users
FROM users
WHERE employee_code LIKE 'EMP%';

SELECT COUNT(*) AS manager_count
FROM users
WHERE employee_code LIKE 'MGR%';

SELECT COUNT(*) AS sme_count
FROM users
WHERE employee_code LIKE 'SME%';

SELECT COUNT(*) AS invalid_usr_codes
FROM users
WHERE employee_code LIKE 'USR-%';
