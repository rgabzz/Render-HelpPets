import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('denuncias', '0007_rename_ong_id_denuncias_ong_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='DenunciaFoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('midia_path', models.CharField(max_length=255)),
                ('ordem', models.PositiveIntegerField(default=1)),
                ('criado_em', models.DateTimeField(default=django.utils.timezone.now)),
                ('denuncia', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='fotos', to='denuncias.denuncias')),
            ],
            options={
                'ordering': ['ordem', 'id'],
            },
        ),
    ]