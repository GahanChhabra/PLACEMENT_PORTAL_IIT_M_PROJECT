from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy 
import os
from werkzeug.utils import secure_filename


# creating the flask application first
app = Flask(__name__)


# to be able to run sessions we need a secretkey 
app.config['SECRET_KEY'] = 'placementportalkey'


# telling the sqlalchemy what database we are using 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'


# switchin off the signals that the sql alchemy sends on each modification of the databse
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app) # here app is same as "app = Flask(__name__)"
# now we ccan create the database tables as classes in python 


class User(db.Model):
    id = db.Column(db.Integer , primary_key = True)
    username = db.Column(db.String(200) , unique = True , nullable = False)
    password = db.Column(db.String(200) , nullable = False)
    is_active = db.Column(db.Boolean , default = True)
    is_approved = db.Column(db.Boolean , default = False)
    role = db.Column(db.String(50))


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    name = db.Column(db.String(200), nullable=False)
    student_id = db.Column(db.String(100), unique=True, nullable=False)
    contact = db.Column(db.String(100), nullable=False)
    resume_path = db.Column(db.String(250))


class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    company_name = db.Column(db.String(200), nullable=False)
    hr_contact = db.Column(db.String(200))
    website = db.Column(db.String(200))
    user = db.relationship('User')


class PlacementDrive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'))
    job_title = db.Column(db.String(200), nullable=False)
    job_description = db.Column(db.Text)
    eligibility = db.Column(db.String(200))
    deadline = db.Column(db.String(100))
    status = db.Column(db.String(50), default="Pending")
    company = db.relationship('Company')


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'))
    status = db.Column(db.String(50), default="Applied")
    student = db.relationship('Student')
    drive = db.relationship('PlacementDrive')



# addin the route to regristration page for student
# __________________________________________________________________________________________________________
@app.route('/register' , methods = ['GET','POST'])
def register():
   
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        student_id = request.form.get('student_id')
        contact = request.form.get('contact')

        existing_student = Student.query.filter_by(student_id=student_id).first()
        existing_username = User.query.filter_by(username=username).first()

        if existing_student:
            return "Student ID already exists"
        if existing_username:
            return "username already exists"
        # createing user object in the databse 
        new_user = User(
            username=username,
            password=password,
            is_active=True,
            role = "student"
        )
        # saves and commits the new information entered 
        db.session.add(new_user)
        db.session.commit()
        # create and addin to the student profile 
        student = Student(
            user_id=new_user.id, # this is the same user as the 
            name=name,
            student_id=student_id,
            contact=contact
        )
        # saves the information of the student and commits ( equivalent to runnin the mysql commands in php)
        db.session.add(student)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("register.html")



# company register page
# __________________________________________________________________________________________________________
@app.route('/company_register', methods=['GET','POST'])
def company_register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        company_name = request.form.get('company_name')
        hr_contact = request.form.get('hr_contact')
        website = request.form.get('website')

        
        existing_username = User.query.filter_by(username=username).first()

        if existing_username:
            return "username already exists"
        # create login user
        new_user = User(
            username=username,
            password=password,
            is_active=True,
            role = "company"
        )
        db.session.add(new_user)
        db.session.commit()
        # create company profile
        company = Company(
            user_id=new_user.id,
            company_name=company_name,
            hr_contact=hr_contact,
            website=website
        )
        db.session.add(company)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('company_register.html')



# root redirect to login page
# __________________________________________________________________________________________________________
@app.route('/')
def home():
    return redirect(url_for('login'))



# the login page 
# __________________________________________________________________________________________________________
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password and user.is_active:
            if user.role == "company" and not user.is_approved:
                return "Company not approved by admin yet"
            
            
            session['user_id'] = user.id
            # redirect based on role
            if user.role == "student":
                return redirect(url_for('student_dashboard'))
            elif user.role == "company":
                return redirect(url_for('company_dashboard'))
            elif user.role == "admin":
                return redirect(url_for('admin_dashboard'))
        else:
            return "error login"
    return render_template("login.html")



# giving every template the user so we can access the databse items 
# __________________________________________________________________________________________________________
@app.context_processor
def inject_user():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        return dict(user=user)
    return dict(user=None)
