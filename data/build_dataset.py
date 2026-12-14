"""Generates data/college_faq.csv (fictional 'Sunrise Institute of Technology' FAQ).
Run once:  python data/build_dataset.py
You may replace the CSV with any public FAQ dataset that has question/answer columns."""
import csv
from pathlib import Path

ROWS = [
("Courses","What courses are available?","Sunrise Institute of Technology offers B.Tech, M.Tech, MBA and MCA programs."),
("Courses","Which B.Tech branches are offered?","B.Tech branches are Computer Science and Engineering, Information Technology, Electronics and Communication, Mechanical, Civil, and Artificial Intelligence and Data Science."),
("Courses","What is the duration of the B.Tech program?","The B.Tech program runs for 4 years, divided into eight semesters."),
("Courses","What is the duration of the MBA and MCA programs?","Both the MBA and MCA programs run for two years, divided into four semesters."),
("Courses","Does the college offer a PhD program?","Yes, PhD programs are offered in CSE, ECE, Mechanical and Management. Admission is through an entrance test followed by an interview."),
("Admissions","What is the admission process?","B.Tech admission is through the state entrance examination followed by online counselling. Selected candidates submit their documents and pay the first-semester fee to confirm the seat."),
("Admissions","What is the admission eligibility for Computer Science?","Candidates must have passed Class 12 with Physics, Mathematics and one of Chemistry or Computer Science, with at least 60% aggregate marks, and hold a valid entrance exam score."),
("Admissions","What is the eligibility for the MBA program?","A bachelor's degree in any discipline with at least 50% marks and a valid CAT, MAT or state management entrance score."),
("Admissions","What is the eligibility for the MCA program?","A bachelor's degree with Mathematics at Class 12 or graduation level, at least 50% marks, and a valid state MCA entrance score."),
("Admissions","What documents are required at admission?","Class 10 and Class 12 marksheets, entrance exam scorecard, transfer certificate, migration certificate, six passport-size photographs and a government ID proof."),
("Admissions","When does the admission application open?","Applications open in April each year and close at the end of June."),
("Admissions","How can I apply online?","Register on the admissions portal of the official website with an email address and mobile number, fill in the application form, upload the documents and pay the Rs. 1,000 application fee."),
("Fees","What is the tuition fee for B.Tech?","The B.Tech tuition fee is Rs. 1,10,000 per year."),
("Fees","What is the tuition fee for MBA?","The MBA tuition fee is Rs. 1,50,000 per year."),
("Fees","Can the fee be paid in installments?","Yes, the annual fee can be paid in two installments, one at the start of each semester."),
("Fees","What is the refund policy for withdrawal?","A full refund minus Rs. 5,000 processing charge is given if the student withdraws at least 15 days before classes begin. No refund is given after that."),
("Hostel","Does the college provide hostel facilities?","Yes, separate on-campus hostels for boys and girls are available with Wi-Fi, laundry, 24-hour security and a mess."),
("Hostel","What are the hostel room types?","Hostel rooms are double-sharing and triple-sharing. Single rooms are not available."),
("Hostel","What are the mess timings?","Breakfast 7:30-9:00 AM, lunch 12:30-2:00 PM, snacks 5:00-6:00 PM and dinner 7:30-9:00 PM."),
("Placements","What is the placement support?","The Training and Placement Cell provides placement assistance including aptitude training, mock interviews, resume workshops and campus recruitment drives."),
("Placements","Which companies visit for campus placements?","Recruiters include TCS, Infosys, Wipro, Cognizant, Capgemini, Accenture, Deloitte and Zoho."),
("Placements","What was the highest package in the last placement season?","The highest package in the last placement season was Rs. 24 LPA."),
("Placements","What is the average package?","The average package in the last placement season was Rs. 5.2 LPA."),
("Placements","What is the placement percentage?","87% of eligible students were placed in the last placement season."),
("Placements","Does the college offer internships?","Yes, a mandatory six-week internship is completed after the sixth semester, and the Training and Placement Cell helps students find internship opportunities."),
("Facilities","What facilities does the college offer?","The campus has a central library, computer labs, a sports complex, an auditorium, a cafeteria, a medical centre, campus-wide Wi-Fi and transport service."),
("Facilities","Does the college have a library?","Yes, the central library has over 50,000 books plus e-journals and digital access. It is open 8 AM to 8 PM, Monday to Saturday."),
("Facilities","Is transport available?","Yes, college buses cover major city routes with fixed pickup points."),
("Facilities","What sports facilities are available?","A cricket ground, basketball and volleyball courts, badminton courts, an indoor games room and a gymnasium."),
("Facilities","Is there a medical facility on campus?","Yes, a medical centre with a visiting doctor from 9 AM to 5 PM, Monday to Saturday, and an ambulance for emergencies."),
("Facilities","Does the campus have Wi-Fi?","Yes, high-speed Wi-Fi is available in classrooms, labs, the library and hostels."),
("Academics","What is the attendance requirement?","Students need a minimum of 75% attendance in each subject to appear for semester exams."),
("Academics","What is the grading system?","A 10-point CGPA system with letter grades O, A+, A, B+, B, C and F. The minimum passing grade is C."),
("Academics","When are semester exams conducted?","Odd-semester exams are held in November-December and even-semester exams in April-May."),
("Academics","What are the college working hours?","Classes run from 9:00 AM to 4:30 PM, Monday to Friday. Saturdays are a half day for labs and clubs."),
("Campus Life","What student clubs are available?","Coding club, robotics club, cultural club, literary club, entrepreneurship cell and NSS."),
("Campus Life","Does the college conduct a technical fest?","Yes, the annual tech fest Technova is held in February with hackathons, workshops and project exhibitions."),
("Campus Life","Does the college have an anti-ragging policy?","Yes, a strict anti-ragging committee and helpline operate on campus in line with UGC regulations."),
("Contact","How can I contact the admissions office?","Email admissions@sunrise-institute.example or call +91 40 5555 0100, Monday to Saturday, 9 AM to 5 PM."),
("Contact","Where is the college located?","The college is in Hyderabad, Telangana, about 25 km from the city centre near the Outer Ring Road."),
]

out = Path(__file__).parent / "college_faq.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["category", "question", "answer"])
    w.writerows(ROWS)
print(f"Wrote {len(ROWS)} rows to {out}")
