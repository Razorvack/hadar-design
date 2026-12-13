from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("portfolio", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="section",
            name="legacy_source_id",
            field=models.PositiveIntegerField(blank=True, editable=False, null=True, unique=True),
        ),
    ]
