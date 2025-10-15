import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [
        ('health_app', '0001_initial'),
    ]
    operations = [
        migrations.CreateModel(
            name='HealthSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('date_created', models.DateTimeField(default=django.utils.timezone.now)),
                ('is_active', models.BooleanField(default=True)),
            ],
        ),
        migrations.AddField(
            model_name='vote',
            name='voteValue',
            field=models.CharField(choices=[('Green', 'Green'), ('Yellow', 'Yellow'), ('Red', 'Red')], default='Green', max_length=10),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='vote',
            name='progress',
            field=models.CharField(blank=True, choices=[('Improving', 'Improving'), ('Stable', 'Stable'), ('Worsening', 'Worsening')], max_length=10, null=True),
        ),
        migrations.AlterUniqueTogether(
            name='vote',
            unique_together=set(),
        ),
        migrations.AddField(
            model_name='vote',
            name='session',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='votes', to='health_app.healthsession'),
        ),
        migrations.AlterUniqueTogether(
            name='vote',
            unique_together={('staff', 'card', 'session')},
        ),
        migrations.RemoveField(
            model_name='vote',
            name='vote',
        ),
    ]