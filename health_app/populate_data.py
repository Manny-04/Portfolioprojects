import os
import django
from django.utils import timezone
import random
def populate_initial_data(apps, schema_editor):
    User = apps.get_model("auth", "User")
    Staff = apps.get_model("health_app", "Staff")
    Department = apps.get_model("health_app", "Department")
    Team = apps.get_model("health_app", "Team")
    Health_Check_Card = apps.get_model("health_app", "Health_Check_Card")
    HealthSession = apps.get_model("health_app", "HealthSession")
    Vote = apps.get_model("health_app", "Vote")
    print("Clearing existing data for initial population...")
    Vote.objects.all().delete()
    Staff.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()
    try:
        admin_to_delete = User.objects.get(username="admin_user", is_superuser=False)
        admin_to_delete.delete()
    except User.DoesNotExist:
        pass
    Team.objects.all().delete()
    Department.objects.all().delete()
    Health_Check_Card.objects.all().delete()
    HealthSession.objects.all().delete()
    print("Existing data cleared.")
    VOTE_CHOICES_STRINGS = ["Green", "Yellow", "Red"]
    print(f"Vote choices defined: {VOTE_CHOICES_STRINGS}")
    print("Creating departments...")
    tv_dept, _ = Department.objects.get_or_create(deptName="Television")
    sport_dept, _ = Department.objects.get_or_create(deptName="Sport")
    marketing_dept, _ = Department.objects.get_or_create(deptName="Marketing")
    tech_dept, _ = Department.objects.get_or_create(deptName="Technology") 
    print(f"Departments ensured/created: {tv_dept.deptName}, {sport_dept.deptName}, {marketing_dept.deptName}, {tech_dept.deptName}")
    print("Creating health check cards...")
    cards_data = [
        {"title": "Suitable Process", "green_desc": "Our way of working fits us perfectly!", "red_desc": "Our way of working sucks!"},
        {"title": "Support", "green_desc": "We always get great support and help when we ask for it!", "red_desc": "We keep getting stuck because we can	 get the support and help that we ask for."},
        {"title": "Teamwork", "green_desc": "We are a totally gelled super-team with awesome collaboration!", "red_desc": "We are a bunch of individuals that neither know nor care about what the other people in the squad are doing."},
        {"title": "Delivering Value", "green_desc": "We deliver great stuff! We are proud of it and our stakeholders are really happy.", "red_desc": "We deliver crap. We feel ashamed to deliver it. Our stakeholders hate us."},
        {"title": "Easy to release", "green_desc": "Releasing is simple, safe, painless and mostly automated.", "red_desc": "Releasing is risky, painful, lots of manual work and takes forever."},
        {"title": "Fun", "green_desc": "We love going to work and have great fun working together!", "red_desc": "Boooooooring"},
        {"title": "Health of Codebase", "green_desc": "We are proud of the quality of our code! It is clean, easy to read and has great test coverage.", "red_desc": "Our code is a pile of dung and technical debt is raging out of control."},
        {"title": "Learning", "green_desc": "We are learning lots of interesting stuff all the time!", "red_desc": "We never have time to learn anything."},
        {"title": "Mission", "green_desc": "We know exactly why we are here and we are really excited about it!", "red_desc": "We have no idea why we are here, there is no high lever picture or focus. Our so called mission is completely unclear and uninspiring."},
        {"title": "Pawns or Players", "green_desc": "We are in control of our own destiny! We decide what to build and how to build it.", "red_desc": "We are just pawns in a game of chess with no influence over what we build or how we build it."},
        {"title": "Speed", "green_desc": "We get stuff done really quickly! No waiting and no delays.", "red_desc": "We never seem to get anything done. We keep getting stuck or interrupted. Stories keep getting stuck on dependencies."}
    ]
    created_cards = []
    for card_data in cards_data:
        card, _ = Health_Check_Card.objects.get_or_create(
            cardTitle=card_data["title"],
            defaults={
                "cardDescGreen": card_data["green_desc"],
                "cardDescRed": card_data["red_desc"],
                "cardStatus": True
            }
        )
        created_cards.append(card)
    print(f"{len(created_cards)} Health Check Cards ensured/created.")
    print("Creating health session...")
    health_session, _ = HealthSession.objects.get_or_create(name="Q2 2025 Health Check", defaults={"is_active": True, "date_created": timezone.now()})
    print(f"Health Session ensured/created: {health_session.name}")
    print("Creating default users and staff...")
    staff_members_for_voting = []
    team_leaders_for_voting = []
    def create_staff_member(username, email, password, staff_name, staff_role, department=None, team=None, is_superuser=False):
        try:
            user = User.objects.get(username=username)
            user.email = email
            user.is_staff = is_superuser 
            user.is_superuser = is_superuser
            if not user.has_usable_password() or password: 
                 user.set_password(password)
            user.save()
            print(f"User \"{username}\" ensured.")
        except User.DoesNotExist:
            if is_superuser:
                user = User.objects.create_superuser(username=username, email=email, password=password)
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
            print(f"User \"{username}\" created.")
        staff, created = Staff.objects.get_or_create(user=user, defaults={
            "staffName": staff_name, 
            "staffRole": staff_role, 
            "department": department, 
            "team": team
        })
        if created:
            print(f"Staff profile for \"{username}\" created.")
        else:
            staff.staffName = staff_name
            staff.staffRole = staff_role
            staff.department = department
            staff.team = team
            staff.save()
            print(f"Staff profile for \"{username}\" ensured.")
        return staff
    admin_staff = create_staff_member("admin_user", "admin@example.com", "password123", "Admin User", "Senior Manager", is_superuser=True)
    departments_data = [
        {"dept_obj": tv_dept, "dept_name_short": "tv", "teams": ["Sky TV", "Sky News", "Sky Cinema"]},
        {"dept_obj": sport_dept, "dept_name_short": "sport", "teams": ["Sky Sports", "Sky F1", "Sky Cricket"]},
        {"dept_obj": marketing_dept, "dept_name_short": "mktg", "teams": ["Core Marketing", "Digital Marketing", "Brand Marketing"]},
        {"dept_obj": tech_dept, "dept_name_short": "tech", "teams": ["Platform Engineering", "Data Science", "Cyber Security"]}
    ]
    for dept_data in departments_data:
        dept_obj = dept_data["dept_obj"]
        dept_name_short = dept_data["dept_name_short"]
        print(f"Processing Department: {dept_obj.deptName}")
        dept_leader_staff = create_staff_member(
            f"deptlead_{dept_name_short}", 
            f"deptlead_{dept_name_short}@example.com", 
            "password123", 
            f"{dept_obj.deptName} Dept Leader", 
            "Department Leader", 
            department=dept_obj
        )
        for i, team_name in enumerate(dept_data["teams"]):
            team_obj, _ = Team.objects.get_or_create(teamName=team_name, defaults={"department": dept_obj})
            print(f"  Team ensured/created: {team_obj.teamName}")
            team_lead_staff = create_staff_member(
                f"teamlead_{dept_name_short}_{i+1}", 
                f"teamlead_{dept_name_short}_{i+1}@example.com", 
                "password123", 
                f"{team_name} Team Leader", 
                "Team Leader", 
                department=dept_obj, 
                team=team_obj
            )
            team_leaders_for_voting.append(team_lead_staff) 
            for j in range(1, 6): 
                engineer_staff = create_staff_member(
                    f"eng_{dept_name_short}_{i+1}_{j}", 
                    f"eng_{dept_name_short}_{i+1}_{j}@example.com", 
                    "password123", 
                    f"{team_name} Engineer {j}", 
                    "Engineer", 
                    department=dept_obj, 
                    team=team_obj
                )
                staff_members_for_voting.append(engineer_staff)
    print("Default users and staff population complete.")
    print("Creating sample votes for engineers and team leaders...")
    progress_options = ["I", "S", "W"]
    votes_created_count = 0
    all_voters = staff_members_for_voting + team_leaders_for_voting
    for staff_member in all_voters:
        if staff_member.staffRole == "Engineer" or staff_member.staffRole == "Team Leader":
            for card in created_cards:
                Vote.objects.update_or_create(
                    staff=staff_member,
                    card=card,
                    session=health_session,
                    defaults={
                        "voteValue": random.choice(VOTE_CHOICES_STRINGS),
                        "progress": random.choice(progress_options),
                    }
                )
                votes_created_count += 1
    print(f"{votes_created_count} sample votes created.")
    print("Data population script finished.")