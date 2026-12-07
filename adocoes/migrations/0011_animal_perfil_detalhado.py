from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('adocoes', '0010_alter_animal_options'),
    ]

    operations = [
        migrations.AddField(model_name='animal', name='sexo', field=models.CharField(blank=True, choices=[('macho', 'macho'), ('femea', 'femea')], default='', max_length=10)),
        migrations.AddField(model_name='animal', name='porte', field=models.CharField(blank=True, choices=[('pequeno', 'pequeno'), ('medio', 'medio'), ('grande', 'grande')], default='', max_length=10)),
        migrations.AddField(model_name='animal', name='vacinado', field=models.CharField(blank=True, choices=[('sim', 'sim'), ('parcial', 'parcial'), ('nao', 'nao')], default='', max_length=10)),
        migrations.AddField(model_name='animal', name='castrado', field=models.CharField(blank=True, choices=[('sim', 'sim'), ('nao', 'nao')], default='', max_length=10)),
        migrations.AddField(model_name='animal', name='vermifugado', field=models.CharField(blank=True, choices=[('sim', 'sim'), ('parcial', 'parcial'), ('nao', 'nao')], default='', max_length=10)),
        migrations.AddField(model_name='animal', name='condicoes_saude', field=models.CharField(blank=True, default='', max_length=255)),
        migrations.AddField(model_name='animal', name='cuidados', field=models.CharField(blank=True, default='', max_length=255)),
        migrations.AddField(model_name='animal', name='personalidade', field=models.CharField(blank=True, default='', max_length=255)),
        migrations.AddField(model_name='animal', name='historia', field=models.TextField(blank=True, default='', max_length=1000)),
    ]
