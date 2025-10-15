from django.http import JsonResponse
from .models import Team
def load_teams(request):
    department_id = request.GET.get("department_id")
    teams = Team.objects.filter(department_id=department_id).order_by("teamName")
    return JsonResponse(list(teams.values("id", "teamName")), safe=False)