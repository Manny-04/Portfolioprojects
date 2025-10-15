from django.urls import path
from . import views
from . import ajax_views 
from django.contrib.auth import views as auth_views 
app_name = "health_app"
urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="health_app/login.html"), name="login"), 
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile, name="profile"),
    path("profile/update/", views.update_profile, name="update_profile"), 
    path("password_change/", views.change_password, name="change_password"), 
    path("vote/session/<int:session_id>/", views.cast_vote_view, name="cast_vote"),
    path("vote_success/<int:session_id>/", views.vote_success, name="vote_success"),
    path("visualize_results/", views.visualize_results, name="visualize_results"),
    path("error/", views.error_view, name="error"),
    path("ajax/load-teams/", ajax_views.load_teams, name="ajax_load_teams"),
    path("start_voting/", views.select_session_for_voting, name="select_session_for_voting"),
]