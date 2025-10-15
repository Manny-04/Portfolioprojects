from django.db import migrations
from health_app.populate_data import populate_initial_data
class Migration(migrations.Migration):
    dependencies = [
        ("health_app", "0002_healthsession_vote_votevalue_alter_vote_progress_and_more"),
    ]
    operations = [
        migrations.RunPython(populate_initial_data, migrations.RunPython.noop), 
    ]