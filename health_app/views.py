from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.contrib import messages
from django.db.models import Avg, Count, Case, When, Value, FloatField
from collections import defaultdict, Counter
from .forms import UserRegistrationForm, VoteForm, UserLoginForm, SessionSelectionForm, UserProfileUpdateForm, PasswordChangeCustomForm
from .models import Staff, Team, Health_Check_Card, Vote, Department, HealthSession 
VOTE_NUMERIC_MAP = {"Green": 3, "Yellow": 2, "Red": 1}
def get_average_vote_color(numeric_average):
    if numeric_average is None or numeric_average == 0:
        return "N/A"
    if numeric_average >= 2.4:  
        return "Green"
    elif numeric_average <= 1.6:  
        return "Red"
    else:  
        return "Yellow"
def home(request):
    active_sessions = HealthSession.objects.filter(is_active=True)
    return render(request, "health_app/home.html", {"title": "Home", "active_sessions": active_sessions})
def register(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful. Please log in.")
            return redirect("health_app:login")
    else:
        form = UserRegistrationForm()
    return render(request, "health_app/register.html", {"form": form, "title": "Register"})
@login_required
def profile(request):
    try:
        staff_profile = Staff.objects.get(user=request.user)
    except Staff.DoesNotExist:
        staff_profile = None
        messages.warning(request, "Staff profile not found. Please contact admin.")
    return render(request, "health_app/profile.html", {"staff": staff_profile, "title": "Profile"})
@login_required
def select_session_for_voting(request):
    staff_profile = Staff.objects.filter(user=request.user).first()
    if not staff_profile:
        messages.error(request, "Staff profile not found. Cannot determine team or role.")
        return redirect("health_app:home")
    if staff_profile.staffRole not in ["Engineer", "Team Leader"]:
        messages.error(request, "Only Engineers and Team Leaders can cast votes.")
        return redirect("health_app:home")
    if not staff_profile.team:
        messages.warning(request, "You are not assigned to a team and cannot vote.")
        return redirect("health_app:home")
    active_sessions = HealthSession.objects.filter(is_active=True)
    if not active_sessions.exists():
        messages.warning(request, "There are no active voting sessions currently.")
        return redirect("health_app:home")
    latest_active_session = active_sessions.order_by("-date_created").first()
    if latest_active_session:
        return redirect(reverse("health_app:cast_vote", args=[latest_active_session.id]))
    else:
        messages.warning(request, "No active voting session available.")
        return redirect("health_app:home")
@login_required
def cast_vote_view(request, session_id):
    health_session = get_object_or_404(HealthSession, pk=session_id)
    if not health_session.is_active:
        messages.error(request, f"Session \"{health_session.name}\" is not active for voting.")
        return redirect("health_app:home")
    staff_profile = Staff.objects.filter(user=request.user).first()
    if not staff_profile:
        messages.error(request, "Staff profile not found.")
        return redirect("health_app:home")
    if staff_profile.staffRole not in ["Engineer", "Team Leader"]:
        messages.error(request, "Only Engineers and Team Leaders can cast votes.")
        return redirect("health_app:home")
    if not staff_profile.team:
         messages.error(request, "You are not assigned to a team and cannot vote.")
         return redirect("health_app:home")
    cards = Health_Check_Card.objects.filter(cardStatus=True).order_by("id")
    existing_votes_for_session = Vote.objects.filter(staff=staff_profile, session=health_session).values_list("card_id", flat=True)
    cards_to_vote = cards.exclude(id__in=existing_votes_for_session)
    if request.method == "POST":
        card_id = request.POST.get("card_id")
        if card_id:
            card = get_object_or_404(Health_Check_Card, pk=card_id)
            form = VoteForm(request.POST)
            if form.is_valid():
                Vote.objects.update_or_create(
                    staff=staff_profile, 
                    card=card,
                    session=health_session,
                    defaults={
                        "voteValue": form.cleaned_data["voteValue"],
                        "progress": form.cleaned_data["progress"]
                    }
                )
                messages.success(request, f"Vote for \"{card.cardTitle}\" in session \"{health_session.name}\" saved.")
                remaining_cards_to_vote = cards.exclude(id__in=Vote.objects.filter(staff=staff_profile, session=health_session).values_list("card_id", flat=True))
                if not remaining_cards_to_vote.exists():
                    return redirect(reverse("health_app:vote_success", args=[health_session.id]))
                else:
                    return redirect(reverse("health_app:cast_vote", args=[health_session.id]))
            else:
                 messages.error(request, "Invalid vote data submitted.")
        else:
            messages.error(request, "No card selected for voting.")
    card_to_display = cards_to_vote.first()
    form = VoteForm() if card_to_display else None
    if not card_to_display and not cards_to_vote.exists():
        return redirect(reverse("health_app:vote_success", args=[health_session.id]))
    return render(request, "health_app/cast_vote.html", {
        "health_session": health_session,
        "card": card_to_display,
        "form": form,
        "title": f"Vote: {health_session.name}"
    })
@login_required
def vote_success(request, session_id):
    health_session = get_object_or_404(HealthSession, pk=session_id)
    return render(request, "health_app/vote_success.html", {"title": "Votes Submitted", "health_session": health_session})
@login_required
def visualize_results(request):
    user = request.user
    staff_profile = Staff.objects.filter(user=user).first()
    selected_session_id = request.GET.get("session")
    session_form = SessionSelectionForm(request.GET or None) 
    all_sessions = HealthSession.objects.all().order_by("-date_created")
    health_session = None
    if selected_session_id:
        health_session = get_object_or_404(HealthSession, pk=selected_session_id)
    elif all_sessions.exists():
        health_session = all_sessions.filter(name="Q2 2025 Health Check").first()
        if not health_session:
            health_session = all_sessions.first()
        session_form = SessionSelectionForm(initial={"session": health_session.id})
    if not health_session and HealthSession.objects.filter(name="Q2 2025 Health Check").exists():
        health_session = HealthSession.objects.get(name="Q2 2025 Health Check")
        session_form = SessionSelectionForm(initial={"session": health_session.id})
    context_data_rows = []
    context_row_type = "none"
    active_cards = Health_Check_Card.objects.none()
    overall_summary_data = {}
    if not health_session:
        messages.warning(request, "No health check session selected or available.")
    else:
        active_cards = Health_Check_Card.objects.filter(cardStatus=True).order_by("id")
        role = staff_profile.staffRole if staff_profile else None
        if staff_profile and role == "Engineer":
            if staff_profile.team:
                context_row_type = "engineer_team_summary"
                team_summary_row = {"name": f"{staff_profile.team.teamName} Summary", "data": {}}
                for card in active_cards:
                    votes_for_card = Vote.objects.filter(staff__team=staff_profile.team, card=card, session=health_session, staff__staffRole__in=["Engineer", "Team Leader"])
                    numeric_votes = [VOTE_NUMERIC_MAP.get(v.voteValue, 0) for v in votes_for_card if v.voteValue and VOTE_NUMERIC_MAP.get(v.voteValue, 0) > 0]
                    avg_numeric = sum(numeric_votes) / len(numeric_votes) if numeric_votes else 0
                    avg_color = get_average_vote_color(avg_numeric)
                    progress_values = [v.progress for v in votes_for_card if v.progress]
                    avg_trend_code = Counter(progress_values).most_common(1)[0][0] if progress_values else "S"
                    team_summary_row["data"][card.cardTitle] = {
                        "vote": avg_color, "vote_code": avg_color, "progress_code": avg_trend_code
                    } if avg_color != "N/A" else None
                context_data_rows.append(team_summary_row)
            else:
                messages.warning(request, "You are not assigned to a team, so no team summary can be displayed.")
                context_row_type = "no_team_engineer"
        elif staff_profile and role == "Team Leader" and staff_profile.department:
            context_row_type = "team_leader_department_team_summaries"
            teams_in_department = Team.objects.filter(department=staff_profile.department).order_by("teamName")
            for team_in_dept in teams_in_department:
                team_avg_row = {"name": team_in_dept.teamName, "data": {}}
                for card in active_cards:
                    votes_for_card = Vote.objects.filter(staff__team=team_in_dept, card=card, session=health_session, staff__staffRole__in=["Engineer", "Team Leader"])
                    numeric_votes = [VOTE_NUMERIC_MAP.get(v.voteValue, 0) for v in votes_for_card if v.voteValue and VOTE_NUMERIC_MAP.get(v.voteValue, 0) > 0]
                    avg_numeric = sum(numeric_votes) / len(numeric_votes) if numeric_votes else 0
                    avg_color = get_average_vote_color(avg_numeric)
                    progress_values = [v.progress for v in votes_for_card if v.progress]
                    avg_trend_code = Counter(progress_values).most_common(1)[0][0] if progress_values else "S"
                    team_avg_row["data"][card.cardTitle] = {
                        "vote": avg_color, "vote_code": avg_color, "progress_code": avg_trend_code
                    } if avg_color != "N/A" else None
                context_data_rows.append(team_avg_row)
        elif staff_profile and role == "Department Leader":
            context_row_type = "dept_leader_all_departments_summary"
            all_departments = Department.objects.all().order_by("deptName")
            for dept in all_departments:
                if staff_profile.department and dept.id == staff_profile.department.id:
                    dept_teams = Team.objects.filter(department=dept).order_by("teamName")
                    for team_in_dept in dept_teams:
                        team_avg_row = {"name": f"{team_in_dept.teamName} ({dept.deptName})", "data": {}, "is_own_department_team": True}
                        for card in active_cards:
                            votes_for_card = Vote.objects.filter(staff__team=team_in_dept, card=card, session=health_session, staff__staffRole__in=["Engineer", "Team Leader"])
                            numeric_votes = [VOTE_NUMERIC_MAP.get(v.voteValue, 0) for v in votes_for_card if v.voteValue and VOTE_NUMERIC_MAP.get(v.voteValue, 0) > 0]
                            avg_numeric = sum(numeric_votes) / len(numeric_votes) if numeric_votes else 0
                            avg_color = get_average_vote_color(avg_numeric)
                            progress_values = [v.progress for v in votes_for_card if v.progress]
                            avg_trend_code = Counter(progress_values).most_common(1)[0][0] if progress_values else "S"
                            team_avg_row["data"][card.cardTitle] = {
                                "vote": avg_color, "vote_code": avg_color, "progress_code": avg_trend_code
                            } if avg_color != "N/A" else None
                        context_data_rows.append(team_avg_row)
                else:
                    dept_avg_row = {"name": f"{dept.deptName} Summary", "data": {}, "is_own_department_team": False}
                    for card in active_cards:
                        votes_for_card = Vote.objects.filter(staff__department=dept, card=card, session=health_session, staff__staffRole__in=["Engineer", "Team Leader"])
                        numeric_votes = [VOTE_NUMERIC_MAP.get(v.voteValue, 0) for v in votes_for_card if v.voteValue and VOTE_NUMERIC_MAP.get(v.voteValue, 0) > 0]
                        avg_numeric = sum(numeric_votes) / len(numeric_votes) if numeric_votes else 0
                        avg_color = get_average_vote_color(avg_numeric)
                        progress_values = [v.progress for v in votes_for_card if v.progress]
                        avg_trend_code = Counter(progress_values).most_common(1)[0][0] if progress_values else "S"
                        dept_avg_row["data"][card.cardTitle] = {
                            "vote": avg_color, "vote_code": avg_color, "progress_code": avg_trend_code
                        } if avg_color != "N/A" else None
                    context_data_rows.append(dept_avg_row)
        elif (staff_profile and role == "Senior Manager") or user.is_superuser:
            context_row_type = "senior_manager_all_team_summaries" 
            all_departments = Department.objects.all().order_by("deptName")
            for dept in all_departments:
                teams_in_dept = Team.objects.filter(department=dept).order_by("teamName")
                for team_in_dept in teams_in_dept:
                    team_avg_row = {"name": f"{team_in_dept.teamName} ({dept.deptName})", "data": {}}
                    for card in active_cards:
                        votes_for_card = Vote.objects.filter(staff__team=team_in_dept, card=card, session=health_session, staff__staffRole__in=["Engineer", "Team Leader"])
                        numeric_votes = [VOTE_NUMERIC_MAP.get(v.voteValue, 0) for v in votes_for_card if v.voteValue and VOTE_NUMERIC_MAP.get(v.voteValue, 0) > 0]
                        avg_numeric = sum(numeric_votes) / len(numeric_votes) if numeric_votes else 0
                        avg_color = get_average_vote_color(avg_numeric)
                        progress_values = [v.progress for v in votes_for_card if v.progress]
                        avg_trend_code = Counter(progress_values).most_common(1)[0][0] if progress_values else "S"
                        team_avg_row["data"][card.cardTitle] = {
                            "vote": avg_color, "vote_code": avg_color, "progress_code": avg_trend_code
                        } if avg_color != "N/A" else None
                    context_data_rows.append(team_avg_row)
        elif staff_profile and not staff_profile.team and role in ["Engineer", "Team Leader"]:
             messages.warning(request, "You are not assigned to a team, so no results can be displayed for you.")
             context_row_type = "no_team_voter"
        elif not staff_profile and user.is_authenticated and not user.is_superuser:
            messages.warning(request, "Staff profile not found. Cannot display results.")
            context_row_type = "no_profile"
        if context_data_rows and active_cards.exists():
            if len(context_data_rows) == 1 and context_row_type == "engineer_team_summary":
                temp_summary = {}
                for card_title, data_item in context_data_rows[0]["data"].items(): 
                    if data_item:
                        temp_summary[card_title] = {
                            "state": data_item.get("vote_code"),
                            "trend": {"I": "IMPROVING", "S": "STABLE", "W": "GETTING WORSE"}.get(data_item.get("progress_code"), "STABLE")
                        }
                    else:
                        temp_summary[card_title] = {"state": "N/A", "trend": "STABLE"}
                overall_summary_data = temp_summary
            else: 
                all_votes_for_card_numeric = defaultdict(list)
                all_progress_codes_for_card = defaultdict(list)
                for row_item in context_data_rows:
                    for card_title, vote_info in row_item["data"].items():
                        if vote_info and vote_info.get("vote_code") and vote_info["vote_code"] != "N/A":
                            numeric_val = VOTE_NUMERIC_MAP.get(vote_info["vote_code"], 0)
                            if numeric_val > 0:
                                all_votes_for_card_numeric[card_title].append(numeric_val)
                            all_progress_codes_for_card[card_title].append(vote_info["progress_code"])
                for card_obj in active_cards:
                    card_title = card_obj.cardTitle
                    numeric_list = all_votes_for_card_numeric.get(card_title, [])
                    progress_list = all_progress_codes_for_card.get(card_title, [])
                    if numeric_list:
                        avg_numeric_overall = sum(numeric_list) / len(numeric_list)
                        summary_state = get_average_vote_color(avg_numeric_overall)
                        summary_trend_code = Counter(progress_list).most_common(1)[0][0] if progress_list else "S"
                        trend_map_display = {"I": "IMPROVING", "S": "STABLE", "W": "GETTING WORSE"}
                        overall_summary_data[card_title] = {
                            "state": summary_state,
                            "trend": trend_map_display.get(summary_trend_code, "STABLE")
                        }
                    else:
                        overall_summary_data[card_title] = {"state": "N/A", "trend": "STABLE"}
        elif not context_data_rows and active_cards.exists():
             for card_obj in active_cards:
                overall_summary_data[card_obj.cardTitle] = {"state": "N/A", "trend": "STABLE"}
    context = {
        "title": "Visualise Results",
        "session_form": session_form,
        "selected_session": health_session,
        "cards": active_cards,
        "data_rows": context_data_rows,
        "overall_summary": overall_summary_data,
        "row_type": context_row_type,
        "staff_profile": staff_profile,
        "user": user
    }
    return render(request, "health_app/visualize_results.html", context)
def error_view(request, message="An error occurred."):
    return render(request, "health_app/error.html", {"message": message, "title": "Error"})
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("health_app:home")
@login_required
def update_profile(request):
    staff_profile = get_object_or_404(Staff, user=request.user)
    if request.method == "POST":
        form = UserProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect("health_app:profile")
    else:
        form = UserProfileUpdateForm(instance=request.user)
    return render(request, "health_app/update_profile.html", {"form": form, "title": "Update Profile"})
@login_required
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeCustomForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)  
            messages.success(request, "Your password was successfully updated!")
            return redirect("health_app:profile")
        else:
            messages.error(request, "Please correct the error below.")
    else:
        form = PasswordChangeCustomForm(request.user)
    return render(request, "health_app/change_password.html", {"form": form, "title": "Change Password"})