@app.context_processor
def inject_student():
    if 'user_id' in session:
        student = Student.query.filter_by(user_id=session['user_id']).first()
        return dict(student = student)
    return dict(student=None)
@app.context_processor
def inject_placement_drives():
    drives = []
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.role == "company":
            company = Company.query.filter_by(user_id=user.id).first()
            if company:
                drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    return dict(company_drives=drives)



# the student dashboard
# __________________________________________________________________________________________________________
@app.route('/student_dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # we need to get the student information and give it to the html page 
    student = Student.query.filter_by(user_id=session['user_id']).first()
    return render_template('student_dashboard.html', student=student )



# company dashboard
# __________________________________________________________________________________________________________
@app.route('/company_dashboard')
def company_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    # ensure only company can access
    if user.role != "company":
        return redirect(url_for('login'))
    company = Company.query.filter_by(user_id=user.id).first()
    if not company:
        return "Company profile not found"
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    return render_template(
        'company_dashboard.html',
        company=company,
        drives=drives
    )



# editing the Student profile
# __________________________________________________________________________________________________________
@app.route('/student_edit_profile', methods=['GET','POST'])
def student_edit_profile():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    student = Student.query.filter_by(user_id=user.id).first()

    if request.method == 'POST':

        student.name = request.form.get('name')
        student.contact = request.form.get('contact')

        resume = request.files.get('resume')

        if resume and resume.filename != "":

            filename = secure_filename(resume.filename)

            upload_folder = os.path.join(app.root_path, "static", "resumes")

            # create folder if it doesn't exist
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)

            path = os.path.join(upload_folder, filename)

            resume.save(path)

            print("Saved resume at:", path)   # debug li

            student.resume_path = filename

        db.session.commit()

        return redirect(url_for('student_dashboard'))

    return render_template(
        'student_edit_profile.html',
        student=student,
        user=user
    )



# uploading the resume 
# __________________________________________________________________________________________________________
@app.route('/student_upload_resume')
def student_upload_resume():
    return render_template('student_upload_resume.html')



# adding application for job and status of application 
# __________________________________________________________________________________________________________
@app.route('/student_application', methods=['GET','POST'])
def student_application():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    # make sure only students access this
    if user.role != "student":
        return redirect(url_for('login'))
    student = Student.query.filter_by(user_id=user.id).first()
    if not student:
        return "Student profile not found"
    # Apply to drive
    if request.method == 'POST':
        drive_id = request.form.get('drive_id')
        existing = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive_id
        ).first()
        if not existing:
            new_app = Application(
                student_id=student.id,
                drive_id=drive_id,
                status="Applied"
            )
            db.session.add(new_app)
            db.session.commit()
        return redirect(url_for('student_application'))
    drives = PlacementDrive.query.filter_by(status="Approved").all()
    applications = Application.query.filter_by(student_id=student.id).all()
    # applied_drive_ids = [app.drive_id for app in applications]
    application_status = {
    app.drive_id: app.status for app in applications
    }
    return render_template(
    'student_application.html',
    drives=drives,
    application_status=application_status
)



# logging out
# __________________________________________________________________________________________________________
@app.route('/logout')
def logout():
    # session.pop("user_id", None) # seession ["user"]="name of the user that was entered"
    session.clear()   # removes all session data
    return redirect(url_for('login'))



# adding the company drives through form 
# __________________________________________________________________________________________________________
@app.route('/company_drives', methods=['GET','POST'])
def company_drives():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    company = Company.query.filter_by(user_id=user.id).first()
    # POST → create new drive
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        eligibility = request.form.get('eligibility')
        deadline = request.form.get('deadline')
        drive = PlacementDrive(
            company_id=company.id,
            job_title=title,
            job_description=description,
            eligibility=eligibility,
            deadline=deadline,
            status="Pending"
        )
        db.session.add(drive)
        db.session.commit()
        return redirect(url_for('company_drives'))
    # if the method id  GET then  show drives
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    return render_template(
        'company_drives.html',
        drives=drives
    )



