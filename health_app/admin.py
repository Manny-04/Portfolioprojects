from django.contrib import admin
from .models import Department, Team, Staff, Health_Check_Card, Vote, HealthSession 
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("deptName", "deptId")
@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("teamName", "teamId", "department")
    list_filter = ("department",)
@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ("user", "staffName", "staffRole", "team", "department")
    list_filter = ("staffRole", "team", "department")
    search_fields = ("staffName", "user__username", "user__email")
@admin.register(Health_Check_Card)
class HealthCheckCardAdmin(admin.ModelAdmin):
    list_display = ("cardTitle", "cardId", "cardStatus")
    list_filter = ("cardStatus",)
@admin.register(HealthSession) 
class HealthSessionAdmin(admin.ModelAdmin):
    list_display = ("name", "date_created", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ("staff", "card", "session", "voteValue", "progress", "voteDateTime") 
    list_filter = ("card", "session", "voteValue", "progress", "staff__team") 
    readonly_fields = ("voteDateTime",)
    search_fields = ("staff__user__username", "card__cardTitle", "session__name")