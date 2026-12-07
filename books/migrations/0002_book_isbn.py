from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("books", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="book",
            name="isbn",
            field=models.CharField(
                blank=True,
                default="",
                help_text="ISBN-10 nebo ISBN-13; pomlčky jsou povolené.",
                max_length=17,
                verbose_name="ISBN",
            ),
        ),
    ]
