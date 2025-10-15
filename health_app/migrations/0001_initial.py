import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name='Department',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('deptId', models.CharField(blank=True, max_length=20)),
                ('deptName', models.CharField(max_length=20, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Health_Check_Card',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('cardId', models.CharField(blank=True, max_length=20)),
                ('cardTitle', models.CharField(max_length=50)),
                ('cardDescGreen', models.TextField(blank=True, null=True)),
                ('cardDescRed', models.TextField(blank=True, null=True)),
                ('cardImage', models.ImageField(blank=True, null=True, upload_to='card_images/')),
                ('cardStatus', models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name='Team',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('teamId', models.CharField(blank=True, max_length=20)),
                ('teamName', models.CharField(max_length=20, unique=True)),
                ('department', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='health_app.department')),
            ],
        ),
        migrations.CreateModel(
            name='Staff',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('staffId', models.CharField(blank=True, max_length=20)),
                ('staffName', models.CharField(blank=True, max_length=50)),
                ('contactNumber', models.CharField(blank=True, max_length=20, null=True)),
                ('staffRole', models.CharField(default='Engineer', max_length=20)),
                ('department', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='health_app.department')),
                ('user', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ('team', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='health_app.team')),
            ],
        ),
        migrations.CreateModel(
            name='Vote',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('vote', models.CharField(choices=[('G', 'Green'), ('A', 'Amber'), ('R', 'Red')], max_length=1)),
                ('progress', models.CharField(blank=True, choices=[('I', 'Improving'), ('S', 'Stable'), ('W', 'Getting Worse')], max_length=1, null=True)),
                ('voteDateTime', models.DateTimeField(auto_now=True)),
                ('card', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='health_app.health_check_card')),
                ('staff', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='health_app.staff')),
            ],
            options={
                'unique_together': {('staff', 'card')},
            },
        ),
    ]