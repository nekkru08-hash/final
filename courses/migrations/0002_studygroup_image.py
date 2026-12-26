from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='studygroup',
            name='image',
            field=models.ImageField(blank=True, upload_to='groups/'),
        ),
    ]
