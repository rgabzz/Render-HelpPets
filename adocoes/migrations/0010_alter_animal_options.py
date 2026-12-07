from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('adocoes', '0009_solicitacaoadocao'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='animal',
            options={'ordering': ['-criado_em', '-id'], 'verbose_name': 'Animal', 'verbose_name_plural': 'Animais'},
        ),
    ]
