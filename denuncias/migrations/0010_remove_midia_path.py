from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('denuncias', '0009_copiar_midia_path_para_fotos'),
    ]

    operations = [
        # O default só existe para a migração poder ser desfeita (rollback):
        # sem ele, recriar a coluna NOT NULL falharia.
        migrations.AlterField(
            model_name='denuncias',
            name='midia_path',
            field=models.CharField(default='', max_length=255),
        ),
        migrations.RemoveField(
            model_name='denuncias',
            name='midia_path',
        ),
    ]