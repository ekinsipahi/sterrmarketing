from django.db import migrations, models


def site():
    return models.CharField(db_default="sterrmarketing.com", default="sterrmarketing.com", editable=False, max_length=40, verbose_name="Site")


class Migration(migrations.Migration):
    """Which site a package, an account and a sign-in came from (on the server the other project adds these columns)."""

    dependencies = [
        ("growth", "0004_last_day_for"),
    ]

    operations = [
        migrations.AddField(model_name="agencysubscription", name="site", field=site()),
        migrations.AddField(model_name="customer", name="site", field=site()),
        migrations.AddField(model_name="accountactivity", name="site", field=site()),
    ]