# view company applications
# __________________________________________________________________________________________________________
@app.route('/company_applications')
def company_applications():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    company = Company.query.filter_by(user_id=user.id).first()
    
    
    # find all drives created by this company
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    drive_ids = [d.id for d in drives]
    
    
    # find all applications for those drives
    applications = Application.query.filter(
        Application.drive_id.in_(drive_ids)
    ).all()
    return render_template(
        'company_applications.html',
        applications=applications
    )



# company accept or reject student
# updating the applications sent by the students 
# __________________________________________________________________________________________________________

@app.route('/update_application_status/<int:app_id>', methods=['POST'])
def update_application_status(app_id):
    application = Application.query.get(app_id)
    new_status = request.form.get('status')
    application.status = new_status
    db.session.commit()
    return redirect(url_for('company_applications'))


# commpany deletes drives 
# __________________________________________________________________________________________________________
@app.route('/delete_company_drive/<int:drive_id>')
def delete_company_drive(drive_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])

    if user.role != "company":
        return redirect(url_for('login'))
    company = Company.query.filter_by(user_id=user.id).first()
    drive = PlacementDrive.query.get(drive_id)



    # ensure company deletes only its own drive
    if drive and drive.company_id == company.id:

        Application.query.filter_by(drive_id=drive.id).delete()

        db.session.delete(drive)
        db.session.commit()
    return redirect(url_for('company_drives'))



# admin dashboard
# __________________________________________________________________________________________________________
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != "admin":
        return redirect(url_for('login'))
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    total_applications = Application.query.count()
    return render_template(
        "admin_dashboard.html",
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        total_applications=total_applications
    )



# admin_companies ... reject or accept companies
# __________________________________________________________________________________________________________
@app.route('/admin_companies')
def admin_companies():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id']
                          )
    

    if user.role != "admin":
        return redirect(url_for('login'))
    companies = Company.query.all()
    return render_template(
        'admin_companies.html',
        companies=companies
    )



# admin approves company
# __________________________________________________________________________________________________________
@app.route('/approve_company/<int:company_id>')
def approve_company(company_id):
    company = Company.query.get(company_id)
    user = User.query.get(company.user_id)
    user.is_approved = True
    db.session.commit()
    return redirect(url_for('admin_companies'))



# admin rejects company 
# __________________________________________________________________________________________________________
@app.route('/reject_company/<int:company_id>')
def reject_company(company_id):
    company = Company.query.get(company_id)
    user = User.query.get(company.user_id)
    db.session.delete(company)
    db.session.delete(user)
    db.session.commit()
    return redirect(url_for('admin_companies'))



# admin_students get student information 
# __________________________________________________________________________________________________________
@app.route('/admin_students')
def admin_students():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != "admin":
        return redirect(url_for('login'))
    search = request.args.get('search')
    if search:
        students = Student.query.filter(
            (Student.name.contains(search)) |
            (Student.student_id.contains(search)) |
            (Student.contact.contains(search))
        ).all()
    else:
        students = Student.query.all()
    return render_template(
        'admin_students.html',
        students=students
    )



# admin toggle the student ... active or blacklist
# __________________________________________________________________________________________________________
@app.route('/toggle_student/<int:user_id>')
def toggle_student(user_id):
    user = User.query.get(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    return redirect(url_for('admin_students'))



# admin drives ... admin looks at the current drives 
# __________________________________________________________________________________________________________
@app.route('/admin_drives')
def admin_drives():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != "admin":
        return redirect(url_for('login'))
    drives = PlacementDrive.query.all()
    return render_template(
        'admin_drives.html',
        drives=drives
    )



# admin approves drives
# __________________________________________________________________________________________________________
@app.route('/approve_drive/<int:drive_id>')
def approve_drive(drive_id):
    drive = PlacementDrive.query.get(drive_id)
    drive.status = "Approved"
    db.session.commit()
    return redirect(url_for('admin_drives'))



# admin rejects drives 
# __________________________________________________________________________________________________________
@app.route('/reject_drive/<int:drive_id>')
def reject_drive(drive_id):
    drive = PlacementDrive.query.get(drive_id)
    drive.status = "Rejected"
    db.session.commit()
    return redirect(url_for('admin_drives'))



# admin applications ... admin looks at the applications 
# __________________________________________________________________________________________________________
@app.route('/admin_applications')
def admin_applications():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])

    if user.role != "admin":
        return redirect(url_for('login'))

    applications = Application.query.all()

    return render_template(
        'admin_applications.html',
        applications=applications
    )



