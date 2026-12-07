import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('adocoes', '0008_animalfoto'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='SolicitacaoAdocao',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('respostas', models.JSONField()),
                ('status', models.CharField(choices=[('pendente', 'pendente'), ('aprovada', 'aprovada'), ('recusada', 'recusada')], default='pendente', max_length=20)),
                ('criado_em', models.DateTimeField(default=django.utils.timezone.now)),
                ('animal', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='solicitacoes', to='adocoes.animal')),
                ('usuario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='solicitacoes_adocao', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Solicitação de adoção',
                'verbose_name_plural': 'Solicitações de adoção',
                'ordering': ['-criado_em'],
            },
        ),
        migrations.AddConstraint(
            model_name='solicitacaoadocao',
            constraint=models.UniqueConstraint(fields=('animal', 'usuario'), name='uma_solicitacao_por_animal_e_usuario'),
        ),
    ]