# admin deletes Application 
# __________________________________________________________________________________________________________
@app.route('/delete_application/<int:app_id>')
def delete_application(app_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if user.role != "admin":
        return redirect(url_for('login'))
    application = Application.query.get(app_id)
    db.session.delete(application)
    db.session.commit()
    return redirect(url_for('admin_applications'))


# admin deletes drives 
# __________________________________________________________________________________________________________
@app.route('/delete_drive/<int:drive_id>')
def delete_drive(drive_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])

    if user.role != "admin":
        return redirect(url_for('login'))

    drive = PlacementDrive.query.get(drive_id)

    if drive:
        db.session.delete(drive)
        db.session.commit()

    return redirect(url_for('admin_drives'))


# admin deletes a company 
# __________________________________________________________________________________________________________
@app.route('/delete_company/<int:company_id>')
def delete_company(company_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])

    if user.role != "admin":
        return redirect(url_for('login'))

    company = Company.query.get(company_id)

    if company:
        company_user = User.query.get(company.user_id)

        db.session.delete(company)
        db.session.delete(company_user)

        db.session.commit()

    return redirect(url_for('admin_companies'))




# we need to make sure that the database is created 
# __________________________________________________________________________________________________________
with app.app_context():
    db.create_all()
    admin = User.query.filter_by(role="admin").first()
    if not admin:
        admin_user = User(
            username="admin",
            password="admin",
            role="admin",
            is_active=True
        )
        db.session.add(admin_user)
        db.session.commit()

# with app.app_context():
#     db.create_all()

#     # only create demo data if database is empty
#     if not User.query.first():

#         # ADMIN
#         admin = User(
#             username="admin",
#             password="admin",
#             role="admin",
#             is_active=True
#         )
#         db.session.add(admin)


#         # STUDENT USERS
#         s1_user = User(username="student1", password="123", role="student", is_active=True)
#         s2_user = User(username="student2", password="123", role="student", is_active=True)

#         db.session.add_all([s1_user, s2_user])
#         db.session.commit()


#         # STUDENT PROFILES
#         s1 = Student(user_id=s1_user.id, name="Alice", student_id="ST101", contact="9999991111")
#         s2 = Student(user_id=s2_user.id, name="Bob", student_id="ST102", contact="9999992222")

#         db.session.add_all([s1, s2])


#         # COMPANY USERS
#         c1_user = User(username="google", password="123", role="company", is_active=True, is_approved=True)
#         c2_user = User(username="amazon", password="123", role="company", is_active=True, is_approved=True)

#         db.session.add_all([c1_user, c2_user])
#         db.session.commit()


#         # COMPANY PROFILES
#         c1 = Company(user_id=c1_user.id, company_name="Google", hr_contact="google.hr@gmail.com", website="google.com")
#         c2 = Company(user_id=c2_user.id, company_name="Amazon", hr_contact="amazon.hr@gmail.com", website="amazon.com")

#         db.session.add_all([c1, c2])
#         db.session.commit()


#         # PLACEMENT DRIVES
#         d1 = PlacementDrive(
#             company_id=c1.id,
#             job_title="Software Engineer Intern",
#             job_description="Backend development role",
#             eligibility="CSE/IT",
#             deadline="2026-04-01",
#             status="Approved"
#         )

#         d2 = PlacementDrive(
#             company_id=c2.id,
#             job_title="Data Analyst",
#             job_description="Work with ML models",
#             eligibility="CSE/Maths",
#             deadline="2026-04-10",
#             status="Approved"
#         )

#         db.session.add_all([d1, d2])
#         db.session.commit()


#         # APPLICATIONS
#         a1 = Application(student_id=s1.id, drive_id=d1.id, status="Applied")
#         a2 = Application(student_id=s2.id, drive_id=d2.id, status="Shortlisted")

#         db.session.add_all([a1, a2])

#         db.session.commit()




# running the application 
# __________________________________________________________________________________________________________
if __name__ == "__main__":
    app.run(debug = True , port = 8000) 


